import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  Card, PageHeader, DataTable, TR, TD, Badge, Input, Select,
  Pagination, LoadingState, ErrorState, EmptyState,
} from '../ui/index.jsx';

export default function CoursesPage() {
  const [search, setSearch] = useState('');
  const [level,  setLevel]  = useState('');
  const [page,   setPage]   = useState(1);

  const { data: resp, loading, error, refetch } = useFetch(
    () => api.courses.list({
      q:         search || undefined,
      level:     level  || undefined,
      page,
      page_size: 20,
    }),
    [search, level, page]
  );

  const courses = resp?.items ?? [];
  const applyFilter = (setter, val) => { setter(val); setPage(1); };

  return (
    <>
      <PageHeader title="Courses"
        subtitle={resp ? `${resp.total} course${resp.total !== 1 ? 's' : ''} in the registry` : 'Course registry — current session'} />

      <div style={{ display:'flex', gap:12, marginBottom:16, flexWrap:'wrap' }}>
        <Input value={search} onChange={e => applyFilter(setSearch, e.target.value)}
          placeholder="🔍  Search code or title…" style={{ width:220 }} />
        <Select value={level} onChange={e => applyFilter(setLevel, e.target.value)}>
          <option value="">All Levels</option>
          {[100,200,300,400,500].map(l => <option key={l} value={l}>{l} Level</option>)}
        </Select>
      </div>

      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && courses.length === 0 && (
          <EmptyState message="No courses available." sub="The admin has not uploaded course data yet." />
        )}
        {!loading && !error && courses.length > 0 && (
          <>
            <DataTable columns={['Code','Title','Department','Level','Units','Semester','Elective']}>
              {courses.map((c, i) => (
                <TR key={i}>
                  <TD><code style={{ fontSize:12, color:T.blue, fontFamily:'monospace' }}>{c.code}</code></TD>
                  <TD style={{ fontWeight:500 }}>{c.title}</TD>
                  <TD>{c.department}</TD>
                  <TD>{c.level}</TD>
                  <TD>{c.units}</TD>
                  <TD>{c.semester}</TD>
                  <TD><Badge variant={c.elective ? 'teal' : 'gray'}>{c.elective ? 'Yes' : 'No'}</Badge></TD>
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
    </>
  );
}
