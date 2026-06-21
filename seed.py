"""
Database seeder — creates Bowen University demo data.

Run:  python seed.py
Env:  Reads DATABASE_URL from .env
"""
import os
import sys
import random
import numpy as np
from datetime import date, datetime
from pathlib import Path

# Load .env
from dotenv import load_dotenv
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent))

from app.database import Base, engine, SessionLocal
from app.models.models import (
    University, Faculty, Department, User, Student, Lecturer,
    Course, CourseRegistration, Assessment, Result, Prediction,
    Recommendation, Notification, AuditLog, UploadHistory,
)
from app.services.auth import hash_password
from app.services.ml import (
    build_features_from_results, predict_student, get_model_metrics, _load_or_train,
    DEPT_MAP,
)
from app.services.claude_ai import generate_recommendation

rng = random.Random(42)
np_rng = np.random.default_rng(42)

# ─── Constants ────────────────────────────────────────────────────────────────
DEPTS = [
    {'name': 'Computer Science',          'code': 'CSC', 'hod': 'Prof. A. Olawale'},
    {'name': 'Mathematics',               'code': 'MAT', 'hod': 'Dr. B. Adeyemi'},
    {'name': 'Electrical Engineering',    'code': 'EEE', 'hod': 'Prof. C. Ibrahim'},
    {'name': 'Physics',                   'code': 'PHY', 'hod': 'Dr. D. Okonkwo'},
    {'name': 'Chemistry',                 'code': 'CHM', 'hod': 'Dr. E. Yakubu'},
]

COURSES_BY_DEPT = {
    'CSC': [
        ('CSC101', 'Introduction to Computing',    3, 100, 'first'),
        ('CSC102', 'Programming Fundamentals',      3, 100, 'second'),
        ('CSC201', 'Data Structures',               3, 200, 'first'),
        ('CSC202', 'Computer Architecture',         3, 200, 'second'),
        ('CSC301', 'Algorithms & Complexity',       3, 300, 'first'),
        ('CSC302', 'Database Systems',              3, 300, 'second'),
        ('CSC401', 'Software Engineering',          3, 400, 'first'),
        ('CSC402', 'Artificial Intelligence',       3, 400, 'second'),
        ('CSC501', 'Machine Learning',              3, 500, 'first'),
    ],
    'MAT': [
        ('MAT101', 'Calculus I',                    3, 100, 'first'),
        ('MAT102', 'Calculus II',                   3, 100, 'second'),
        ('MAT201', 'Linear Algebra',                3, 200, 'first'),
        ('MAT301', 'Numerical Methods',             3, 300, 'first'),
        ('MAT302', 'Real Analysis',                 3, 300, 'second'),
        ('MAT401', 'Abstract Algebra',              3, 400, 'first'),
    ],
    'EEE': [
        ('EEE101', 'Electric Circuits I',           3, 100, 'first'),
        ('EEE201', 'Electronics I',                 3, 200, 'first'),
        ('EEE301', 'Circuit Theory',                3, 300, 'first'),
        ('EEE302', 'Digital Electronics',           3, 300, 'second'),
        ('EEE401', 'Control Systems',               3, 400, 'first'),
        ('EEE501', 'Power Systems',                 3, 500, 'first'),
    ],
    'PHY': [
        ('PHY101', 'Mechanics',                     3, 100, 'first'),
        ('PHY201', 'Electromagnetism',              3, 200, 'first'),
        ('PHY301', 'Quantum Mechanics',             3, 300, 'first'),
        ('PHY401', 'Nuclear Physics',               3, 400, 'first'),
    ],
    'CHM': [
        ('CHM101', 'General Chemistry I',           3, 100, 'first'),
        ('CHM201', 'Organic Chemistry',             3, 200, 'first'),
        ('CHM301', 'Physical Chemistry',            3, 300, 'first'),
        ('CHM401', 'Industrial Chemistry',          3, 400, 'first'),
    ],
}

GES_COURSES = [
    ('GES101', 'Use of English',               2, 100, 'first'),
    ('GES201', 'Entrepreneurship',             2, 200, 'first'),
    ('GES301', 'Technical Writing',            2, 300, 'first'),
    ('GES401', 'Ethics & Governance',          2, 400, 'first'),
]

FIRST_NAMES = [
    'Chisom','Emeka','Fatima','Ngozi','Tunde','Bisi','Kemi','Seun','Ayo','Femi',
    'Adaeze','Chidi','Uche','Amaka','Obinna','Sola','Yemi','Dami','Tolu','Kola',
    'Aisha','Mahmud','Ibrahim','Zainab','Musa','Hauwa','Yusuf','Bashir','Fatimah','Ahmed',
    'Blessing','Grace','Faith','Joy','Daniel','Samuel','Mary','Esther','Abel','Ruth',
    'Victor','Peace','Sunday','Monday','Goodness','Divine','Precious','Mercy','Love','David',
]

