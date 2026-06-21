from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List, Any
from datetime import datetime

# ─── Auth ────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str
    role: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    user: dict

class UserMe(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: str
    email: str
    role: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    # student extras (populated when role==student)
    matric_number: Optional[str] = None
    level: Optional[int] = None
    department: Optional[str] = None
    cgpa: Optional[str] = None
    session: Optional[str] = None
    # lecturer extras
    staff_id: Optional[str] = None
    rank: Optional[str] = None

# ─── Dashboard ───────────────────────────────────────────────────────────────

class TrendPoint(BaseModel):
    label: str
    gpa: str

class RiskBreakdown(BaseModel):
    subject: str
    score: float

class StudentDashboard(BaseModel):
    cgpa: str
    cgpaDelta: str
    riskLevel: str
    confidence: str
    courseCount: int
    assessments: int
    assessmentsPending: int
    trend: List[TrendPoint]
    riskBreakdown: List[RiskBreakdown]
    aiRecommendation: Optional[str]

class AtRiskStudent(BaseModel):
    name: str
    course: str
    risk: str

class ScoreDist(BaseModel):
    values: List[float]
    labels: List[str]

class LecturerDashboard(BaseModel):
    totalStudents: int
    atRiskCount: int
    pendingResults: int
    unreadAlerts: int
    courseCount: int
    atRiskStudents: List[AtRiskStudent]
    scoreDistribution: ScoreDist

class ActivityItem(BaseModel):
    icon: str
    text: str
    time: str

class RiskDist(BaseModel):
    high: int
    medium: int
    low: int

class AdminDashboard(BaseModel):
    totalStudents: int
    totalLecturers: int
    totalCourses: int
    atRiskCount: int
    predictionsRun: int
    notificationsSent: int
    institutionName: str
    riskDistribution: RiskDist
    recentActivity: List[ActivityItem]

# ─── Students ────────────────────────────────────────────────────────────────

class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    student_id: str
    matric_number: str
    level: int
    cgpa: Optional[str]
    status: str
    gender: Optional[str]
    name: str
    email: str
    department: Optional[str]

class StudentDetailOut(StudentOut):
    session_admitted: Optional[str]
    date_of_birth: Optional[Any]

# ─── Courses ─────────────────────────────────────────────────────────────────

class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    course_id: str
    course_code: str
    course_title: str
    credit_units: int
    level: int
    semester: str
    is_elective: bool
    department: Optional[str]

# ─── Results ─────────────────────────────────────────────────────────────────

class MyResultItem(BaseModel):
    level: int
    courseCode: str
    courseTitle: str
    units: int
    ca: Optional[float]
    exam: Optional[float]
    total: Optional[float]
    grade: Optional[str]
    remark: Optional[str]
    semesterGpa: Optional[float]
    cumulativeGpa: Optional[float]

class ResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    result_id: str
    student_name: str
    matric: str
    course_code: str
    score: Optional[float]
    grade: Optional[str]
    session: Optional[str]

class ScoreEntry(BaseModel):
    student_id: Optional[str] = None
    studentId:  Optional[str] = None   # camelCase alias from frontend
    score: float

    def get_student_id(self) -> Optional[str]:
        return self.student_id or self.studentId

class ScoresSubmit(BaseModel):
    scores: List[ScoreEntry]

# ─── Assessments ─────────────────────────────────────────────────────────────

class AssessmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    assessment_id: str
    course_code: str
    course_title: str
    type: str
    title: Optional[str]
    max_score: float
    weight_percent: float
    date_conducted: Optional[Any]

class AssessmentCreate(BaseModel):
    course_id: str
    type: str
    title: Optional[str] = None
    max_score: float = 100
    weight_percent: float = 30
    date_conducted: Optional[str] = None

# ─── Notifications ───────────────────────────────────────────────────────────

class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    notification_id: str
    title: str
    body: str
    type: str
    is_read: bool
    created_at: datetime

# ─── Users ───────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: str
    email: str
    role: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    created_at: datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str
    first_name: str
    last_name: str
    department_id: Optional[str] = None
    staff_id: Optional[str] = None
    matric_number: Optional[str] = None
    level: Optional[int] = 100
    gender: Optional[str] = None

class UserUpdateMe(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    name: Optional[str] = None          # single-field name from SettingsPage
    phone: Optional[str] = None
    email: Optional[str] = None         # accepted but not stored (read-only)

class PreferencesUpdate(BaseModel):
    # Fields used by SettingsPage
    aiPred:   Optional[bool] = None
    atRisk:   Optional[bool] = None
    results:  Optional[bool] = None
    email:    Optional[bool] = None
    # Fields used by backend internally
    emailNotifications: Optional[bool] = None
    riskAlerts:         Optional[bool] = None

# ─── Departments ─────────────────────────────────────────────────────────────

class DepartmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    department_id: str
    name: str
    code: Optional[str]
    hod_name: Optional[str]
    faculty: Optional[str]
    student_count: int = 0
    lecturer_count: int = 0

class DepartmentCreate(BaseModel):
    name: str
    code: str
    hod_name: Optional[str] = None
    faculty_id: Optional[str] = None

# ─── Uploads ─────────────────────────────────────────────────────────────────

class UploadHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    filename: str
    type: str
    records: int
    uploadedBy: str
    date: str
    status: str
    errorCount: int = 0

# ─── Predictions ─────────────────────────────────────────────────────────────

class WeakArea(BaseModel):
    subject: str
    topics: str
    risk: str

class MyPrediction(BaseModel):
    predictedCgpa: str
    predictedRisk: str
    classification: str
    classificationFull: str
    weakAreas: List[WeakArea]
    strongAreas: List[WeakArea]
    recommendation: Optional[str]
    confidence: Optional[str]

class DeptPrediction(BaseModel):
    department: str
    students: int
    highRisk: str
    mediumRisk: str
    lowRisk: str
    avgCgpa: str

class PredictionsOverview(BaseModel):
    accuracy: str
    f1Score: str
    totalPredictions: int
    recommendations: int
    lastRetrain: str
    retrainTrigger: str
    byDepartment: List[DeptPrediction]

# ─── At-Risk ─────────────────────────────────────────────────────────────────

class AtRiskAlert(BaseModel):
    id: str
    name: str
    matric: str
    weaknesses: List[str]
    risk: str
    recommendedAction: str
    riskScore: Optional[float] = None

# ─── Audit Log ───────────────────────────────────────────────────────────────

class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    log_id: str
    action: str
    entity: Optional[str]
    entity_id: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
    user_name: Optional[str] = None
    user_role: Optional[str] = None
