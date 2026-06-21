import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import { useAuth } from '../../context/AuthContext.jsx';

export default function StudentCourses() {
  const { user } = useAuth();
  const { data: courses, loading, error, refetch } = useFetch(() => api.courses.my());

  const subtitle = [user?.level, user?.session].filter(Boolean).join(' — ');

  return (
    <>
      <PageHeader title="My Courses" subtitle={subtitle || 'Your registered courses'} />
      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!courses || courses.length === 0) && (
          <EmptyState message="No courses found."
            sub="Your course registrations will appear here once processed by the admin." />
        )}
        {!loading && !error && courses?.length > 0 && (
          <DataTable columns={['Code','Title','Lecturer','Units','Progress','Status']}>
            {courses.map((c, i) => (
              <TR key={i}>
                <TD><code style={{ fontSize:12, color:T.blue, fontFamily:'monospace' }}>{c.code}</code></TD>
                <TD style={{ fontWeight:500 }}>{c.title}</TD>
                <TD style={{ fontSize:12, color:T.g500 }}>{c.lecturer}</TD>
                <TD>{c.units}</TD>
                <TD style={{ minWidth:100 }}>
                  <div style={{ height:6, background:T.g100, borderRadius:3, overflow:'hidden' }}>
                    <div style={{ height:'100%', width:`${c.progress ?? 0}%`, borderRadius:3,
                      background: (c.progress ?? 0) >= 80 ? T.green : (c.progress ?? 0) >= 70 ? T.amber : T.red }} />
                  </div>
                  <div style={{ fontSize:10, color:T.g500, marginTop:2 }}>{c.progress ?? 0}%</div>
                </TD>
                <TD>
                  <Badge variant={c.status === 'active' ? 'green' : 'amber'}>
                    {c.status === 'at-risk' ? '⚠ At Risk' : 'Active'}
                  </Badge>
                </TD>
              </TR>
            ))}
          </DataTable>
        )}
      </Card>
    </>
  );
}
