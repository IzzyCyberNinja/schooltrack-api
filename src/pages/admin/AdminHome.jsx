import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, StatGrid, StatCard, Grid2, Card, CardTitle,
  BarChart, Badge, ActivityRow, LoadingState, ErrorState,
} from '../../components/ui/index.jsx';

export default function AdminHome() {
  const { data, loading, error, refetch } = useFetch(() => api.dashboard.admin());

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  const risk     = data?.riskDistribution ?? { high:0, medium:0, low:0 };
  const activity = data?.recentActivity ?? [];

  return (
    <>
      <PageHeader title="Admin Console 🛡️" subtitle={data?.institutionName ?? 'System Overview'} />
      <StatGrid>
        <StatCard icon="👥"  label="Total Students"    value={data?.totalStudents}
          delta="All departments" bg="rgba(19,70,163,0.08)"  />
        <StatCard icon="👨‍🏫" label="Lecturers"          value={data?.totalLecturers}
          delta="Active staff"    bg="rgba(13,148,136,0.1)"  />
        <StatCard icon="📚"  label="Courses"            value={data?.totalCourses}
          delta="Current session" bg="rgba(124,58,237,0.08)" />
        <StatCard icon="⚠️"  label="At-Risk Students"   value={data?.atRiskCount}
          delta="Flagged by AI"   bg="rgba(220,38,38,0.08)"  />
        <StatCard icon="🤖"  label="Predictions Run"    value={data?.predictionsRun}
          delta="This session"    bg="rgba(5,150,105,0.1)"   />
        <StatCard icon="📬"  label="Notifications Sent" value={data?.notificationsSent}
          delta="This month"      bg="rgba(217,119,6,0.1)"   />
      </StatGrid>
      <Grid2>
        <Card>
          <CardTitle>Risk Distribution</CardTitle>
          <div style={{ display:'flex', gap:16, alignItems:'center', padding:'8px 0' }}>
            <div style={{ flex:1 }}>
              <BarChart
                values={[risk.high, risk.medium, risk.low]}
                labels={['High','Medium','Low']}
                colors={[T.redLt, T.amber, T.green]} />
            </div>
            <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
              {[['red','High Risk',risk.high],['amber','Medium Risk',risk.medium],['green','Low Risk',risk.low]].map(([v,l,n]) => (
                <div key={l} style={{ display:'flex', alignItems:'center', gap:8 }}>
                  <Badge variant={v}>{l}</Badge>
                  <span style={{ fontWeight:700, color:T.navy }}>{n}</span>
                </div>
              ))}
            </div>
          </div>
        </Card>
        <Card>
          <CardTitle>Recent System Activity</CardTitle>
          {activity.length === 0 ? (
            <div style={{ textAlign:'center', padding:'32px 0', color:T.g400, fontSize:13 }}>
              No recent activity.
            </div>
          ) : activity.map((a, i) => (
            <ActivityRow key={i} icon={a.icon ?? '📌'} text={a.text} time={a.time} />
          ))}
        </Card>
      </Grid2>
    </>
  );
}
