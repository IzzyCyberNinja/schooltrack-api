import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean, Text, Date, DateTime,
    ForeignKey, Numeric, Enum as SAEnum, JSON,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base

def new_uuid():
    return str(uuid.uuid4())


class University(Base):
    __tablename__ = 'universities'
    university_id   = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    name            = Column(String(200), nullable=False)
    abbreviation    = Column(String(20))
    address         = Column(Text)
    established_year= Column(Integer)
    created_at      = Column(DateTime, default=datetime.utcnow)

    faculties = relationship('Faculty', back_populates='university')


class Faculty(Base):
    __tablename__ = 'faculties'
    faculty_id    = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    university_id = Column(UUID(as_uuid=False), ForeignKey('universities.university_id'))
    name          = Column(String(150), nullable=False)
    dean_name     = Column(String(100))
    code          = Column(String(10), unique=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    university    = relationship('University', back_populates='faculties')
    departments   = relationship('Department', back_populates='faculty')


class Department(Base):
    __tablename__ = 'departments'
    department_id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    faculty_id    = Column(UUID(as_uuid=False), ForeignKey('faculties.faculty_id'))
    name          = Column(String(150), nullable=False)
    hod_name      = Column(String(100))
    code          = Column(String(10), unique=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    faculty     = relationship('Faculty', back_populates='departments')
    students    = relationship('Student', back_populates='department')
    lecturers   = relationship('Lecturer', back_populates='department')
    courses     = relationship('Course', back_populates='department')


class User(Base):
    __tablename__ = 'users'
    user_id       = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    email         = Column(String(200), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role          = Column(SAEnum('student', 'lecturer', 'admin', name='user_role'), nullable=False)
    first_name    = Column(String(100))
    last_name     = Column(String(100))
    phone         = Column(String(20))
    is_active     = Column(Boolean, default=True)
    last_login    = Column(DateTime)
    created_at    = Column(DateTime, default=datetime.utcnow)
    # notification preferences (stored as JSON)
    preferences   = Column(JSON, default=lambda: {'emailNotifications': True, 'riskAlerts': True})

    student  = relationship('Student',  back_populates='user', uselist=False)
    lecturer = relationship('Lecturer', back_populates='user', uselist=False)
    notifications_received = relationship('Notification', foreign_keys='Notification.recipient_id', back_populates='recipient')
    audit_logs = relationship('AuditLog', back_populates='user')


class Student(Base):
    __tablename__ = 'students'
    student_id      = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id         = Column(UUID(as_uuid=False), ForeignKey('users.user_id'), unique=True)
    department_id   = Column(UUID(as_uuid=False), ForeignKey('departments.department_id'))
    matric_number   = Column(String(20), unique=True, nullable=False)
    level           = Column(Integer, default=100)  # 100,200,300,400,500
    session_admitted= Column(String(10))
    cgpa            = Column(Numeric(3, 2), default=0.00)
    target_cgpa     = Column(Numeric(3, 2), nullable=True)   # student-set target
    status          = Column(SAEnum('active', 'graduated', 'deferred', name='student_status'), default='active')
    gender          = Column(String(10))
    date_of_birth   = Column(Date)

    user            = relationship('User', back_populates='student')
    department      = relationship('Department', back_populates='students')
    registrations   = relationship('CourseRegistration', back_populates='student')
    results         = relationship('Result', back_populates='student')
    predictions     = relationship('Prediction', back_populates='student')
    recommendations = relationship('Recommendation', back_populates='student')


class Lecturer(Base):
    __tablename__ = 'lecturers'
    lecturer_id   = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id       = Column(UUID(as_uuid=False), ForeignKey('users.user_id'), unique=True)
    department_id = Column(UUID(as_uuid=False), ForeignKey('departments.department_id'))
    staff_id      = Column(String(20), unique=True)
    rank          = Column(String(50))
    specialization= Column(String(100))

    user        = relationship('User', back_populates='lecturer')
    department  = relationship('Department', back_populates='lecturers')
    assessments = relationship('Assessment', back_populates='lecturer')


class Course(Base):
    __tablename__ = 'courses'
    course_id    = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    department_id= Column(UUID(as_uuid=False), ForeignKey('departments.department_id'))
    course_code  = Column(String(10), unique=True, nullable=False)
    course_title = Column(String(200), nullable=False)
    credit_units = Column(Integer, default=3)
    level        = Column(Integer, default=100)
    semester     = Column(SAEnum('first', 'second', name='semester_type'), default='first')
    is_elective  = Column(Boolean, default=False)

    department    = relationship('Department', back_populates='courses')
    registrations = relationship('CourseRegistration', back_populates='course')
    assessments   = relationship('Assessment', back_populates='course')


class CourseRegistration(Base):
    __tablename__ = 'course_registrations'
    registration_id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    student_id      = Column(UUID(as_uuid=False), ForeignKey('students.student_id'))
    course_id       = Column(UUID(as_uuid=False), ForeignKey('courses.course_id'))
    session         = Column(String(10))
    semester        = Column(String(10))
    status          = Column(SAEnum('registered', 'dropped', 'completed', name='reg_status'), default='registered')
    registered_at   = Column(DateTime, default=datetime.utcnow)

    student = relationship('Student', back_populates='registrations')
    course  = relationship('Course',  back_populates='registrations')


class Assessment(Base):
    __tablename__ = 'assessments'
    assessment_id  = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    course_id      = Column(UUID(as_uuid=False), ForeignKey('courses.course_id'))
    lecturer_id    = Column(UUID(as_uuid=False), ForeignKey('lecturers.lecturer_id'))
    type           = Column(SAEnum('CA', 'exam', 'quiz', 'assignment', name='assessment_type'), default='CA')
    title          = Column(String(200))
    max_score      = Column(Numeric(5, 2), default=100)
    weight_percent = Column(Numeric(5, 2), default=30)
    date_conducted = Column(Date)

    course   = relationship('Course',   back_populates='assessments')
    lecturer = relationship('Lecturer', back_populates='assessments')
    results  = relationship('Result',   back_populates='assessment')


class Result(Base):
    __tablename__ = 'results'
    result_id     = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    student_id    = Column(UUID(as_uuid=False), ForeignKey('students.student_id'))
    assessment_id = Column(UUID(as_uuid=False), ForeignKey('assessments.assessment_id'))
    score         = Column(Numeric(5, 2))
    grade         = Column(String(5))
    grade_point   = Column(Numeric(3, 2))
    session       = Column(String(10))
    uploaded_by   = Column(UUID(as_uuid=False), ForeignKey('users.user_id'))
    uploaded_at   = Column(DateTime, default=datetime.utcnow)
    remarks       = Column(Text)

    student    = relationship('Student',    back_populates='results')
    assessment = relationship('Assessment', back_populates='results')


class Prediction(Base):
    __tablename__ = 'predictions'
    prediction_id    = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    student_id       = Column(UUID(as_uuid=False), ForeignKey('students.student_id'))
    model_version    = Column(String(20), default='1.0')
    predicted_cgpa   = Column(Numeric(3, 2))
    risk_level       = Column(SAEnum('low', 'medium', 'high', name='risk_level'), default='low')
    weak_areas       = Column(JSON, default=list)
    confidence_score = Column(Numeric(4, 3))
    # embedding stored as JSON array (pgvector optional)
    embedding        = Column(JSON)
    predicted_at     = Column(DateTime, default=datetime.utcnow)
    # extra fields for the ML feature vector
    features         = Column(JSON)

    student         = relationship('Student', back_populates='predictions')
    recommendations = relationship('Recommendation', back_populates='prediction')


class Recommendation(Base):
    __tablename__ = 'recommendations'
    rec_id        = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    prediction_id = Column(UUID(as_uuid=False), ForeignKey('predictions.prediction_id'))
    student_id    = Column(UUID(as_uuid=False), ForeignKey('students.student_id'))
    rec_text      = Column(Text)
    generated_by  = Column(SAEnum('claude', 'rules', name='rec_source'), default='claude')
    course_id     = Column(UUID(as_uuid=False), ForeignKey('courses.course_id'), nullable=True)
    is_read       = Column(Boolean, default=False)
    created_at    = Column(DateTime, default=datetime.utcnow)

    prediction = relationship('Prediction', back_populates='recommendations')
    student    = relationship('Student',    back_populates='recommendations')


class Notification(Base):
    __tablename__ = 'notifications'
    notification_id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    sender_id       = Column(UUID(as_uuid=False), ForeignKey('users.user_id'), nullable=True)
    recipient_id    = Column(UUID(as_uuid=False), ForeignKey('users.user_id'))
    title           = Column(String(200))
    body            = Column(Text)
    type            = Column(String(50), default='info')  # info, warning, alert
    is_read         = Column(Boolean, default=False)
    created_at      = Column(DateTime, default=datetime.utcnow)

    recipient = relationship('User', foreign_keys=[recipient_id], back_populates='notifications_received')


class AuditLog(Base):
    __tablename__ = 'audit_logs'
    log_id     = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id    = Column(UUID(as_uuid=False), ForeignKey('users.user_id'), nullable=True)
    action     = Column(String(100))
    entity     = Column(String(100))
    entity_id  = Column(String(100))
    ip_address = Column(String(50))
    details    = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship('User', back_populates='audit_logs')


class UploadHistory(Base):
    __tablename__ = 'upload_history'
    id           = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    filename     = Column(String(300))
    type         = Column(String(50))   # students, results, registrations
    records      = Column(Integer, default=0)
    uploaded_by  = Column(UUID(as_uuid=False), ForeignKey('users.user_id'))
    date         = Column(DateTime, default=datetime.utcnow)
    status       = Column(String(20), default='processed')  # processed, error, processing
    error_count  = Column(Integer, default=0)
    uploaded_by_name = Column(String(200))
