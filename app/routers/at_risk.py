from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_role
from ..models.models import User, Student, Prediction, Recommendation

router = APIRouter(prefix='/at-risk', tags=['at-risk'])


@router.get('/')
def list_at_risk(
    risk: str = None,
    course_id: str = None,
    current_user: User = Depends(require_role('lecturer', 'admin')),
    db: Session = Depends(get_db),
):
    """Return at-risk student alerts for the lecturer's department (or all for admin)."""
    if current_user.role == 'lecturer' and current_user.lecturer:
        dept_id = current_user.lecturer.department_id
        students = db.query(Student).filter(Student.department_id == dept_id).all()
    else:
        students = db.query(Student).all()

    out = []
    for student in students:
        pred = (
            db.query(Prediction)
            .filter(Prediction.student_id == student.student_id)
            .order_by(Prediction.predicted_at.desc())
            .first()
        )
        if not pred:
            continue
        rl = pred.risk_level or 'low'
        if rl not in ('high', 'medium'):
            continue
        if risk and rl != risk:
            continue

        # Last recommendation
        rec = (
            db.query(Recommendation)
            .filter(Recommendation.student_id == student.student_id)
            .order_by(Recommendation.created_at.desc())
            .first()
        )
        rec_action = 'Follow up with student' if not rec else _first_line(rec.rec_text)

        # Weak subjects
        weak_areas = pred.weak_areas or []
        weaknesses = [w.get('subject', '').split('(')[0].strip() for w in weak_areas if w.get('risk') in ('high', 'medium')][:3]

        name = f'{student.user.first_name} {student.user.last_name}'.strip() if student.user else '—'
        out.append({
            'id':                student.student_id,
            'name':              name,
            'matric':            student.matric_number,
            'weaknesses':        weaknesses,
            'risk':              rl,
            'riskScore':         round(float(pred.confidence_score or 0), 3),
            'recommendedAction': rec_action,
        })

    # Sort by risk (high first), then score
    out.sort(key=lambda x: (0 if x['risk'] == 'high' else 1, -x['riskScore']))
    return out


def _first_line(text: str) -> str:
    if not text:
        return 'Follow up with student'
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    first = lines[0] if lines else text
    # Remove leading '1.' numbering
    if first and first[0].isdigit() and '.' in first:
        first = first.split('.', 1)[-1].strip()
    return first[:120]
