import { useAuth } from '../../context/AuthContext.jsx';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import { T } from '../../tokens.js';
import {
  PageHeader, StatGrid, StatCard, Grid2, Card, CardTitle,
  BarChart, ProgressRow, AICard, RecommendationList, Btn, LoadingState, ErrorState,
} from '../../components/ui/index.jsx';

export default function StudentHome() {
  const { user } = useAuth();
  const { data, loading, error, refetch } = useFetch(() => api.dashboard.student());

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  const greeting = user?.name ? `Good morning, ${user.name.split(' ')[0]} 👋` : 'Good morning 👋';
  const subtitle  = [user?.level, user?.department, user?.session].filter(Boolean).join(' · ');

  const trend   = data?.trend ?? [];
  const risk    = data?.riskBreakdown ?? [];

  return (
    <>
      <PageHeader title={greeting} subtitle={subtitle} />
      <StatGrid>
        <StatCard icon="📈" label="Current CGPA"    value={data?.cgpa}
          delta={data?.cgpaDelta} deltaUp={(parseFloat(data?.cgpaDelta) ?? 0) > 0}
          bg="rgba(19,70,163,0.08)" />
        <StatCard icon="⚠️" label="Risk Level"      value={data?.riskLevel}
          delta="Based on AI analysis" bg="rgba(217,119,6,0.1)" />
        <StatCard icon="📚" label="Courses"          value={data?.courseCount}
          delta="This semester" bg="rgba(13,148,136,0.1)" />
        <StatCard icon="✅" label="Assessments Done" value={data?.assessments}
          delta={data?.assessmentsPending ? `${data.assessmentsPending} pending` : null}
          bg="rgba(5,150,105,0.1)" />
      </StatGrid>
      <Grid2>
        <Card>
          <CardTitle>📊 Performance Trend (Semester GPA)</CardTitle>
          {trend.length > 0
            ? <BarChart
                values={trend.map(t => parseFloat(t.gpa))}
                labels={trend.map(t => t.label)}
                colors={[T.blueLt, T.blueLt, T.teal, T.teal, T.green]} />
            : <div style={{ textAlign:'center', padding:'40px 0', color:T.g400 }}>No trend data yet.</div>}
        </Card>
        <Card>
          <CardTitle>🤖 AI Risk Assessment</CardTitle>
          {data?.riskLevel ? (
            <div style={{ textAlign:'center', paddingBottom:10 }}>
              <div style={{ fontSize:48, marginBottom:8 }}>
                {data.riskLevel === 'high' ? '🔴' : data.riskLevel === 'medium' ? '🟡' : '🟢'}
              </div>
              <div style={{ fontSize:22, fontWeight:800,
                color: data.riskLevel === 'high' ? T.red : data.riskLevel === 'medium' ? T.amber : T.green }}>
                {data.riskLevel.toUpperCase()} RISK
              </div>
              <div style={{ fontSize:13, color:T.g500, margin:'8px 0 16px' }}>
                Confidence: {data?.confidence ?? '—'}
              </div>
              <div style={{ textAlign:'left' }}>
                {risk.map((r, i) => (
                  <ProgressRow key={i} label={r.subject} pct={`${r.score}%`}
                    color={r.score < 60 ? T.redLt : r.score < 75 ? T.amber : T.green} />
                ))}
              </div>
            </div>
          ) : (
            <div style={{ textAlign:'center', padding:'40px 0', color:T.g400 }}>No risk data yet.</div>
          )}
        </Card>
      </Grid2>
      {data?.aiRecommendation && (
        <AICard actions={
          <><Btn size="sm">📖 View Study Plan</Btn><Btn variant="secondary" size="sm">💬 Ask AI Tutor</Btn></>
        }>
          <RecommendationList text={data.aiRecommendation} />
        </AICard>
      )}
    </>
  );
}
