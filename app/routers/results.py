from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_role
from ..models.models import User, Student, Result, Assessment, Course

router = APIRouter(prefix='/results', tags=['results'])


def _grade_and_points(score: float) -> tuple:
    if score >= 70:  return 'A', 5.0
    elif score >= 60: return 'B', 4.0
    elif score >= 50: return 'C', 3.0
    elif score >= 45: return 'D', 2.0
    elif score >= 40: return 'E', 1.0
    else:             return 'F', 0.0


@router.get('/my')
def my_results(
    current_user: User = Depends(require_role('student')),
    db: Session = Depends(get_db),
):
    student = current_user.student
    if not student:
        return []

    rows = (
        db.query(Result)
        .join(Assessment, Result.assessment_id == Assessment.assessment_id)
        .join(Course, Assessment.course_id == Course.course_id)
        .filter(Result.student_id == student.student_id)
        .all()
    )

    # Group by level — aggregate CA and exam per course
    from collections import defaultdict
    course_map: dict = defaultdict(lambda: {
        'ca': None, 'exam': None, 'total': None, 'grade': None,
        'level': None, 'units': None, 'title': None, 'code': None,
    })

    for r in rows:
        course = r.assessment.course
        code   = course.course_code
        atype  = r.assessment.type

        course_map[code]['level'] = course.level
        course_map[code]['units'] = course.credit_units
        course_map[code]['title'] = course.course_title
        course_map[code]['code']  = code

        score = float(r.score or 0)
        if atype == 'CA':
            course_map[code]['ca'] = score
        elif atype == 'exam':
            course_map[code]['exam'] = score

    result_list = []
    for code, info in course_map.items():
        ca   = info['ca']
        exam = info['exam']
        total = None
        grade = None
        remark = None
        if ca is not None and exam is not None:
            total = round(ca + exam, 1)
            grade, _ = _grade_and_points(total)
            if grade == 'F':
                remark = 'Failed'
            elif grade == 'E':
                remark = 'Watch'
        result_list.append({
            'level':       info['level'],
            'courseCode':  info['code'],
            'courseTitle': info['title'],
            'units':       info['units'],
            'ca':          ca,
            'exam':        exam,
            'total':       total,
            'grade':       grade,
            'remark':      remark,
            'semesterGpa': _calc_semester_gpa(course_map, info['level']),
            'cumulativeGpa': float(student.cgpa or 0),
        })

    return result_list


def _calc_semester_gpa(course_map, level):
    level_courses = [v for v in course_map.values() if v.get('level') == level]
    total_points = 0
    total_units  = 0
    for c in level_courses:
        ca, exam = c.get('ca'), c.get('exam')
        if ca is not None and exam is not None:
            total = ca + exam
            _, gp = _grade_and_points(total)
            units = c.get('units') or 3
            total_points += gp * units
            total_units  += units
    if total_units == 0:
        return None
    return round(total_points / total_units, 2)


@router.get('/')
def list_results(
    student_id: str = None,
    session: str = None,
    department: str = None,   # department code filter
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    from ..models.models import Assessment as Assess, Course as C, Department as Dept
    query = db.query(Result)

    if student_id:
        query = query.filter(Result.student_id == student_id)
    if session:
        query = query.filter(Result.session == session)

    results = query.limit(500).all()
    out = []
    for r in results:
        s = r.student
        a = r.assessment
        c = a.course if a else None
        dept = c.department if c else None

        # Department filter
        if department and dept and dept.code != department:
            continue

        student_name = f'{s.user.first_name} {s.user.last_name}'.strip() if s and s.user else '—'
        course_code  = c.course_code if c else '—'
        atype        = a.type if a else 'CA'
        score        = float(r.score or 0)

        # Find paired result (CA + exam) for same student+course
        is_ca   = atype == 'CA'
        is_exam = atype == 'exam'

        out.append({
            'result_id':    r.result_id,
            'studentName':  student_name,
            'student_name': student_name,
            'matric':       s.matric_number if s else '—',
            'courseCode':   course_code,
            'course_code':  course_code,
            'grade':        r.grade or '—',
            'session':      r.session,
            'ca':           round(score, 1) if is_ca else None,
            'exam':         round(score, 1) if is_exam else None,
            'total':        None,
            'lecturerName': _get_lecturer_name(a),
            'flagged':      r.grade in ('E', 'F') if r.grade else False,
            'score':        score,
        })

    # Merge CA + exam scores per student per course
    merged: dict = {}
    for row in out:
        key = f"{row['matric']}_{row['courseCode']}"
        if key not in merged:
            merged[key] = row.copy()
        else:
            if row['ca'] is not None:
                merged[key]['ca'] = row['ca']
            if row['exam'] is not None:
                merged[key]['exam'] = row['exam']

    for row in merged.values():
        ca   = row.get('ca')
        exam = row.get('exam')
        if ca is not None and exam is not None:
            row['total'] = round(ca + exam, 1)
            grade, _ = _grade_and_points(row['total'])
            row['grade'] = grade
            row['flagged'] = grade in ('E', 'F')

    return list(merged.values())


def _get_lecturer_name(assessment) -> str:
    if not assessment or not assessment.lecturer:
        return '—'
    lec = assessment.lecturer
    if lec.user:
        return f'{lec.user.first_name} {lec.user.last_name}'.strip()
    return lec.staff_id or '—'
