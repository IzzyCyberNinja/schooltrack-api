import { useState } from 'react';
import { api } from '../../services/api.js';
import { useFetch } from '../../hooks/useFetch.js';
import {
  PageHeader, Card, AlertCard, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import StudentDetailModal from '../../components/shared/StudentDetailModal.jsx';

export default function LecturerAlerts() {
  const [viewId, setViewId] = useState(null);
  const { data: alerts, loading, error, refetch } = useFetch(() => api.atRisk.list());

  const handleNotify = async id => {
    try { await api.atRisk.notify?.(id); } catch { /* best-effort */ }
  };

  return (
    <>
      <PageHeader title="⚠️ At-Risk Alerts" subtitle="AI-flagged students requiring follow-up" />
      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!alerts || alerts.length === 0) && (
          <EmptyState message="No at-risk students at this time."
            sub="Alerts will appear when the AI model flags students based on uploaded results." />
        )}
        {!loading && !error && alerts?.map((a, i) => (
          <AlertCard key={a.id ?? i}
            name={a.name}
            matric={a.matric}
            weaknesses={a.weaknesses}
            risk={a.risk}
            action={a.recommendedAction}
            onNotify={() => handleNotify(a.id)}
            onViewProfile={() => setViewId(a.id)} />
        ))}
      </Card>

      {viewId && (
        <StudentDetailModal studentId={viewId} onClose={() => setViewId(null)} />
      )}
    </>
  );
}
