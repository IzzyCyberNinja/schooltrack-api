import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge, Btn, Select,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import { gradeVariant } from '../../components/ui/index.jsx';

export default function AdminResults() {
  const [session, setSession] = useState('');
  const [sem,     setSem]     = useState('');
  const [dept,    setDept]    = useState('');

  const { data: results, loading, error, refetch } = useFetch(
    () => api.results.list({ session, semester: sem, department: dept }),
    [session, sem, dept]
  );
  const { data: deptsResp } = useFetch(() => api.departments.list({ page_size: 100 }));
  const depts = deptsResp?.items ?? [];
  const { data: sessions } = useFetch(() => api.sessions.list());
  const { data: semesters} = useFetch(() => api.sessions.semesters());

  return (
    <>
      <PageHeader title="Results Management" subtitle="View and manage all academic results" />
      <div style={{ display:'flex', gap:12, marginBottom:16, flexWrap:'wrap', alignItems:'center' }}>

        <Select value={session} onChange={e => setSession(e.target.value)}>
          <option value="">All Sessions</option>
          {(sessions ?? []).map(s => (
            <option key={s} value={s}>{s} Session</option>
          ))}
        </Select>

        <Select value={sem} onChange={e => setSem(e.target.value)}>
          <option value="">All Semesters</option>
          {(semesters ?? []).map(s => (
            <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)} Semester</option>
          ))}
        </Select>

        <Select value={dept} onChange={e => setDept(e.target.value)}>
          <option value="">All Departments</option>
          {(depts ?? []).map(d => (
            <option key={d.code} value={d.code}>{d.name}</option>
          ))}
        </Select>

        <Btn variant="secondary" size="sm">⬇ Export All</Btn>
      </div>

      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!results || results.length === 0) && (
          <EmptyState message="No results found."
            sub="Results appear after lecturers enter scores or results are uploaded by the admin." />
        )}
        {!loading && !error && results?.length > 0 && (
          <DataTable columns={['Student','Course','CA','Exam','Total','Grade','Lecturer','Status']}>
            {results.map((r, i) => (
              <TR key={i}>
                <TD style={{ fontWeight:600 }}>{r.studentName}</TD>
                <TD><code style={{ fontSize:12, fontFamily:'monospace', color:T.blue }}>{r.courseCode}</code></TD>
                <TD>{r.ca ?? '—'}</TD>
                <TD>{r.exam ?? '—'}</TD>
                <TD style={{ fontWeight:700 }}>{r.total ?? '—'}</TD>
                <TD><Badge variant={gradeVariant(r.grade)}>{r.grade}</Badge></TD>
                <TD style={{ fontSize:12, color:T.g500 }}>{r.lecturerName}</TD>
                <TD><Badge variant={r.flagged ? 'amber' : 'green'}>{r.flagged ? 'Flagged' : 'Published'}</Badge></TD>
              </TR>
            ))}
          </DataTable>
        )}
      </Card>
    </>
  );
}