LAST_NAMES = [
    'Adaeze','Okafor','Yusuf','Nwosu','Adeyemi','Babatunde','Ibrahim','Okonkwo','Adesanya','Adeyinka',
    'Musa','Olawale','Chukwu','Eze','Nwachukwu','Adekoya','Obasi','Okeke','Abiodun','Osei',
    'Hassan','Suleiman','Danladi','Usman','Garba','Bello','Mohammed','Aliyu','Yakubu','Inuwa',
    'Obi','Ike','Amadi','Nwofor','Ofili','Ogbu','Ugwu','Orji','Igwe','Nweze',
    'Ojo','Ayoola','Afolabi','Taiwo','Kehinde','Adekunle','Adeleke','Akintola','Adesola','Akinola',
]

GENDERS = ['Male', 'Female']

# ─── Helpers ─────────────────────────────────────────────────────────────────

def _fname():  return rng.choice(FIRST_NAMES)
def _lname():  return rng.choice(LAST_NAMES)
def _gender(): return rng.choice(GENDERS)


def _grade_and_gp(total: float):
    if total >= 70:   return 'A', 5.0
    elif total >= 60: return 'B', 4.0
    elif total >= 50: return 'C', 3.0
    elif total >= 45: return 'D', 2.0
    elif total >= 40: return 'E', 1.0
    else:             return 'F', 0.0


def _calc_cgpa(grade_points: list, units: list) -> float:
    total_gp    = sum(gp * u for gp, u in zip(grade_points, units))
    total_units = sum(units)
    return round(total_gp / total_units, 2) if total_units else 0.0


# ─── Main seeder ─────────────────────────────────────────────────────────────

