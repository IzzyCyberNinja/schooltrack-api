import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import { actionVariant } from '../../components/ui/index.jsx';

const ROLE_VARIANT = { Lecturer:'teal', Admin:'purple', System:'blue', Student:'green' };

export default function AdminAudit() {
  const { data: entries, loading, error, refetch } = useFetch(() => api.audit.list());

  return (
    <>
      <PageHeader title="Audit Log" subtitle="System-wide activity trail" />
      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!entries || entries.length === 0) && (
          <EmptyState message="No audit entries yet."
            sub="System actions will be logged here automatically." />
        )}
        {!loading && !error && entries?.length > 0 && (
          <DataTable columns={['Timestamp','User','Role','Action','Entity','IP Address']}>
            {entries.map((a, i) => (
              <TR key={i}>
                <TD style={{ fontFamily:'monospace', fontSize:11 }}>{a.timestamp}</TD>
                <TD style={{ fontSize:12 }}>{a.user}</TD>
                <TD><Badge variant={ROLE_VARIANT[a.role] || 'gray'}>{a.role}</Badge></TD>
                <TD><Badge variant={actionVariant(a.action)}>{a.action}</Badge></TD>
                <TD>{a.entity}</TD>
                <TD style={{ fontFamily:'monospace', fontSize:11, color:T.g400 }}>{a.ip}</TD>
              </TR>
            ))}
          </DataTable>
        )}
      </Card>
    </>
  );
}
