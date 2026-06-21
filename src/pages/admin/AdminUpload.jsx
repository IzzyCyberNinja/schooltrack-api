import { useState } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Grid3, Card, CardTitle, DataTable, TR, TD, Badge, UploadCard,
  Btn, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

export default function AdminUpload() {
  const { data: history, loading, error, refetch } = useFetch(() => api.uploads.history());

  const [dbMsg,      setDbMsg]      = useState(null);
  const [dbWorking,  setDbWorking]  = useState(false);
  const [confirmOp,  setConfirmOp]  = useState(null); // 'clear' | 'reseed' | null

  const handleDbOp = async (op) => {
    setDbWorking(true); setDbMsg(null); setConfirmOp(null);
    try {
      const res = op === 'clear'
        ? await api.adminDb.clear()
        : await api.adminDb.reseed();
      setDbMsg({ type: 'success', text: res.message });
      refetch();
    } catch (err) {
      setDbMsg({ type: 'error', text: err.message || `${op} failed.` });
    } finally {
      setDbWorking(false);
    }
  };

  return (
    <>
      <PageHeader title="📤 Data Upload" subtitle="Upload CSV files to populate the platform with real data" />

      {/* Upload cards */}
      <Grid3>
        <UploadCard
          icon="👥" title="Student Records"
          desc="Upload student biodata, matric numbers and department assignments"
          type="students" template="students_template.csv"
          onUploadSuccess={refetch} />
        <UploadCard
          icon="📊" title="Assessment Results"
          desc="Upload scores for CAs, exams, quizzes and assignments"
          type="results" template="results_template.csv"
          onUploadSuccess={refetch} />
        <UploadCard
          icon="📚" title="Course Registrations"
          desc="Upload student course registration data for the session"
          type="registrations" template="registrations_template.csv"
          onUploadSuccess={refetch} />
      </Grid3>

      {/* Database management */}
      <Card style={{ marginBottom: 20, borderColor: 'rgba(220,38,38,0.2)', background: 'rgba(220,38,38,0.02)' }}>
        <CardTitle>🗄 Database Management</CardTitle>
        <p style={{ fontSize:13, color:T.g600, marginBottom:16, lineHeight:1.6 }}>
          Use these tools to reset the database during development or to reload fresh sample data.
          <strong style={{ color:T.red }}> These actions are irreversible.</strong>
        </p>

        <div style={{ display:'flex', gap:12, flexWrap:'wrap' }}>
          <Btn variant="danger" onClick={() => setConfirmOp('clear')} disabled={dbWorking}>
            🗑 Clear All Academic Records
          </Btn>
          <Btn variant="secondary" onClick={() => setConfirmOp('reseed')} disabled={dbWorking}>
            🔄 Regenerate Sample Records
          </Btn>
        </div>

        {dbMsg && (
          <div style={{ marginTop:14, padding:'10px 14px', borderRadius:8, fontSize:13,
            background: dbMsg.type === 'success' ? 'rgba(5,150,105,0.08)' : 'rgba(220,38,38,0.08)',
            color: dbMsg.type === 'success' ? T.green : T.red,
            border: `1px solid ${dbMsg.type === 'success' ? 'rgba(5,150,105,0.2)' : 'rgba(220,38,38,0.2)'}` }}>
            {dbMsg.text}
          </div>
        )}

        {dbWorking && (
          <div style={{ marginTop:14, display:'flex', alignItems:'center', gap:10, fontSize:13, color:T.g500 }}>
            <div style={{ width:16, height:16, border:'2px solid #CBD5E1',
              borderTop:'2px solid #1346A3', borderRadius:'50%',
              animation:'spin 0.9s linear infinite' }} />
            <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
            Working…
          </div>
        )}
      </Card>

      {/* Confirmation modal */}
      {confirmOp && (
        <div onClick={() => setConfirmOp(null)}
          style={{ position:'fixed', inset:0, background:'rgba(10,22,40,0.6)',
            display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000 }}>
          <div onClick={e => e.stopPropagation()}
            style={{ background:'white', borderRadius:16, padding:32, width:440,
              boxShadow:'0 24px 80px rgba(0,0,0,0.3)' }}>
            <div style={{ fontSize:22, marginBottom:12 }}>
              {confirmOp === 'clear' ? '🗑' : '🔄'}
            </div>
            <h3 style={{ fontSize:17, fontWeight:800, color:T.navy, marginBottom:8 }}>
              {confirmOp === 'clear' ? 'Clear All Academic Records?' : 'Regenerate Sample Records?'}
            </h3>
            <p style={{ fontSize:13, color:T.g600, lineHeight:1.7, marginBottom:20 }}>
              {confirmOp === 'clear'
                ? 'This will permanently delete all students, lecturers, courses, results, and predictions. Admin accounts will be preserved. This cannot be undone.'
                : 'This will first clear all academic data, then regenerate 750 sample students with results and AI predictions. The process runs in the background and takes 2–3 minutes.'}
            </p>
            <div style={{ display:'flex', gap:10, justifyContent:'flex-end' }}>
              <Btn variant="secondary" onClick={() => setConfirmOp(null)}>Cancel</Btn>
              <Btn variant={confirmOp === 'clear' ? 'danger' : 'primary'}
                onClick={() => handleDbOp(confirmOp)}>
                {confirmOp === 'clear' ? 'Yes, Clear Everything' : 'Yes, Regenerate'}
              </Btn>
            </div>
          </div>
        </div>
      )}

      {/* Upload history */}
      <Card>
        <CardTitle>Upload History</CardTitle>
        {loading && <LoadingState />}
        {!loading && error && <ErrorState message={error} onRetry={refetch} />}
        {!loading && !error && (!history || history.length === 0) && (
          <EmptyState message="No uploads yet." sub="Uploaded files will appear here." />
        )}
        {!loading && !error && history?.length > 0 && (
          <DataTable columns={['File','Type','Records','Uploaded By','Date','Status']}>
            {history.map((u, i) => (
              <TR key={i}>
                <TD style={{ fontFamily:'monospace', fontSize:12 }}>{u.filename}</TD>
                <TD>{u.type}</TD>
                <TD>{u.records}</TD>
                <TD>{u.uploadedBy}</TD>
                <TD style={{ fontSize:12, color:T.g500 }}>{u.date}</TD>
                <TD>
                  <Badge variant={u.status === 'processed' ? 'green' : u.status === 'error' ? 'red' : 'amber'}>
                    {u.status === 'processed' ? '✓ Processed'
                      : u.status === 'error'  ? `⚠ ${u.errorCount ?? ''} Errors`
                      : 'Processing…'}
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