def seed():
    print('Creating tables …')
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Skip if already seeded
        if db.query(University).first():
            print('Database already seeded. Skipping.')
            return

        print('Seeding Bowen University …')

        # ── University ──────────────────────────────────────────────────
        uni = University(
            name             = 'Bowen University',
            abbreviation     = 'BUI',
            address          = 'Iwo, Osun State, Nigeria',
            established_year = 2001,
        )
        db.add(uni)
        db.flush()

        # ── Faculty ──────────────────────────────────────────────────────
        fac = Faculty(
            university_id = uni.university_id,
            name          = 'College of Computing and Communication Studies',
            dean_name     = 'Prof. O. Adebisi',
            code          = 'CCCS',
        )
        db.add(fac)
        db.flush()

        # ── Departments ──────────────────────────────────────────────────
        dept_objs = {}
        for d in DEPTS:
            dept = Department(
                faculty_id = fac.faculty_id,
                name       = d['name'],
                hod_name   = d['hod'],
                code       = d['code'],
            )
            db.add(dept)
            db.flush()
            dept_objs[d['code']] = dept

        # ── Courses (including GES) ──────────────────────────────────────
        course_objs: dict = {}
        for code, dept_courses in COURSES_BY_DEPT.items():
            dept = dept_objs[code]
            for c in dept_courses:
                obj = Course(
                    department_id = dept.department_id,
                    course_code   = c[0],
                    course_title  = c[1],
                    credit_units  = c[2],
                    level         = c[3],
                    semester      = c[4],
                )
                db.add(obj)
                db.flush()
                course_objs[c[0]] = obj

        for g in GES_COURSES:
            obj = Course(
                department_id = dept_objs['CSC'].department_id,
                course_code   = g[0],
                course_title  = g[1],
                credit_units  = g[2],
                level         = g[3],
                semester      = g[4],
            )
            db.add(obj)
            db.flush()
            course_objs[g[0]] = obj

        db.commit()

        # ── Admin user ───────────────────────────────────────────────────
        admin_user = User(
            email         = 'admin@bowen.edu.ng',
            password_hash = hash_password('Admin@123'),
            role          = 'admin',
            first_name    = 'System',
            last_name     = 'Administrator',
        )
        db.add(admin_user)
        db.flush()

        # ── Lecturers (6 per department = 30 total, then specific demo) ──
        lecturer_user = User(
            email         = 'dr.okafor@bowen.edu.ng',
            password_hash = hash_password('Lecturer@123'),
            role          = 'lecturer',
            first_name    = 'Dr. A.',
            last_name     = 'Okafor',
        )
        db.add(lecturer_user)
        db.flush()

        lec_obj = Lecturer(
            user_id       = lecturer_user.user_id,
            department_id = dept_objs['CSC'].department_id,
            staff_id      = 'BUI/LEC/0001',
            rank          = 'Senior Lecturer',
            specialization= 'Algorithms & AI',
        )
        db.add(lec_obj)
        db.flush()

        # More lecturers (one per dept)
        for idx, (code, dept) in enumerate(dept_objs.items()):
            if code == 'CSC':
                continue
            lu = User(
                email         = f'lecturer{idx}@bowen.edu.ng',
                password_hash = hash_password('Lecturer@123'),
                role          = 'lecturer',
                first_name    = f'Dr.{_fname()}',
                last_name     = _lname(),
            )
            db.add(lu)
            db.flush()
            lo = Lecturer(
                user_id       = lu.user_id,
                department_id = dept.department_id,
                staff_id      = f'BUI/LEC/00{idx+2:02d}',
                rank          = rng.choice(['Lecturer I', 'Lecturer II', 'Senior Lecturer', 'Associate Professor']),
            )
            db.add(lo)

        db.flush()

        # Also create assessments for CSC301
        csc301 = course_objs.get('CSC301')
        if csc301:
            ca_assess = Assessment(
                course_id      = csc301.course_id,
                lecturer_id    = lec_obj.lecturer_id,
                type           = 'CA',
                title          = 'CSC301 Continuous Assessment',
                max_score      = 30,
                weight_percent = 30,
            )
            exam_assess = Assessment(
                course_id      = csc301.course_id,
                lecturer_id    = lec_obj.lecturer_id,
                type           = 'exam',
                title          = 'CSC301 Final Examination',
                max_score      = 70,
                weight_percent = 70,
            )
            db.add_all([ca_assess, exam_assess])
            db.flush()

        db.commit()

        # ── Demo student ─────────────────────────────────────────────────
        demo_user = User(
            email         = 'israel@bowen.edu.ng',
            password_hash = hash_password('Student@123'),
            role          = 'student',
            first_name    = 'Israel',
            last_name     = 'Bamidele',
        )
        db.add(demo_user)
        db.flush()

        demo_student = Student(
            user_id         = demo_user.user_id,
            department_id   = dept_objs['CSC'].department_id,
            matric_number   = 'CSC/22/0001',
            level           = 300,
            session_admitted= '2022/2023',
            cgpa            = 3.41,
            gender          = 'Female',
        )
        db.add(demo_student)
        db.flush()

        # Register demo student in CSC 300-level courses + GES301
        demo_courses = ['CSC301', 'CSC302', 'GES301']
        for cc in demo_courses:
            c = course_objs.get(cc)
            if c:
                reg = CourseRegistration(
                    student_id = demo_student.student_id,
                    course_id  = c.course_id,
                    session    = '2024/2025',
                    semester   = 'first',
                    status     = 'registered',
                )
                db.add(reg)

        db.flush()
        # Add scores for demo student
        demo_scores = {
            'CSC301': (28, 57),   # CA=28, Exam=57 → Total=85 → A
            'CSC302': (22, 43),   # B
            'GES301': (29, 61),   # A
        }
        for cc, (ca_s, ex_s) in demo_scores.items():
            c = course_objs.get(cc)
            if not c:
                continue

            ca_a = db.query(Assessment).filter(
                Assessment.course_id == c.course_id, Assessment.type == 'CA'
            ).first()
            if not ca_a:
                ca_a = Assessment(course_id=c.course_id, lecturer_id=lec_obj.lecturer_id,
                                  type='CA', title=f'{cc} CA', max_score=30, weight_percent=30)
                db.add(ca_a); db.flush()

            ex_a = db.query(Assessment).filter(
                Assessment.course_id == c.course_id, Assessment.type == 'exam'
            ).first()
            if not ex_a:
                ex_a = Assessment(course_id=c.course_id, lecturer_id=lec_obj.lecturer_id,
                                  type='exam', title=f'{cc} Exam', max_score=70, weight_percent=70)
                db.add(ex_a); db.flush()

            total = ca_s + ex_s
            grade, gp = _grade_and_gp(total)

            db.add(Result(student_id=demo_student.student_id, assessment_id=ca_a.assessment_id,
                          score=ca_s, grade=grade, grade_point=gp, session='2024/2025',
                          uploaded_by=admin_user.user_id))
            db.add(Result(student_id=demo_student.student_id, assessment_id=ex_a.assessment_id,
                          score=ex_s, grade=grade, grade_point=gp, session='2024/2025',
                          uploaded_by=admin_user.user_id))

        db.commit()

        # ── Bulk students (150 per dept × 5) ───────────────────────────
        print('Creating 750 students …')
        STUDENTS_PER_DEPT = 150
        LEVELS = [100, 200, 300, 400, 500]
        matric_counters: dict = {code: 1 for code in COURSES_BY_DEPT}
        matric_counters['CSC'] = 2  # demo_student is CSC/22/0001

        all_students: list[Student] = [demo_student]
        global_student_idx = 1  # global counter to ensure unique emails

        for dept_code, dept_obj in dept_objs.items():
            dept_courses_keys = list(COURSES_BY_DEPT.get(dept_code, []))
            ges_keys = [g[0] for g in GES_COURSES]

            for i in range(STUDENTS_PER_DEPT):
                level = rng.choice(LEVELS)
                year  = 2022 - (level // 100 - 1)
                session_y = f'{year}/{year+1}'
                matric = f'{dept_code}/{str(year)[-2:]}/{matric_counters[dept_code]:04d}'
                matric_counters[dept_code] += 1
                global_student_idx += 1  # always increment before use

                fn, ln = _fname(), _lname()
                # use dept_code + global_student_idx to guarantee uniqueness
                email  = f'{fn.lower()}.{ln.lower()}{dept_code.lower()}{global_student_idx}@bowen.edu.ng'
                gender = _gender()

                u = User(
                    email         = email,
                    password_hash = hash_password('Student@123'),
                    role          = 'student',
                    first_name    = fn,
                    last_name     = ln,
                )
                db.add(u); db.flush()

                # Simulate ability (normal centred at 0.6, std 0.18)
                ability = np_rng.normal(0.6, 0.18)
                ability = float(np.clip(ability, 0.05, 1.0))

                s = Student(
                    user_id         = u.user_id,
                    department_id   = dept_obj.department_id,
                    matric_number   = matric,
                    level           = level,
                    session_admitted= session_y,
                    gender          = gender,
                    status          = 'active',
                )
                db.add(s); db.flush()

                # Register in level-appropriate courses
                level_courses = [c for c in dept_courses_keys if c[3] == level]
                ges_level     = [g for g in GES_COURSES if g[3] == level]
                reg_courses   = level_courses + ges_level

                result_rows_data = []
                for rc in reg_courses:
                    co = course_objs.get(rc[0])
                    if not co:
                        continue
                    db.add(CourseRegistration(
                        student_id = s.student_id,
                        course_id  = co.course_id,
                        session    = '2024/2025',
                        semester   = rc[4],
                        status     = 'completed',
                    ))

                    # Generate CA and exam scores
                    ca_score   = float(np.clip(ability * 25 + np_rng.normal(0, 3), 0, 30))
                    exam_score = float(np.clip(ability * 62 + np_rng.normal(0, 8), 0, 70))
                    total      = ca_score + exam_score

                    grade, gp  = _grade_and_gp(total)

                    # Find or create assessments
                    ca_a = db.query(Assessment).filter(
                        Assessment.course_id == co.course_id, Assessment.type == 'CA'
                    ).first()
                    if not ca_a:
                        ca_a = Assessment(course_id=co.course_id,
                                          lecturer_id=lec_obj.lecturer_id,
                                          type='CA', title=f'{rc[0]} CA',
                                          max_score=30, weight_percent=30)
                        db.add(ca_a); db.flush()

                    ex_a = db.query(Assessment).filter(
                        Assessment.course_id == co.course_id, Assessment.type == 'exam'
                    ).first()
                    if not ex_a:
                        ex_a = Assessment(course_id=co.course_id,
                                          lecturer_id=lec_obj.lecturer_id,
                                          type='exam', title=f'{rc[0]} Exam',
                                          max_score=70, weight_percent=70)
                        db.add(ex_a); db.flush()

                    db.add(Result(student_id=s.student_id, assessment_id=ca_a.assessment_id,
                                  score=round(ca_score, 1), grade=grade, grade_point=gp,
                                  session='2024/2025', uploaded_by=admin_user.user_id))
                    db.add(Result(student_id=s.student_id, assessment_id=ex_a.assessment_id,
                                  score=round(exam_score, 1), grade=grade, grade_point=gp,
                                  session='2024/2025', uploaded_by=admin_user.user_id))

                    result_rows_data.append({
                        'score': total,
                        'grade': grade,
                        'credit_units': rc[2],
                    })

                # Compute CGPA
                gps    = []
                units  = []
                for r in result_rows_data:
                    _, gp = _grade_and_gp(r['score'])
                    gps.append(gp)
                    units.append(r['credit_units'])
                cgpa_val = _calc_cgpa(gps, units)
                s.cgpa = cgpa_val

                all_students.append(s)

                # Batch commit every 50 students
                if len(all_students) % 50 == 0:
                    db.commit()
                    print(f'  … {len(all_students)} students created')

        db.commit()
        print('Running ML predictions for all students …')

        # ── ML Predictions ───────────────────────────────────────────────
        _load_or_train()

        for s in all_students:
            db.refresh(s)
            result_recs = s.results
            if not result_recs:
                continue

            dept_code = s.department.code if s.department else 'CSC'
            features  = build_features_from_results(
                [{'score': float(r.score or 0), 'grade': r.grade,
                  'credit_units': r.assessment.course.credit_units if r.assessment and r.assessment.course else 3}
                 for r in result_recs],
                level    = s.level or 300,
                dept_code= dept_code,
                gender   = s.gender or 'M',
            )

            ml_result = predict_student(features)
            risk      = ml_result['risk_level']
            conf      = float(ml_result['confidence']) / 100.0    # ensure native float
            p_cgpa    = float(ml_result['predicted_cgpa'])

            weak_areas = _derive_weak_areas_from_results(s.results)

            pred = Prediction(
                student_id       = s.student_id,
                risk_level       = risk,
                confidence_score = conf,
                predicted_cgpa   = p_cgpa,
                weak_areas       = weak_areas,
                features         = features,
            )
            db.add(pred)
            db.flush()

            # Recommendations
            student_name = f'{s.user.first_name} {s.user.last_name}'.strip() if s.user else 'Student'
            weak_only    = [w for w in weak_areas if w.get('risk') in ('high', 'medium')]
            strong_areas = [w for w in weak_areas if w.get('risk') == 'low']

            rec_text = generate_recommendation(
                student_name  = student_name,
                risk_level    = risk,
                predicted_cgpa= p_cgpa,
                weak_areas    = weak_only,
                strong_areas  = strong_areas,
                features      = features,
            )

            db.add(Recommendation(
                prediction_id = pred.prediction_id,
                student_id    = s.student_id,
                rec_text      = rec_text,
                generated_by  = 'rules',
            ))

            # At-risk notification
            if risk in ('high', 'medium') and s.user:
                db.add(Notification(
                    recipient_id = s.user_id,
                    title        = f'AI Risk Alert — {risk.upper()} Risk',
                    body         = f'Predicted CGPA: {p_cgpa:.2f}. Review your AI recommendations.',
                    type         = 'alert' if risk == 'high' else 'warning',
                ))

        db.commit()

        # ── Audit log entries ───────────────────────────────────────────
        db.add(AuditLog(user_id=admin_user.user_id, action='Seeded university data',
                        entity='University', entity_id=uni.university_id, ip_address='127.0.0.1'))
        db.add(AuditLog(user_id=admin_user.user_id, action='Ran bulk ML predictions',
                        entity='Prediction', ip_address='127.0.0.1'))
        db.add(UploadHistory(
            filename='seed_students.csv', type='students',
            records=len(all_students), uploaded_by=admin_user.user_id,
            uploaded_by_name='System Administrator',
            date=datetime.utcnow(), status='processed',
        ))

        db.commit()

        print('\n[OK] Seed complete!')
        print('  Admin    : admin@bowen.edu.ng       / Admin@123')
        print('  Lecturer : dr.okafor@bowen.edu.ng   / Lecturer@123')
        print('  Student  : israel@bowen.edu.ng      / Student@123')
        print(f'  Students : {len(all_students)}')

    finally:
        db.close()


def _derive_weak_areas_from_results(results) -> list:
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
        ca   = next((s for t, s in info['scores'] if t == 'CA'),   None)
        exam = next((s for t, s in info['scores'] if t == 'exam'), None)
        if ca is not None and exam is not None:
            total = ca + exam
        elif ca:
            total = ca / 0.30
        elif exam:
            total = exam / 0.70
        else:
            continue

        if total < 50:
            risk   = 'high'
            topics = f'Score: {total:.0f}% — Needs urgent attention'
        elif total < 60:
            risk   = 'medium'
            topics = f'Score: {total:.0f}% — Below average'
        else:
            risk   = 'low'
            topics = f'Score: {total:.0f}% — Good performance'

        areas.append({'subject': f'{info["title"]} ({code})', 'topics': topics, 'risk': risk})

    return sorted(areas, key=lambda a: {'high': 0, 'medium': 1, 'low': 2}[a['risk']])


if __name__ == '__main__':
    seed()
