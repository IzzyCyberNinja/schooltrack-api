import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, DataTable, TR, TD, Badge, Btn,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

const TYPE_VARIANT   = { CA:'blue', Quiz:'teal', Assignment:'purple', Exam:'red' };
const STATUS_VARIANT = { entered:'green', pending:'amber', upcoming:'gray' };
const STATUS_LABEL   = { entered:'Results Entered', pending:'Pending Entry', upcoming:'Upcoming' };

export default function LecturerAssessments() {
  const { data: assessments, loading, error, refetch } = useFetch(() => api.assessments.list());

  return (
    <>
      <PageHeader title="Assessments" subtitle="Manage tests, CAs, exams and quizzes" />
      <div style={{ display:'flex', justifyContent:'flex-end', marginBottom:16 }}>
        <Btn>+ New Assessment</Btn>
      </div>
      <Card>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!assessments || assessments.length === 0) && (
          <EmptyState message="No assessments yet."
            sub="Create your first assessment using the button above." />
        )}
        {!loading && !error && assessments?.length > 0 && (
          <DataTable columns={['Title','Course','Type','Max Score','Weight','Date','Status','Actions']}>
            {assessments.map((a, i) => (
              <TR key={i}>
                <TD style={{ fontWeight:500 }}>{a.title}</TD>
                <TD><code style={{ fontSize:12, fontFamily:'monospace' }}>{a.courseCode}</code></TD>
                <TD><Badge variant={TYPE_VARIANT[a.type] || 'gray'}>{a.type}</Badge></TD>
                <TD>{a.maxScore}</TD>
                <TD>{a.weight}</TD>
                <TD style={{ fontSize:12 }}>{a.date}</TD>
                <TD><Badge variant={STATUS_VARIANT[a.status] || 'gray'}>{STATUS_LABEL[a.status] || a.status}</Badge></TD>
                <TD>
                  {a.status === 'pending'
                    ? <Btn size="sm">Enter Scores</Btn>
                    : <Btn variant="secondary" size="sm">{a.status === 'entered' ? 'View' : 'Edit'}</Btn>}
                </TD>
              </TR>
            ))}
          </DataTable>
        )}
      </Card>
    </>
  );
}
