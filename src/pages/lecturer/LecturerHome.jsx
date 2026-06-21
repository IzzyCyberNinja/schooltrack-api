import { useAuth } from '../../context/AuthContext.jsx';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import { T } from '../../tokens.js';
import {
  PageHeader, StatGrid, StatCard, Grid2, Card, CardTitle,
  DataTable, TR, TD, Badge, Btn, BarChart, LoadingState, ErrorState,
} from '../../components/ui/index.jsx';
import { riskVariant } from '../../components/ui/index.jsx';

export default function LecturerHome() {
  const { user } = useAuth();
  const { data, loading, error, refetch } = useFetch(() => api.dashboard.lecturer());

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  const greeting = user?.name ? `Good morning, ${user.name} 👋` : 'Good morning 👋';
  const subtitle  = [user?.department, data?.courseCount ? `${data.courseCount} Courses This Semester` : null]
    .filter(Boolean).join(' · ');

  const atRisk   = data?.atRiskStudents ?? [];
  const distrib  = data?.scoreDistribution ?? {};

  return (
    <>
      <PageHeader title={greeting} subtitle={subtitle} />
      <StatGrid>
        <StatCard icon="👥"  label="Total Students"   value={data?.totalStudents}
          delta="Across your courses"   bg="rgba(19,70,163,0.08)"   />
        <StatCard icon="⚠️"  label="At-Risk Students"  value={data?.atRiskCount}
          delta="Need follow-up"        bg="rgba(220,38,38,0.08)"   />
        <StatCard icon="📝"  label="Pending Results"   value={data?.pendingResults}
          delta="Assessments"           bg="rgba(217,119,6,0.1)"    />
        <StatCard icon="📬"  label="Unread Alerts"     value={data?.unreadAlerts}
          delta="From AI system"        bg="rgba(124,58,237,0.08)"  />
      </StatGrid>
      <Grid2>
        <Card>
          <CardTitle>⚠️ At-Risk Students (Top 5)</CardTitle>
          {atRisk.length === 0 ? (
            <div style={{ textAlign:'center', padding:'32px 0', color:T.g400, fontSize:13 }}>
              No at-risk students at this time.
            </div>
          ) : (
            <DataTable columns={['Student','Course','Risk','Action']}>
              {atRisk.slice(0, 5).map((s, i) => (
                <TR key={i}>
                  <TD style={{ fontWeight:600 }}>{s.name}</TD>
                  <TD><code style={{ fontSize:12, fontFamily:'monospace' }}>{s.course}</code></TD>
                  <TD><Badge variant={riskVariant(s.risk?.toLowerCase())}>{s.risk}</Badge></TD>
                  <TD><Btn variant="secondary" size="sm">Follow up</Btn></TD>
                </TR>
              ))}
            </DataTable>
          )}
        </Card>
        <Card>
          <CardTitle>📊 Class Score Distribution</CardTitle>
          {distrib.values?.length > 0 ? (
            <BarChart values={distrib.values} labels={distrib.labels}
              colors={[T.redLt, T.orange, T.amber, T.blue, T.teal, T.green, T.purple]} />
          ) : (
            <div style={{ textAlign:'center', padding:'32px 0', color:T.g400, fontSize:13 }}>
              No score distribution data yet.
            </div>
          )}
        </Card>
      </Grid2>
    </>
  );
}
