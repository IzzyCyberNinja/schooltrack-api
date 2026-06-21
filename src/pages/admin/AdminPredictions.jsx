import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, StatGrid, StatCard, Card, CardTitle, DataTable, TR, TD, Badge, Btn,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

export default function AdminPredictions() {
  const [running, setRunning] = useState(false);
  const [runMsg,  setRunMsg]  = useState(null);

  const { data, loading, error, refetch } = useFetch(() => api.predictions.overview());

  const handleReRun = async () => {
    setRunning(true); setRunMsg(null);
    try {
      await api.predictions.run();
      setRunMsg({ type:'success', text:'Prediction job started. Results will update shortly.' });
      setTimeout(refetch, 5000);
    } catch (err) {
      setRunMsg({ type:'error', text: err.message });
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  const deptData = data?.byDepartment ?? [];

  return (
    <>
      <PageHeader title="🤖 AI Predictions" subtitle="System-wide overview — Random Forest + Claude AI" />
      <StatGrid>
        <StatCard icon="🎯" label="Model Accuracy"  value={data?.accuracy}
          delta={`F1 Score: ${data?.f1Score ?? '—'}`}   bg="rgba(5,150,105,0.1)"   />
        <StatCard icon="📊" label="Predictions Run" value={data?.totalPredictions}
          delta="This session"                           bg="rgba(19,70,163,0.08)"  />
        <StatCard icon="✉️" label="Recommendations" value={data?.recommendations}
          delta="Via Claude AI"                          bg="rgba(124,58,237,0.08)" />
        <StatCard icon="🔄" label="Last Retrain"    value={data?.lastRetrain}
          delta={data?.retrainTrigger ?? ''}             bg="rgba(13,148,136,0.1)"  />
      </StatGrid>

      {runMsg && (
        <div style={{ padding:'10px 16px', borderRadius:8, marginBottom:16, fontSize:13,
          background: runMsg.type==='success' ? 'rgba(5,150,105,0.08)' : 'rgba(220,38,38,0.08)',
          color: runMsg.type==='success' ? '#059669' : '#DC2626',
          border: `1px solid ${runMsg.type==='success' ? 'rgba(5,150,105,0.2)' : 'rgba(220,38,38,0.2)'}` }}>
          {runMsg.text}
        </div>
      )}

      <Card>
        <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:16 }}>
          <CardTitle>Prediction Results by Department</CardTitle>
          <Btn size="sm" onClick={handleReRun} disabled={running}>
            {running ? '⏳ Running…' : '🔄 Re-run Predictions'}
          </Btn>
        </div>
        {deptData.length === 0 ? (
          <EmptyState message="No prediction data available."
            sub="Run predictions after uploading student and results data." />
        ) : (
          <DataTable columns={['Department','Students','High Risk','Medium Risk','Low Risk','Avg CGPA','Actions']}>
            {deptData.map((d, i) => (
              <TR key={i}>
                <TD style={{ fontWeight:600 }}>{d.department}</TD>
                <TD>{d.students}</TD>
                <TD><Badge variant="red">{d.highRisk}</Badge></TD>
                <TD><Badge variant="amber">{d.mediumRisk}</Badge></TD>
                <TD><Badge variant="green">{d.lowRisk}</Badge></TD>
                <TD style={{ fontWeight:700 }}>{d.avgCgpa}</TD>
                <TD><Btn variant="secondary" size="sm">Details</Btn></TD>
              </TR>
            ))}
          </DataTable>
        )}
      </Card>
    </>
  );
}
