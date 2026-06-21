import { lazy } from 'react';

// Student
const StudentHome       = lazy(() => import('../pages/student/StudentHome.jsx'));
const StudentResults    = lazy(() => import('../pages/student/StudentResults.jsx'));
const StudentCourses    = lazy(() => import('../pages/student/StudentCourses.jsx'));
const StudentPrediction = lazy(() => import('../pages/student/StudentPrediction.jsx'));

// Lecturer
const LecturerHome        = lazy(() => import('../pages/lecturer/LecturerHome.jsx'));
const LecturerStudents    = lazy(() => import('../pages/lecturer/LecturerStudents.jsx'));
const LecturerAssessments = lazy(() => import('../pages/lecturer/LecturerAssessments.jsx'));
const LecturerResults     = lazy(() => import('../pages/lecturer/LecturerResults.jsx'));
const LecturerAlerts      = lazy(() => import('../pages/lecturer/LecturerAlerts.jsx'));

// Admin
const AdminHome        = lazy(() => import('../pages/admin/AdminHome.jsx'));
const AdminUsers       = lazy(() => import('../pages/admin/AdminUsers.jsx'));
const AdminDepartments = lazy(() => import('../pages/admin/AdminDepartments.jsx'));
const AdminUpload      = lazy(() => import('../pages/admin/AdminUpload.jsx'));
const AdminResults     = lazy(() => import('../pages/admin/AdminResults.jsx'));
const AdminPredictions = lazy(() => import('../pages/admin/AdminPredictions.jsx'));
const AdminAudit       = lazy(() => import('../pages/admin/AdminAudit.jsx'));

// Shared
const CoursesPage  = lazy(() => import('../components/shared/CoursesPage.jsx'));
const NotifPage    = lazy(() => import('../components/shared/NotifPage.jsx'));
const SettingsPage = lazy(() => import('../components/shared/SettingsPage.jsx'));

const PAGE_COMPONENTS = {
  's-home':        StudentHome,
  's-results':     StudentResults,
  's-courses':     StudentCourses,
  's-prediction':  StudentPrediction,
  's-notifs':      NotifPage,
  's-settings':    SettingsPage,

  'l-home':        LecturerHome,
  'l-courses':     CoursesPage,
  'l-students':    LecturerStudents,
  'l-assessments': LecturerAssessments,
  'l-alerts':      LecturerAlerts,
  'l-results':     LecturerResults,
  'l-notifs':      NotifPage,
  'l-settings':    SettingsPage,

  'a-home':        AdminHome,
  'a-users':       AdminUsers,
  'a-departments': AdminDepartments,
  'a-upload':      AdminUpload,
  'a-courses':     CoursesPage,
  'a-results':     AdminResults,
  'a-predictions': AdminPredictions,
  'a-notifs':      NotifPage,
  'a-audit':       AdminAudit,
  'a-settings':    SettingsPage,
};

export default PAGE_COMPONENTS;
