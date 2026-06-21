import { useState, useMemo } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Tabs, Card, CardTitle, DataTable, TR, TD, Badge, Btn,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';
import { gradeVariant } from '../../components/ui/index.jsx';

export default function StudentResults() {
  const { data, loading, error, refetch } = useFetch(() => api.results.my());

  // Derive available levels from actual results — no hardcoding
  const levelTabs = useMemo(() => {
    if (!data?.length) return [];
    const levels = [...new Set(data.map(r => r.level).filter(Boolean))].sort((a, b) => b - a);
    return levels.map(l => `${l} Level`);
  }, [data]);

  const [tab, setTab] = useState(null);

  // Auto-select the highest level once data loads
  const activeTab   = tab ?? levelTabs[0] ?? null;
  const activeLevel = activeTab ? parseInt(activeTab) : null;

  const levelResults  = data?.filter(r => r.level === activeLevel) ?? [];
  const semesterGpa   = levelResults[0]?.semesterGpa   ?? null;
  const cumulativeGpa = levelResults[0]?.cumulativeGpa ?? null;
  const totalUnits    = levelResults.reduce((s, r) => s + (r.units ?? 0), 0);

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  return (
    <>
      <PageHeader title="My Results" subtitle="Academic performance records across all sessions" />

      {levelTabs.length > 0 && (
        <Tabs tabs={levelTabs} active={activeTab} onChange={setTab} />
      )}

      <Card>
        {!data?.length ? (
          <EmptyState message="No results available yet."
            sub="Results will appear once your lecturer enters and publishes them." />
        ) : levelResults.length === 0 ? (
          <EmptyState message={`No results for ${activeTab}.`}
            sub="Results will appear once your lecturer enters scores for this level." />
        ) : (
          <>
            <CardTitle>Results — {activeTab}</CardTitle>
            <DataTable columns={['Course Code','Course Title','Units','CA','Exam','Total','Grade','Remarks']}>
              {levelResults.map((r, i) => (
                <TR key={i}>
                  <TD><code style={{ fontSize:12, fontFamily:'monospace', color:T.blue }}>{r.courseCode}</code></TD>
                  <TD style={{ fontWeight:500 }}>{r.courseTitle}</TD>
                  <TD>{r.units}</TD>
                  <TD>{r.ca}</TD>
                  <TD>{r.exam}</TD>
                  <TD style={{ fontWeight:700 }}>{r.total}</TD>
                  <TD><Badge variant={gradeVariant(r.grade)}>{r.grade}</Badge></TD>
                  <TD style={{ fontSize:12, color:T.red }}>{r.remark}</TD>
                </TR>
              ))}
            </DataTable>
            <div style={{ marginTop:16, display:'flex', alignItems:'center', gap:24,
              paddingTop:14, borderTop:`1px solid ${T.g100}` }}>
              {[
                ['Semester GPA',   semesterGpa  ?? '—', T.navy],
                ['Cumulative GPA', cumulativeGpa ?? '—', T.blue],
                ['Total Units',    totalUnits,            T.teal],
              ].map(([l, v, c]) => (
                <div key={l}>
                  <div style={{ fontSize:12, color:T.g500 }}>{l}</div>
                  <div style={{ fontSize:22, fontWeight:800, color:c }}>{v}</div>
                </div>
              ))}
              <div style={{ marginLeft:'auto' }}>
                <Btn variant="secondary" size="sm">⬇ Download Transcript</Btn>
              </div>
            </div>
          </>
        )}
      </Card>
    </>
  );
}
