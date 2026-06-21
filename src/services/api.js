const BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api';

function authHeaders() {
  const token = localStorage.getItem('token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

/** Strip undefined / null / '' before building a query string. */
function qs(params = {}) {
  const clean = Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '' && v !== 'undefined')
  );
  const s = new URLSearchParams(clean).toString();
  return s ? `?${s}` : '';
}

async function request(method, path, body) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
  };
  if (body !== undefined) opts.body = JSON.stringify(body);
  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(text || `${res.status} ${res.statusText}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

async function uploadFile(path, formData) {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: authHeaders(),
    body: formData,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(text || `${res.status} ${res.statusText}`);
  }
  return res.json();
}

const get  = (path)        => request('GET',    path);
const post = (path, body)  => request('POST',   path, body);
const patch= (path, body)  => request('PATCH',  path, body);
const del  = (path)        => request('DELETE', path);

export const api = {
  auth: {
    login:  (creds) => post('/auth/login', creds),
    me:     ()      => get('/auth/me'),
  },
  dashboard: {
    student:  () => get('/dashboard/student'),
    lecturer: () => get('/dashboard/lecturer'),
    admin:    () => get('/dashboard/admin'),
  },
  students: {
    list:        (params = {}) => get(`/students${qs(params)}`),
    get:         (id)          => get(`/students/${id}`),
    profile:     (id)          => get(`/students/${id}/profile`),
    me:          ()            => get('/students/me'),
    getTarget:   ()            => get('/students/me/target-cgpa'),
    setTarget:   (target_cgpa) => patch('/students/me/target-cgpa', { target_cgpa }),
  },
  courses: {
    list: (params = {}) => get(`/courses${qs(params)}`),
    my:   ()            => get('/courses/my'),
  },
  results: {
    list:        (params = {})            => get(`/results${qs(params)}`),
    my:          ()                       => get('/results/my'),
    enterScores: (assessmentId, scores)   => post(`/assessments/${assessmentId}/scores`, { scores }),
  },
  assessments: {
    list:   (params = {}) => get(`/assessments${qs(params)}`),
    create: (data)        => post('/assessments', data),
  },
  notifications: {
    list:     ()   => get('/notifications'),
    markRead: (id) => patch(`/notifications/${id}/read`),
  },
  users: {
    list:              (params = {}) => get(`/users${qs(params)}`),
    create:            (data)        => post('/users', data),
    addStudent:        (data)        => post('/users/students', data),
    disable:           (id)          => patch(`/users/${id}/disable`),
    me:                ()            => get('/users/me'),
    updateMe:          (data)        => patch('/users/me', data),
    getPreferences:    ()            => get('/users/me/preferences'),
    updatePreferences: (data)        => patch('/users/me/preferences', data),
  },
  departments: {
    list:   (params = {}) => get(`/departments${qs(params)}`),
    create: (data)        => post('/departments', data),
  },
  uploads: {
    history:    ()              => get('/uploads/history'),
    uploadFile: (type, fd)      => uploadFile(`/uploads/${type}`, fd),
  },
  predictions: {
    overview: () => get('/predictions/overview'),
    mine:     () => get('/predictions/mine'),
    analysis: () => get('/predictions/mine/analysis'),
    run:      () => post('/predictions/run'),
  },
  atRisk: {
    list: (params = {}) => get(`/at-risk${qs(params)}`),
  },
  audit: {
    list: () => get('/audit-log'),
  },
  adminDb: {
    clear:  () => post('/admin/db/clear'),
    reseed: () => post('/admin/db/reseed'),
  },
  sessions: {
    list:      () => get('/sessions'),
    semesters: () => get('/sessions/semesters'),
  },
};
