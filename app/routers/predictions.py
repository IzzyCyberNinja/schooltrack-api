"""Predictions router — run ML inference and generate Claude AI recommendations."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Student, Prediction, Recommendation, Notification, Department
from ..services.ml import (
    predict_student, build_features_from_results, cgpa_to_classification, get_model_metrics,
    DEPT_MAP,
)
from ..services.claude_ai import generate_recommendation
from ..services.email_service import notify_at_risk

router = APIRouter(prefix='/predictions', tags=['predictions'])


@router.get('/mine')
def my_prediction(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    student = current_user.student
    if not student:
        raise HTTPException(404, 'Student profile not found')

    pred = (
        db.query(Prediction)
        .filter(Prediction.student_id == student.student_id)
        .order_by(Prediction.predicted_at.desc())
        .first()
    )
    if not pred:
        return None

    # Get recommendation
    rec_text = None
    if pred.recommendations:
        rec_text = pred.recommendations[-1].rec_text

    # Split stored areas by risk — low risk = strong, high/medium = weak
    all_areas    = pred.weak_areas or []
    weak_areas   = [a for a in all_areas if a.get('risk') in ('high', 'medium')]
    strong_areas = [a for a in all_areas if a.get('risk') == 'low']

    predicted_cgpa = float(pred.predicted_cgpa or student.cgpa or 0)
    cls_short, cls_full = cgpa_to_classification(predicted_cgpa)
    risk_level = pred.risk_level or 'low'

    return {
        'predictedCgpa':     f'{predicted_cgpa:.2f}',
        'predictedRisk':     risk_level.capitalize(),
        'classification':    cls_short,
        'classificationFull': cls_full,
        'weakAreas':         weak_areas,
        'strongAreas':       strong_areas,
        'recommendation':    rec_text,
        'confidence':        f'{round(float(pred.confidence_score or 0) * 100)}%',
    }


@router.get('/mine/analysis')
def my_prediction_analysis(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    """
    Detailed explanation of the student's predicted CGPA:
    - data completeness (missing semesters?)
    - feature values and their importance
    - per-course impact on CGPA
    - Claude AI narrative
    """
    student = current_user.student
    if not student:
        raise HTTPException(404, 'Student profile not found')

    pred = (
        db.query(Prediction)
        .filter(Prediction.student_id == student.student_id)
        .order_by(Prediction.predicted_at.desc())
        .first()
    )
    if not pred:
        raise HTTPException(404, 'No prediction available yet. Upload results first.')

    results = student.results

    # ── Data completeness ────────────────────────────────────────────────────
    registered_courses = {r.course_id for r in student.registrations}
    courses_with_ca    = {r.assessment.course_id for r in results if r.assessment and r.assessment.type == 'CA'}
    courses_with_exam  = {r.assessment.course_id for r in results if r.assessment and r.assessment.type == 'exam'}
    courses_with_both  = courses_with_ca & courses_with_exam
    missing_courses    = registered_courses - courses_with_both

    n_registered  = len(registered_courses)
    n_with_data   = len(courses_with_both)
    coverage_pct  = round(n_with_data / n_registered * 100) if n_registered else 0

    missing_names = []
    from ..models.models import Course
    for cid in missing_courses:
        c = db.get(Course, cid)
        if c:
            missing_names.append(f'{c.course_code} — {c.course_title}')

    data_note = (
        'Full data available for all registered courses.'
        if not missing_courses else
        f'Results missing for {len(missing_courses)} course(s): {", ".join(missing_names)}. '
        f'The prediction is based on {n_with_data} of {n_registered} registered courses '
        f'({coverage_pct}% coverage) and may not reflect the student\'s full academic picture.'
    )

    # ── Per-course impact ────────────────────────────────────────────────────
    course_map: dict = {}
    for r in results:
        if not (r.assessment and r.assessment.course):
            continue
        c = r.assessment.course
        cid = c.course_id
        if cid not in course_map:
            course_map[cid] = {
                'code': c.course_code, 'title': c.course_title,
                'units': c.credit_units or 3,
                'ca': None, 'exam': None,
            }
        if r.assessment.type == 'CA':
            course_map[cid]['ca'] = float(r.score or 0)
        elif r.assessment.type == 'exam':
            course_map[cid]['exam'] = float(r.score or 0)

    def _grade_gp(total):
        if total >= 70: return 'A', 5.0
        if total >= 60: return 'B', 4.0
        if total >= 50: return 'C', 3.0
        if total >= 45: return 'D', 2.0
        if total >= 40: return 'E', 1.0
        return 'F', 0.0

    course_impact = []
    total_weighted_gp = 0.0
    total_units       = 0
    for info in course_map.values():
        ca, exam = info['ca'], info['exam']
        if ca is None and exam is None:
            continue
        if ca is not None and exam is not None:
            total = round(ca + exam, 1)
        elif ca is not None:
            total = round(ca / 0.30, 1)
        else:
            total = round(exam / 0.70, 1)

        grade, gp = _grade_gp(total)
        units = info['units']
        weighted = gp * units
        total_weighted_gp += weighted
        total_units       += units

        course_impact.append({
            'course':        info['code'],
            'title':         info['title'],
            'units':         units,
            'ca':            info['ca'],
            'exam':          info['exam'],
            'total':         total,
            'grade':         grade,
            'grade_point':   gp,
            'weighted_gp':   round(weighted, 2),
            'impact':        'positive' if gp >= 3.0 else 'negative' if gp < 2.0 else 'neutral',
        })

    course_impact.sort(key=lambda x: x['grade_point'])

    calculated_cgpa = round(total_weighted_gp / total_units, 2) if total_units else 0.0
    predicted_cgpa  = float(pred.predicted_cgpa or 0)

    # ── Feature values + importance ──────────────────────────────────────────
    features     = pred.features or {}
    from ..services.ml import get_model_metrics, _load_or_train, FEATURE_NAMES
    _load_or_train()
    try:
        from ..services.ml import _model
        importances = dict(zip(FEATURE_NAMES, _model.feature_importances_.tolist()))
    except Exception:
        importances = {}

    FEATURE_LABELS = {
        'lms_login_freq':         'LMS login frequency (times/week)',
        'assignment_submit_rate': 'Assignment submission rate',
        'score_std':              'Score variability across courses',
        'num_distinctions':       'Number of grade-A results',
        'fail_rate':              'Proportion of failing grades',
        'num_courses':            'Number of courses registered',
        'total_units':            'Total credit units',
        'attendance_rate':        'Estimated attendance rate',
        'missed_deadlines':       'Missed assignment deadlines',
        'level':                  'Academic level',
        'department_enc':         'Department',
        'gender_enc':             'Gender',
    }

    top_factors = sorted(importances.items(), key=lambda x: x[1], reverse=True)[:5]
    top_factors_readable = [
        {
            'feature':    FEATURE_LABELS.get(k, k),
            'importance': round(v * 100, 1),
            'value':      features.get(k),
        }
        for k, v in top_factors
    ]

    # ── Risk drivers (features where value suggests risk) ────────────────────
    risk_drivers = []
    if features.get('lms_login_freq', 5) < 3:
        risk_drivers.append(f'Low LMS engagement ({features["lms_login_freq"]:.1f} logins/week — below average)')
    if features.get('assignment_submit_rate', 1) < 0.8:
        risk_drivers.append(f'Low assignment submission rate ({round(features["assignment_submit_rate"]*100)}%)')
    if features.get('missed_deadlines', 0) > 2:
        risk_drivers.append(f'{int(features["missed_deadlines"])} missed deadlines this semester')
    if features.get('attendance_rate', 1) < 0.75:
        risk_drivers.append(f'Below-average attendance ({round(features["attendance_rate"]*100)}%)')
    if features.get('fail_rate', 0) > 0.1:
        risk_drivers.append(f'Fail rate of {round(features["fail_rate"]*100)}% across registered courses')
    worst = [c for c in course_impact if c['grade_point'] < 2.0]
    if worst:
        names = ', '.join(c['course'] for c in worst)
        risk_drivers.append(f'Critically low scores in {names}')

    # ── Claude AI narrative ──────────────────────────────────────────────────
    from ..services.claude_ai import generate_detailed_analysis
    student_name = f'{student.user.first_name} {student.user.last_name}'.strip() if student.user else 'Student'

    narrative = generate_detailed_analysis(
        student_name   = student_name,
        level          = student.level or 300,
        current_cgpa   = float(student.cgpa or 0),
        predicted_cgpa = predicted_cgpa,
        calculated_cgpa= calculated_cgpa,
        risk_level     = pred.risk_level or 'low',
        coverage_pct   = coverage_pct,
        missing_courses= missing_names,
        course_impact  = course_impact,
        risk_drivers   = risk_drivers,
        top_factors    = top_factors_readable,
        data_note      = data_note,
    )

    return {
        'dataCompleteness': {
            'registeredCourses':  n_registered,
            'coursesWithData':    n_with_data,
            'coveragePct':        coverage_pct,
            'missingCourses':     missing_names,
            'note':               data_note,
        },
        'courseImpact': course_impact,
        'calculatedCgpa':  calculated_cgpa,
        'predictedCgpa':   predicted_cgpa,
        'cgpaDifference':  round(predicted_cgpa - calculated_cgpa, 2),
        'riskLevel':       pred.risk_level or 'low',
        'riskDrivers':     risk_drivers,
        'topFactors':      top_factors_readable,
        'narrative':       narrative,
    }


@router.get('/overview')
def predictions_overview(
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    metrics = get_model_metrics()
    total_preds = db.query(Prediction).count()
    total_recs  = db.query(Recommendation).count()

    last_pred = (
        db.query(Prediction)
        .order_by(Prediction.predicted_at.desc())
        .first()
    )
    last_retrain = last_pred.predicted_at.strftime('%d %b %Y') if last_pred else 'Never'

    # By department
    departments = db.query(Department).all()
    by_dept = []
    for dept in departments:
        dept_students = dept.students
        if not dept_students:
            continue
        ids = [s.student_id for s in dept_students]
        preds = (
            db.query(Prediction)
            .filter(Prediction.student_id.in_(ids))
            .all()
        )
        # Take latest per student
        latest_by_student: dict = {}
        for p in preds:
            if p.student_id not in latest_by_student or p.predicted_at > latest_by_student[p.student_id].predicted_at:
                latest_by_student[p.student_id] = p

        latest_preds = list(latest_by_student.values())
        n = len(dept_students)
        high   = sum(1 for p in latest_preds if p.risk_level == 'high')
        medium = sum(1 for p in latest_preds if p.risk_level == 'medium')
        low    = sum(1 for p in latest_preds if p.risk_level == 'low')
        avg_cgpa = sum(float(s.cgpa or 0) for s in dept_students) / n if n else 0

        by_dept.append({
            'department': dept.name,
            'students':   n,
            'highRisk':   f'{high} ({round(high/n*100) if n else 0}%)',
            'mediumRisk': f'{medium} ({round(medium/n*100) if n else 0}%)',
            'lowRisk':    f'{low} ({round(low/n*100) if n else 0}%)',
            'avgCgpa':    f'{avg_cgpa:.2f}',
        })

    return {
        'accuracy':         f'{metrics["accuracy"]*100:.1f}%',
        'f1Score':          str(round(metrics['f1_score'], 3)),
        'totalPredictions': total_preds,
        'recommendations':  total_recs,
        'lastRetrain':      last_retrain,
        'retrainTrigger':   'Manual' if total_preds > 0 else 'Not yet run',
        'byDepartment':     by_dept,
    }


@router.post('/run')
def run_predictions(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    """Trigger ML predictions for all students with result data."""
    background_tasks.add_task(_run_all_predictions, db)
    return {'message': 'Prediction job queued. Results will update within seconds.'}


def _run_all_predictions(db: Session):
    """Run predictions for all students — executed as a background task."""
    from ..database import SessionLocal
    db2 = SessionLocal()
    try:
        students = db2.query(Student).all()
        for student in students:
            _predict_one_student(student, db2)
        db2.commit()
    finally:
        db2.close()


def _predict_one_student(student: Student, db: Session):
    """Run ML inference for a single student and persist the result."""
    result_rows = student.results
    if not result_rows:
        return

    dept_code = student.department.code if student.department else 'CSC'
    features  = build_features_from_results(
        [{'score': float(r.score or 0), 'grade': r.grade, 'credit_units': r.assessment.course.credit_units if r.assessment and r.assessment.course else 3}
         for r in result_rows],
        level    = student.level or 300,
        dept_code= dept_code,
        gender   = student.gender or 'M',
    )

    result = predict_student(features)
    risk   = result['risk_level']
    conf   = float(result['confidence']) / 100.0  # ensure native Python float
    p_cgpa = float(result['predicted_cgpa'])

    # Weak areas from feature importances
    weak_areas = _derive_weak_areas(student.results, features)

    # Get or create latest prediction
    existing = (
        db.query(Prediction)
        .filter(Prediction.student_id == student.student_id)
        .order_by(Prediction.predicted_at.desc())
        .first()
    )

    if existing:
        existing.risk_level       = risk
        existing.confidence_score = conf
        existing.predicted_cgpa   = p_cgpa
        existing.weak_areas       = weak_areas
        existing.features         = features
        existing.predicted_at     = datetime.utcnow()
        pred_obj = existing
    else:
        pred_obj = Prediction(
            student_id       = student.student_id,
            risk_level       = risk,
            confidence_score = conf,
            predicted_cgpa   = p_cgpa,
            weak_areas       = weak_areas,
            features         = features,
        )
        db.add(pred_obj)
        db.flush()

    # Generate Claude AI recommendation
    student_name = f'{student.user.first_name} {student.user.last_name}'.strip() if student.user else 'Student'
    strong_areas = [{'subject': w['subject']} for w in weak_areas if w.get('risk') == 'low']
    weak_only    = [w for w in weak_areas if w.get('risk') in ('high', 'medium')]

    rec_text = generate_recommendation(
        student_name  = student_name,
        risk_level    = risk,
        predicted_cgpa= p_cgpa,
        weak_areas    = weak_only,
        strong_areas  = strong_areas,
        features      = features,
    )

    rec = Recommendation(
        prediction_id = pred_obj.prediction_id,
        student_id    = student.student_id,
        rec_text      = rec_text,
        generated_by  = 'claude',
    )
    db.add(rec)

    # Create in-app notification for at-risk students
    if risk in ('high', 'medium') and student.user:
        notif = Notification(
            recipient_id = student.user_id,
            title        = f'AI Risk Alert — {risk.upper()} Risk Detected',
            body         = f'Your current academic trajectory has been flagged as {risk} risk. '
                          f'Predicted CGPA: {p_cgpa:.2f}. Please review your AI recommendations.',
            type         = 'warning' if risk == 'medium' else 'alert',
        )
        db.add(notif)

        # Optional email
        if student.user.preferences and student.user.preferences.get('emailNotifications'):
            try:
                notify_at_risk(
                    student_name  = student_name,
                    student_email = student.user.email,
                    risk_level    = risk,
                    recommendation= rec_text,
                )
            except Exception:
                pass

    # Update CGPA on student record
    student.cgpa = p_cgpa

    # Check if student is below their target CGPA and notify
    from ..routers.students import check_target_cgpa_for_student
    check_target_cgpa_for_student(student, db)


def _derive_weak_areas(results, features: dict) -> list:
    """Identify weak and strong areas from result records."""
    course_scores: dict = {}
    for r in results:
        if r.assessment and r.assessment.course:
            code  = r.assessment.course.course_code
            title = r.assessment.course.course_title
            score = float(r.score or 0)
            atype = r.assessment.type
            if code not in course_scores:
                course_scores[code] = {'title': title, 'scores': []}
            course_scores[code]['scores'].append((atype, score))

    areas = []
    for code, info in course_scores.items():
        ca_score   = next((s for t, s in info['scores'] if t == 'CA'),   None)
        exam_score = next((s for t, s in info['scores'] if t == 'exam'), None)
        if ca_score and exam_score:
            total = ca_score + exam_score
        elif ca_score:
            total = ca_score / 0.30  # extrapolate
        elif exam_score:
            total = exam_score / 0.70
        else:
            continue

        if total < 50:
            risk = 'high'
            topics = f'Total: {total:.0f}% — Below pass mark'
        elif total < 60:
            risk = 'medium'
            topics = f'Total: {total:.0f}% — Needs improvement'
        else:
            risk = 'low'
            topics = f'Total: {total:.0f}% — Performing well'

        areas.append({'subject': f'{info["title"]} ({code})', 'topics': topics, 'risk': risk})

    # Sort: weak first, then strong
    return sorted(areas, key=lambda a: {'high': 0, 'medium': 1, 'low': 2}[a['risk']])
