from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import (
    User, Student, Lecturer, Course, CourseRegistration,
    Assessment, Result, Prediction, Notification, AuditLog,
)

router = APIRouter(prefix='/dashboard', tags=['dashboard'])


@router.get('/student')
def student_dashboard(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    student = current_user.student
    if not student:
        raise HTTPException(404, 'Student profile not found')

    # CGPA and delta (last 2 predictions)
    preds = (
        db.query(Prediction)
        .filter(Prediction.student_id == student.student_id)
        .order_by(Prediction.predicted_at.desc())
        .limit(2)
        .all()
    )
    current_cgpa = float(student.cgpa or 0)
    cgpa_delta   = '+0.00'
    risk_level   = 'low'
    confidence   = '—'
    ai_rec       = None

    if preds:
        latest = preds[0]
        risk_level  = latest.risk_level or 'low'
        confidence  = f'{round(float(latest.confidence_score or 0) * 100)}%'
        if len(preds) == 2:
            delta = float(preds[0].predicted_cgpa or 0) - float(preds[1].predicted_cgpa or 0)
            cgpa_delta = f'{delta:+.2f}'
        # AI recommendation from latest recommendation record
        if latest.recommendations:
            ai_rec = latest.recommendations[-1].rec_text

    # Course registrations
    regs = (
        db.query(CourseRegistration)
        .filter(CourseRegistration.student_id == student.student_id)
        .all()
    )
    course_count = len(regs)

    # Assessments (all results for this student)
    all_results = db.query(Result).filter(Result.student_id == student.student_id).all()
    assessments_done    = len(all_results)
    assessments_pending = max(0, course_count * 2 - assessments_done)

    # Semester performance trend from predictions
    all_preds = (
        db.query(Prediction)
        .filter(Prediction.student_id == student.student_id)
        .order_by(Prediction.predicted_at)
        .all()
    )
    trend = []
    levels = [100, 200, 300, 400, 500]
    for i, p in enumerate(all_preds[-5:]):
        lbl = f'{levels[min(i, 4)]}/1'
        trend.append({'label': lbl, 'gpa': str(round(float(p.predicted_cgpa or current_cgpa), 2))})

    if not trend:
        trend = [{'label': f'{student.level}/1', 'gpa': str(round(current_cgpa, 2))}]

    # Risk breakdown — per-course totals (CA + exam combined out of 100)
    course_totals: dict = {}
    for r in all_results:
        if not (r.assessment and r.assessment.course):
            continue
        code  = r.assessment.course.course_code
        atype = r.assessment.type
        score = float(r.score or 0)
        if code not in course_totals:
            course_totals[code] = {'ca': None, 'exam': None}
        if atype == 'CA':
            course_totals[code]['ca'] = score
        elif atype == 'exam':
            course_totals[code]['exam'] = score

    risk_breakdown = []
    for code, parts in list(course_totals.items())[:6]:
        ca, exam = parts['ca'], parts['exam']
        if ca is not None and exam is not None:
            total = round(ca + exam, 1)
        elif ca is not None:
            total = round(ca / 0.30, 1)   # extrapolate to /100
        elif exam is not None:
            total = round(exam / 0.70, 1)
        else:
            continue
        risk_breakdown.append({'subject': code, 'score': min(total, 100)})

    return {
        'cgpa':               str(round(current_cgpa, 2)),
        'cgpaDelta':          cgpa_delta,
        'riskLevel':          risk_level,
        'confidence':         confidence,
        'courseCount':        course_count,
        'assessments':        assessments_done,
        'assessmentsPending': assessments_pending,
        'trend':              trend,
        'riskBreakdown':      risk_breakdown,
        'aiRecommendation':   ai_rec,
    }


@router.get('/lecturer')
def lecturer_dashboard(
    current_user: User = Depends(require_role('lecturer')),
    db: Session = Depends(get_db),
):
    lecturer = current_user.lecturer
    if not lecturer:
        raise HTTPException(404, 'Lecturer profile not found')

    dept_id = lecturer.department_id

    # Students in same department
    dept_students = (
        db.query(Student)
        .filter(Student.department_id == dept_id)
        .all()
    )
    total_students = len(dept_students)
    student_ids    = [s.student_id for s in dept_students]

    # At-risk from latest predictions
    at_risk_preds = []
    for sid in student_ids:
        pred = (
            db.query(Prediction)
            .filter(Prediction.student_id == sid)
            .order_by(Prediction.predicted_at.desc())
            .first()
        )
        if pred and pred.risk_level in ('high', 'medium'):
            at_risk_preds.append((pred, sid))

    at_risk_count = len(at_risk_preds)

    # Assessments created by this lecturer
    assessments = db.query(Assessment).filter(Assessment.lecturer_id == lecturer.lecturer_id).all()
    pending_results = sum(1 for a in assessments if not a.results)

    # Unread notifications/alerts
    unread_alerts = (
        db.query(Notification)
        .filter(Notification.recipient_id == current_user.user_id, Notification.is_read == False)
        .count()
    )

    # Courses from assessments
    course_ids = {a.course_id for a in assessments}
    course_count = len(course_ids)

    # Top at-risk students list
    at_risk_list = []
    for pred, sid in at_risk_preds[:5]:
        student = db.get(Student, sid)
        if student and student.user:
            course_code = '—'
            if pred.weak_areas:
                course_code = pred.weak_areas[0].get('subject', '—')
            at_risk_list.append({
                'name':   f'{student.user.first_name} {student.user.last_name}'.strip(),
                'course': course_code,
                'risk':   pred.risk_level,
            })

    # Score distribution across department results
    results = (
        db.query(Result)
        .join(Result.assessment)
        .join(Assessment.course)
        .filter(Assessment.lecturer_id == lecturer.lecturer_id)
        .all()
    )
    score_dist = _build_score_distribution(results)

    return {
        'totalStudents':    total_students,
        'atRiskCount':      at_risk_count,
        'pendingResults':   pending_results,
        'unreadAlerts':     unread_alerts,
        'courseCount':      course_count,
        'atRiskStudents':   at_risk_list,
        'scoreDistribution': score_dist,
    }


def _build_score_distribution(results):
    bins = ['0-39', '40-49', '50-59', '60-69', '70-79', '80-100']
    counts = [0] * 6
    for r in results:
        s = float(r.score or 0)
        if s < 40:   counts[0] += 1
        elif s < 50: counts[1] += 1
        elif s < 60: counts[2] += 1
        elif s < 70: counts[3] += 1
        elif s < 80: counts[4] += 1
        else:        counts[5] += 1
    return {'values': counts, 'labels': bins}


@router.get('/admin')
def admin_dashboard(
    current_user: User = Depends(require_role('admin')),
    db: Session = Depends(get_db),
):
    total_students  = db.query(Student).count()
    total_lecturers = db.query(Lecturer).count()
    total_courses   = db.query(Course).count()
    total_preds     = db.query(Prediction).count()
    notif_count     = db.query(Notification).count()

    # Risk distribution
    high   = db.query(Prediction).filter(Prediction.risk_level == 'high').count()
    medium = db.query(Prediction).filter(Prediction.risk_level == 'medium').count()
    low    = db.query(Prediction).filter(Prediction.risk_level == 'low').count()
    at_risk_count = high + medium

    # Recent audit activity
    recent_logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(8)
        .all()
    )
    _icon_map = {
        'upload':  '📤',
        'predict': '🤖',
        'login':   '🔐',
        'create':  '➕',
        'disable': '🚫',
        'notify':  '📬',
    }
    recent_activity = []
    for log in recent_logs:
        icon = next((v for k, v in _icon_map.items() if k in (log.action or '').lower()), '📌')
        recent_activity.append({
            'icon': icon,
            'text': log.action or '—',
            'time': log.created_at.strftime('%d %b %H:%M') if log.created_at else '—',
        })

    return {
        'totalStudents':    total_students,
        'totalLecturers':   total_lecturers,
        'totalCourses':     total_courses,
        'atRiskCount':      at_risk_count,
        'predictionsRun':   total_preds,
        'notificationsSent': notif_count,
        'institutionName':  'Bowen University — AI Intelligence Platform',
        'riskDistribution': {'high': high, 'medium': medium, 'low': low},
        'recentActivity':   recent_activity,
    }
