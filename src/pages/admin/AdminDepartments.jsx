import { useState } from 'react';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge, Btn, Input,
  Pagination, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

export default function AdminDepartments() {
  const [search, setSearch] = useState('');
  const [page,   setPage]   = useState(1);

  const { data: resp, loading, error, refetch } = useFetch(
    () => api.departments.list({ q: search || undefined, page, page_size: 10 }),
    [search, page]
  );

  const departments = resp?.items ?? [];

  return (
    <>
      <PageHeader title="Departments & Faculties" subtitle="University structure management" />
      <div style={{ display:'flex', gap:12, justifyContent:'space-between', marginBottom:16, flexWrap:'wrap', alignItems:'center' }}>
        <Input value={search} onChange={e => { setSearch(e.target.value); setPage(1); }}
          placeholder="🔍  Search department…" style={{ width:240 }} />
        <div style={{ display:'flex', gap:10 }}>
          <Btn variant="secondary">+ Add Faculty</Btn>
          <Btn>+ Add Department</Btn>
        </div>
      </div>

      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && departments.length === 0 && (
          <EmptyState message="No departments configured."
            sub="Add departments using the button above." />
        )}
        {!loading && !error && departments.length > 0 && (
          <>
            <DataTable columns={['Faculty','Department','Code','HOD','Students','Lecturers','Actions']}>
              {departments.map((d, i) => (
                <TR key={i}>
                  <TD style={{ fontSize:12, color:'#64748B' }}>{d.faculty}</TD>
                  <TD style={{ fontWeight:600 }}>{d.name}</TD>
                  <TD><Badge variant="blue">{d.code}</Badge></TD>
                  <TD>{d.hod ?? '—'}</TD>
                  <TD style={{ fontWeight:700 }}>{d.studentCount ?? 0}</TD>
                  <TD>{d.lecturerCount ?? 0}</TD>
                  <TD><Btn variant="secondary" size="sm">Edit</Btn></TD>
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
