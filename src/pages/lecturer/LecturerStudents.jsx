import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge, Btn, Input, Select,
  Pagination, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import { riskVariant } from '../../components/ui/index.jsx';
import StudentDetailModal from '../../components/shared/StudentDetailModal.jsx';

export default function LecturerStudents() {
  const [search,       setSearch]       = useState('');
  const [filterCourse, setFilterCourse] = useState('');
  const [filterRisk,   setFilterRisk]   = useState('');
  const [page,         setPage]         = useState(1);
  const [viewId,       setViewId]       = useState(null);

  // Pass filters to the API — all server-side
  const { data: resp, loading, error, refetch } = useFetch(
    () => api.students.list({
      q:           search      || undefined,
      course_code: filterCourse || undefined,
      risk:        filterRisk   || undefined,
      page,
      page_size:   20,
    }),
    [search, filterCourse, filterRisk, page]
  );

  const { data: courses } = useFetch(() => api.courses.list({ page_size: 100 }));

  const students   = resp?.items ?? [];
  const courseList = courses?.items ?? [];

  // Reset to page 1 when any filter changes
  const applyFilter = (setter, val) => { setter(val); setPage(1); };

  return (
    <>
      <PageHeader title="My Students"
        subtitle={resp ? `${resp.total} student${resp.total !== 1 ? 's' : ''} across your courses` : ''} />

      <div style={{ display:'flex', gap:12, marginBottom:18, flexWrap:'wrap' }}>
        <Input value={search} onChange={e => applyFilter(setSearch, e.target.value)}
          placeholder="🔍  Search name or matric…" style={{ width:240 }} />

        <Select value={filterCourse} onChange={e => applyFilter(setFilterCourse, e.target.value)}>
          <option value="">All Courses</option>
          {courseList.map(c => (
            <option key={c.course_id} value={c.code}>{c.code} — {c.title}</option>
          ))}
        </Select>

        <Select value={filterRisk} onChange={e => applyFilter(setFilterRisk, e.target.value)}>
          <option value="">All Risk Levels</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </Select>
      </div>

      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && students.length === 0 && (
          <EmptyState
            message={!resp?.total ? 'No students found.' : 'No students match your filters.'}
            sub={!resp?.total ? 'Student data will appear after the admin uploads records.' : undefined} />
        )}
        {!loading && !error && students.length > 0 && (
          <>
            <DataTable columns={['Matric No.','Name','Course','CGPA','Risk Level','Actions']}>
              {students.map((s, i) => (
                <TR key={i}>
                  <TD><code style={{ fontSize:12, color:T.blue, fontFamily:'monospace' }}>{s.matric}</code></TD>
                  <TD style={{ fontWeight:600 }}>{s.name}</TD>
                  <TD>{s.course ?? '—'}</TD>
                  <TD style={{ fontWeight:700 }}>{s.cgpa}</TD>
                  <TD>
                    {s.risk
                      ? <Badge variant={riskVariant(s.risk)}>{s.risk.toUpperCase()}</Badge>
                      : <span style={{ color:T.g400, fontSize:12 }}>—</span>}
                  </TD>
                  <TD>
                    <Btn variant="secondary" size="sm"
                      onClick={() => setViewId(s.student_id || s.id)}>
                      View Profile
                    </Btn>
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

      {viewId && (
        <StudentDetailModal studentId={viewId} onClose={() => setViewId(null)} />
      )}
    </>
  );
}
