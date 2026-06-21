import { useState, useEffect } from 'react';
import { api } from '../../services/api.js';
import { Card, PageHeader, NotifItem, LoadingState, ErrorState, EmptyState } from '../ui/index.jsx';

export default function NotifPage() {
  const [notifs, setNotifs]   = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  const load = async () => {
    setLoading(true); setError(null);
    try {
      const data = await api.notifications.list();
      setNotifs(data ?? []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const dismiss = async id => {
    try {
      await api.notifications.markRead(id);
      setNotifs(prev => prev.filter(n => n.id !== id));
    } catch {
      // silent — remove locally anyway
      setNotifs(prev => prev.filter(n => n.id !== id));
    }
  };

  const unread = notifs.filter(n => n.level === 'high' || n.level === 'medium').length;

  return (
    <>
      <PageHeader title="Notifications" subtitle={loading ? '' : `${unread} unread message${unread !== 1 ? 's' : ''}`} />
      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={load} />}
        {!loading && !error && notifs.length === 0 && (
          <EmptyState message="You're all caught up!" sub="No new notifications." />
        )}
        {!loading && !error && notifs.map(n => (
          <NotifItem key={n.id} level={n.level} msg={n.message} time={n.time}
            onDismiss={() => dismiss(n.id)} />
        ))}
      </Card>
    </>
  );
}
