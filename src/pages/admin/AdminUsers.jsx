import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge, Btn, Input, Select,
  FormField, Pagination, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import StudentDetailModal from '../../components/shared/StudentDetailModal.jsx';

const ROLE_VARIANT = {
  student: 'blue', lecturer: 'teal', admin: 'purple',
};

const LEVELS = [100, 200, 300, 400, 500];

export default function AdminUsers() {
  const [search,     setSearch]     = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [page,       setPage]       = useState(1);
  const [showModal,  setShowModal]  = useState(false);
  const [viewStudentId, setViewStudentId] = useState(null);
  const [saving,     setSaving]     = useState(false);
  const [saveMsg,    setSaveMsg]    = useState(null);

  // All filters are server-side
  const { data: resp, loading, error, refetch } = useFetch(
    () => api.users.list({
      q:         search     || undefined,
      role:      roleFilter || undefined,
      page,
      page_size: 20,
    }),
    [search, roleFilter, page]
  );

  const { data: deptsResp } = useFetch(() => api.departments.list({ page_size: 100 }));
  const depts = deptsResp?.items ?? [];
  const { data: sessions }  = useFetch(() => api.sessions.list());

  const users          = resp?.items ?? [];
  const defaultSession = sessions?.[0] ?? '';

  const [form, setForm] = useState({
    first_name: '', last_name: '', email: '',
    department_id: '', matric_number: '',
    level: 100, gender: '', session_admitted: '', password: '',
  });

  const resolvedForm = { ...form, session_admitted: form.session_admitted || defaultSession };
  const setField     = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const applyFilter = (setter, val) => { setter(val); setPage(1); };

  const handleAdd = async e => {
    e.preventDefault();
    if (!resolvedForm.first_name || !resolvedForm.email) {
      setSaveMsg({ type: 'error', text: 'First name and email are required.' });
      return;
    }
    setSaving(true); setSaveMsg(null);
    try {
      const res = await api.users.addStudent({
        ...resolvedForm,
        level:         parseInt(resolvedForm.level) || 100,
        department_id: resolvedForm.department_id || null,
        password:      resolvedForm.password || undefined,
      });
      setSaveMsg({
        type: 'success',
        text: `Student account created. Matric: ${res.matric_number}.`
            + (res.raw_password ? ` Temp password: ${res.raw_password}` : '')
            + ' A welcome email has been sent.',
      });
      setForm({ first_name:'', last_name:'', email:'', department_id:'',
                matric_number:'', level:100, gender:'', session_admitted:'', password:'' });
      refetch();
    } catch (err) {
      setSaveMsg({ type: 'error', text: err.message || 'Failed to create account.' });
    } finally {
      setSaving(false);
    }
  };

  const closeModal = () => { setShowModal(false); setSaveMsg(null);
    setForm({ first_name:'', last_name:'', email:'', department_id:'',
              matric_number:'', level:100, gender:'', session_admitted:'', password:'' }); };

  return (
    <>
      <PageHeader title="User Management"
        subtitle={resp ? `${resp.total} user${resp.total !== 1 ? 's' : ''} registered` : 'Manage all system users'} />

      <div style={{ display:'flex', gap:12, justifyContent:'space-between',
        marginBottom:16, flexWrap:'wrap', alignItems:'center' }}>
        <div style={{ display:'flex', gap:10 }}>
          <Input value={search}
            onChange={e => applyFilter(setSearch, e.target.value)}
            placeholder="🔍  Search name or email…" style={{ width:240 }} />
          <Select value={roleFilter} onChange={e => applyFilter(setRoleFilter, e.target.value)}>
            <option value="">All Roles</option>
            <option value="student">Student</option>
            <option value="lecturer">Lecturer</option>
            <option value="admin">Admin</option>
          </Select>
        </div>
        <Btn onClick={() => setShowModal(true)}>+ Add Student</Btn>
      </div>

      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && users.length === 0 && (
          <EmptyState
            message={!resp?.total ? 'No users found.' : 'No users match your filters.'}
            sub={!resp?.total ? 'Add a student using the button above.' : undefined} />
        )}
        {!loading && !error && users.length > 0 && (
          <>
            <DataTable columns={['Name','Matric / Staff ID','Role','Department','Status','Actions']}>
              {users.map((u, i) => (
                <TR key={i}>
                  <TD style={{ fontWeight:600 }}>{u.name}</TD>
                  <TD style={{ fontFamily:'monospace', fontSize:12, color:T.g500 }}>
                    {u.matric_number || u.staff_id || '—'}
                  </TD>
                  <TD><Badge variant={ROLE_VARIANT[u.role] || 'gray'}>{u.role}</Badge></TD>
                  <TD>{u.department || '—'}</TD>
                  <TD><Badge variant={u.status === 'active' ? 'green' : 'gray'}>{u.status}</Badge></TD>
                  <TD>
                    <div style={{ display:'flex', gap:6 }}>
                      {u.role === 'student' && u.student_id && (
                        <Btn variant="secondary" size="sm"
                          onClick={() => setViewStudentId(u.student_id)}>
                          👤 View Profile
                        </Btn>
                      )}
                      <Btn variant="danger" size="sm"
                        onClick={() => api.users.disable(u.user_id || u.id).then(refetch)}>
                        {u.is_active ? 'Disable' : 'Enable'}
                      </Btn>
                    </div>
                  </TD>
                </TR>
              ))}
            </DataTable>
            <Pagination
              page={resp.page} pages={resp.pages}
              total={resp.total} pageSize={resp.page_size}
              onChange={setPage} />
          </>
        )}
      </Card>

      {/* ── Add Student Modal ──────────────────────────────────────── */}
      {showModal && (
        <div style={{ position:'fixed', inset:0, background:'rgba(10,22,40,0.55)',
          display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000 }}
          onClick={e => { if (e.target === e.currentTarget) closeModal(); }}>

          <div style={{ background:'white', borderRadius:20, padding:36, width:'100%',
            maxWidth:560, maxHeight:'90vh', overflowY:'auto',
            boxShadow:'0 24px 80px rgba(0,0,0,0.3)' }}>

            <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:24 }}>
              <h3 style={{ margin:0, fontSize:18, fontWeight:800, color:'#0F172A' }}>Add New Student</h3>
              <button onClick={closeModal}
                style={{ background:'none', border:'none', fontSize:20,
                  cursor:'pointer', color:'#94A3B8', lineHeight:1 }}>✕</button>
            </div>

            <form onSubmit={handleAdd}>
              <div style={{ display:'flex', gap:14, marginBottom:14 }}>
                <FormField label="First Name *">
                  <Input value={form.first_name} onChange={e => setField('first_name', e.target.value)}
                    placeholder="e.g. Chisom" />
                </FormField>
                <FormField label="Last Name">
                  <Input value={form.last_name} onChange={e => setField('last_name', e.target.value)}
                    placeholder="e.g. Adaeze" />
                </FormField>
              </div>

              <div style={{ marginBottom:14 }}>
                <FormField label="Email Address *">
                  <Input type="email" value={form.email}
                    onChange={e => setField('email', e.target.value)}
                    placeholder="student@bowen.edu.ng" />
                </FormField>
              </div>

              <div style={{ display:'flex', gap:14, marginBottom:14 }}>
                <FormField label="Matric Number">
                  <Input value={form.matric_number}
                    onChange={e => setField('matric_number', e.target.value)}
                    placeholder="e.g. CSC/22/0050" />
                </FormField>
                <FormField label="Level">
                  <Select value={form.level} onChange={e => setField('level', parseInt(e.target.value))}>
                    {LEVELS.map(l => <option key={l} value={l}>{l} Level</option>)}
                  </Select>
                </FormField>
              </div>

              <div style={{ display:'flex', gap:14, marginBottom:14 }}>
                <FormField label="Department">
                  <Select value={form.department_id} onChange={e => setField('department_id', e.target.value)}>
                    <option value="">— Select —</option>
                    {depts.map(d => (
                      <option key={d.department_id} value={d.department_id}>{d.name}</option>
                    ))}
                  </Select>
                </FormField>
                <FormField label="Gender">
                  <Select value={form.gender} onChange={e => setField('gender', e.target.value)}>
                    <option value="">— Select —</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                  </Select>
                </FormField>
              </div>

              <div style={{ marginBottom:14 }}>
                <FormField label="Session Admitted">
                  <Select value={resolvedForm.session_admitted}
                    onChange={e => setField('session_admitted', e.target.value)}>
                    {(sessions ?? []).map(s => <option key={s} value={s}>{s}</option>)}
                    {!sessions?.length && <option value="">Loading…</option>}
                  </Select>
                </FormField>
              </div>

              <div style={{ marginBottom:20 }}>
                <FormField label="Password (leave blank to auto-generate)">
                  <Input type="password" value={form.password}
                    onChange={e => setField('password', e.target.value)}
                    placeholder="Auto-generated if left blank" />
                </FormField>
              </div>

              <div style={{ background:'rgba(19,70,163,0.05)', borderRadius:8, padding:12,
                fontSize:12, color:'#475569', marginBottom:20, lineHeight:1.6 }}>
                📧 A welcome email containing the login credentials will be sent to{' '}
                <strong>{resolvedForm.email || 'the provided email address'}</strong> immediately.
              </div>

              {saveMsg && (
                <div style={{ padding:'10px 14px', borderRadius:8, marginBottom:14, fontSize:13,
                  background: saveMsg.type === 'success' ? 'rgba(5,150,105,0.08)' : 'rgba(220,38,38,0.08)',
                  color: saveMsg.type === 'success' ? '#059669' : '#DC2626',
                  border: `1px solid ${saveMsg.type === 'success' ? 'rgba(5,150,105,0.2)' : 'rgba(220,38,38,0.2)'}` }}>
                  {saveMsg.text}
                </div>
              )}

              <div style={{ display:'flex', gap:10, justifyContent:'flex-end' }}>
                <Btn variant="secondary" type="button" onClick={closeModal}>Cancel</Btn>
                <Btn type="submit" disabled={saving}>
                  {saving ? '⏳ Creating…' : '✓ Create Student Account'}
                </Btn>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Student profile modal */}
      {viewStudentId && (
        <StudentDetailModal studentId={viewStudentId} onClose={() => setViewStudentId(null)} />
      )}
    </>
  );
}
