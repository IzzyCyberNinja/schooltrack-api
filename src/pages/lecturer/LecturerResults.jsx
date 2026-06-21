import { useState, useEffect } from 'react';
import { T } from '../../tokens.js';
import { useFetch } from '../../hooks/useFetch.js';
import { api } from '../../services/api.js';
import {
  PageHeader, Card, CardTitle, DataTable, TR, TD, Btn,
  FormField, Select, Input, LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

export default function LecturerResults() {
  const [selectedCourse,     setSelectedCourse]     = useState('');
  const [selectedAssessment, setSelectedAssessment] = useState('');
  const [scores,             setScores]             = useState([]);
  const [submitting,         setSubmitting]         = useState(false);
  const [msg,                setMsg]                = useState(null);

  const { data: coursesResp, loading: coursesLoading }     = useFetch(() => api.courses.list({ page_size: 100 }));
  const courses = coursesResp?.items ?? [];
  const { data: assessments, loading: assessmentsLoading } = useFetch(
    () => selectedCourse ? api.assessments.list({ courseCode: selectedCourse }) : Promise.resolve([]),
    [selectedCourse]
  );
  const { data: studentsResp, loading: studentsLoading } = useFetch(
    () => selectedCourse
      ? api.students.list({ course_code: selectedCourse, page_size: 100 })
      : Promise.resolve({ items: [] }),
    [selectedCourse]
  );
  const students = studentsResp?.items ?? [];

  useEffect(() => {
    if (students.length) {
      setScores(students.map(s => ({
        studentId: s.id || s.student_id, matric: s.matric, name: s.name, score: '', remark: '',
      })));
    }
  }, [studentsResp]);

  const selectedMeta = assessments?.find(a => a.id === selectedAssessment);

  const handleSubmit = async () => {
    if (!selectedAssessment) { setMsg({ type:'error', text:'Please select an assessment.' }); return; }
    setSubmitting(true); setMsg(null);
    try {
      await api.results.enterScores(selectedAssessment, scores);
      setMsg({ type:'success', text:'Results saved and AI analysis triggered successfully!' });
    } catch (err) {
      setMsg({ type:'error', text: err.message || 'Failed to save results.' });
    } finally {
      setSubmitting(false);
    }
  };

  const updateScore  = (i, score)  => setScores(prev => prev.map((r, j) => j===i ? { ...r, score }  : r));
  const updateRemark = (i, remark) => setScores(prev => prev.map((r, j) => j===i ? { ...r, remark } : r));

  return (
    <>
      <PageHeader title="Enter Results" subtitle="Enter scores for student assessments" />
      <Card style={{ marginBottom:18 }}>
        <CardTitle>Select Assessment</CardTitle>
        <div style={{ display:'flex', gap:14, flexWrap:'wrap' }}>
          <FormField label="Course">
            <Select value={selectedCourse} onChange={e => { setSelectedCourse(e.target.value); setSelectedAssessment(''); }}
              disabled={coursesLoading}>
              <option value="">— Select course —</option>
              {(courses ?? []).map(c => (
                <option key={c.code} value={c.code}>{c.code} — {c.title}</option>
              ))}
            </Select>
          </FormField>
          <FormField label="Assessment">
            <Select value={selectedAssessment} onChange={e => setSelectedAssessment(e.target.value)}
              disabled={!selectedCourse || assessmentsLoading}>
              <option value="">— Select assessment —</option>
              {(assessments ?? []).map(a => (
                <option key={a.id} value={a.id}>{a.title} (Max: {a.maxScore})</option>
              ))}
            </Select>
          </FormField>
        </div>
      </Card>

      {msg && (
        <div style={{ padding:'10px 16px', borderRadius:8, marginBottom:16, fontSize:13,
          background: msg.type==='success' ? 'rgba(5,150,105,0.08)' : 'rgba(220,38,38,0.08)',
          color: msg.type==='success' ? '#059669' : '#DC2626',
          border: `1px solid ${msg.type==='success' ? 'rgba(5,150,105,0.2)' : 'rgba(220,38,38,0.2)'}` }}>
          {msg.text}
        </div>
      )}

      <Card>
        <CardTitle>
          Enter Student Scores{selectedMeta ? ` — ${selectedMeta.title} / ${selectedMeta.maxScore}` : ''}
        </CardTitle>
        {!selectedCourse && (
          <EmptyState message="Select a course and assessment above to begin entering scores." />
        )}
        {selectedCourse && studentsLoading && <LoadingState />}
        {selectedCourse && !studentsLoading && scores.length === 0 && (
          <EmptyState message="No students enrolled in this course." />
        )}
        {selectedCourse && !studentsLoading && scores.length > 0 && (
          <>
            <DataTable columns={['Matric No.','Student Name',`Score /${selectedMeta?.maxScore ?? '—'}`, 'Remarks']}>
              {scores.map((s, i) => (
                <TR key={i}>
                  <TD><code style={{ fontSize:12, fontFamily:'monospace' }}>{s.matric}</code></TD>
                  <TD style={{ fontWeight:500 }}>{s.name}</TD>
                  <TD>
                    <Input type="number" value={s.score} placeholder="0"
                      onChange={e => updateScore(i, e.target.value)}
                      style={{ width:80, textAlign:'center' }} />
                  </TD>
                  <TD>
                    <Input value={s.remark} placeholder="Optional remarks"
                      onChange={e => updateRemark(i, e.target.value)}
                      style={{ width:200 }} />
                  </TD>
                </TR>
              ))}
            </DataTable>
            <div style={{ marginTop:16, display:'flex', gap:10 }}>
              <Btn onClick={handleSubmit} disabled={submitting || !selectedAssessment}>
                {submitting ? '⏳ Saving…' : '💾 Save Results & Trigger AI'}
              </Btn>
            </div>
          </>
        )}
      </Card>
    </>
  );
}
