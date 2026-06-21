import { useState } from 'react';
import { api } from '../../services/api.js';
import { useFetch } from '../../hooks/useFetch.js';
import { T } from '../../tokens.js';
import {
  PageHeader, Grid3, StatCard, Grid2, Card, CardTitle,
  WeakAreaRow, AICard, RecommendationList, Btn, Input, FormField,
  Badge, DataTable, TR, TD,
  LoadingState, ErrorState, EmptyState,
} from '../../components/ui/index.jsx';

const gradeVariant = g =>
  g === 'A' ? 'green' : g === 'B' ? 'teal' : g === 'C' ? 'blue' : g === 'D' ? 'amber' : 'red';

// ── Detailed analysis modal ───────────────────────────────────────────────────
function AnalysisModal({ onClose }) {
  const { data, loading, error } = useFetch(() => api.predictions.analysis());

  return (
    <div
      onClick={e => { if (e.target === e.currentTarget) onClose(); }}
      style={{ position:'fixed', inset:0, background:'rgba(10,22,40,0.65)',
        display:'flex', alignItems:'flex-start', justifyContent:'center',
        zIndex:1000, overflowY:'auto', padding:'40px 16px' }}>

      <div style={{ background:'white', borderRadius:20, width:'100%', maxWidth:760,
        boxShadow:'0 24px 80px rgba(0,0,0,0.3)', marginBottom:40 }}>

        {/* Header */}
        <div style={{ background:'linear-gradient(135deg,#1346A3,#0D9488)',
          borderRadius:'20px 20px 0 0', padding:'24px 32px',
          display:'flex', justifyContent:'space-between', alignItems:'center' }}>
          <div>
            <div style={{ color:'white', fontWeight:800, fontSize:18 }}>📊 Detailed CGPA Analysis</div>
            <div style={{ color:'rgba(255,255,255,0.7)', fontSize:13, marginTop:2 }}>
              ScholarTrack AI · Prediction breakdown
            </div>
          </div>
          <button onClick={onClose}
            style={{ background:'rgba(255,255,255,0.15)', border:'none', color:'white',
              width:34, height:34, borderRadius:10, fontSize:18, cursor:'pointer',
              display:'flex', alignItems:'center', justifyContent:'center' }}>✕</button>
        </div>

        <div style={{ padding:32 }}>
          {loading && (
            <div style={{ textAlign:'center', padding:'48px 0' }}>
              {/* Spinner */}
              <div style={{
                width: 52, height: 52, margin: '0 auto 20px',
                border: '4px solid rgba(19,70,163,0.12)',
                borderTop: '4px solid #1346A3',
                borderRadius: '50%',
                animation: 'spin 0.9s linear infinite',
              }} />
              <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
              <div style={{ fontSize:15, fontWeight:700, color:'#1346A3', marginBottom:6 }}>
                Generating Detailed Analysis…
              </div>
              <div style={{ fontSize:13, color:'#64748B', lineHeight:1.6, maxWidth:320, margin:'0 auto' }}>
                ScholarTrack AI is analysing your academic record, course-level impact,
                and behavioural signals. This may take a few seconds.
              </div>
            </div>
          )}
          {!loading && error && (
            <ErrorState message={`Could not load analysis: ${error}`} />
          )}
          {!loading && !error && data && (
            <>
              {/* Summary stats */}
              <div style={{ display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:14, marginBottom:24 }}>
                {[
                  { label:'Calculated CGPA',  value: data.calculatedCgpa?.toFixed(2),  color: T.navy,   note:'From your grades' },
                  { label:'AI Predicted CGPA', value: data.predictedCgpa?.toFixed(2),  color: T.blue,   note:'Trajectory-adjusted' },
                  { label:'Data Coverage',     value: `${data.dataCompleteness?.coveragePct}%`, color: data.dataCompleteness?.coveragePct < 100 ? T.amber : T.green, note:`${data.dataCompleteness?.coursesWithData}/${data.dataCompleteness?.registeredCourses} courses` },
                ].map(s => (
                  <div key={s.label} style={{ background:T.g50, borderRadius:12, padding:'14px 16px',
                    borderLeft:`3px solid ${s.color}` }}>
                    <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase',
                      letterSpacing:'0.5px', marginBottom:4 }}>{s.label}</div>
                    <div style={{ fontSize:26, fontWeight:800, color:s.color, lineHeight:1 }}>{s.value}</div>
                    <div style={{ fontSize:11, color:T.g400, marginTop:3 }}>{s.note}</div>
                  </div>
                ))}
              </div>

              {/* Data completeness note */}
              {data.dataCompleteness?.coveragePct < 100 && (
                <div style={{ background:'rgba(217,119,6,0.07)', border:'1px solid rgba(217,119,6,0.2)',
                  borderRadius:10, padding:'12px 16px', marginBottom:20, fontSize:13,
                  color:'#92400E', lineHeight:1.65 }}>
                  ⚠ {data.dataCompleteness.note}
                </div>
              )}

              {/* Claude / rule-based narrative */}
              {data.narrative && (
                <Card style={{ marginBottom:20 }}>
                  <CardTitle>🤖 AI Analysis</CardTitle>
                  <div style={{ fontSize:13.5, color:T.g700, lineHeight:1.8, whiteSpace:'pre-line' }}>
                    {data.narrative}
                  </div>
                </Card>
              )}

              {/* Per-course impact table */}
              <Card style={{ marginBottom:20 }}>
                <CardTitle>📚 Course-Level Impact on CGPA</CardTitle>
                <DataTable columns={['Course','Title','CA','Exam','Total','Grade','GP','Units','Weighted GP','Impact']}>
                  {(data.courseImpact ?? []).map((c, i) => (
                    <TR key={i}>
                      <TD><code style={{ fontSize:12, fontFamily:'monospace', color:T.blue }}>{c.course}</code></TD>
                      <TD style={{ fontSize:12 }}>{c.title}</TD>
                      <TD>{c.ca ?? '—'}</TD>
                      <TD>{c.exam ?? '—'}</TD>
                      <TD style={{ fontWeight:700 }}>{c.total}</TD>
                      <TD><Badge variant={gradeVariant(c.grade)}>{c.grade}</Badge></TD>
                      <TD style={{ fontWeight:700 }}>{c.grade_point}</TD>
                      <TD>{c.units}</TD>
                      <TD style={{ fontWeight:700, color: c.grade_point >= 3 ? T.green : T.red }}>
                        {c.weighted_gp}
                      </TD>
                      <TD>
                        <Badge variant={c.impact === 'positive' ? 'green' : c.impact === 'negative' ? 'red' : 'amber'}>
                          {c.impact}
                        </Badge>
                      </TD>
                    </TR>
                  ))}
                </DataTable>
                <div style={{ fontSize:12, color:T.g400, marginTop:10, paddingTop:10,
                  borderTop:`1px solid ${T.g100}` }}>
                  Weighted GP = Grade Point × Credit Units · CGPA = Sum of Weighted GP ÷ Total Units
                </div>
              </Card>

              {/* Risk drivers */}
              {data.riskDrivers?.length > 0 && (
                <Card style={{ marginBottom:20 }}>
                  <CardTitle>⚠ Behavioural Risk Signals Detected</CardTitle>
                  <ul style={{ margin:0, padding:0, listStyle:'none', display:'flex',
                    flexDirection:'column', gap:10 }}>
                    {data.riskDrivers.map((d, i) => (
                      <li key={i} style={{ display:'flex', gap:10, alignItems:'flex-start' }}>
                        <span style={{ color:T.amber, fontSize:16, flexShrink:0 }}>•</span>
                        <span style={{ fontSize:13.5, color:T.g700, lineHeight:1.6 }}>{d}</span>
                      </li>
                    ))}
                  </ul>
                </Card>
              )}

              {/* Top ML factors */}
              <Card>
                <CardTitle>🧠 Top Factors in the ML Model</CardTitle>
                <p style={{ fontSize:13, color:T.g500, marginBottom:14 }}>
                  These are the features the Random Forest model weighted most heavily when generating your prediction:
                </p>
                {(data.topFactors ?? []).map((f, i) => (
                  <div key={i} style={{ marginBottom:12 }}>
                    <div style={{ display:'flex', justifyContent:'space-between',
                      fontSize:13, marginBottom:4 }}>
                      <span style={{ fontWeight:600, color:T.g800 }}>{f.feature}</span>
                      <span style={{ color:T.g500, fontSize:12 }}>
                        {f.importance}% importance · your value: <strong>{f.value ?? '—'}</strong>
                      </span>
                    </div>
                    <div style={{ height:6, background:T.g100, borderRadius:3, overflow:'hidden' }}>
                      <div style={{ height:'100%', width:`${f.importance * 3}%`,
                        background: T.blue, borderRadius:3, transition:'width 0.6s' }} />
                    </div>
                  </div>
                ))}
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}


// ── Main prediction page ──────────────────────────────────────────────────────
export default function StudentPrediction() {
  const { data, loading, error, refetch } = useFetch(() => api.predictions.mine());
  const { data: targetData, refetch: refetchTarget } = useFetch(() => api.students.getTarget());

  const [targetInput,  setTargetInput]  = useState('');
  const [saving,       setSaving]       = useState(false);
  const [targetMsg,    setTargetMsg]    = useState(null);
  const [showAnalysis, setShowAnalysis] = useState(false);

  if (loading) return <LoadingState />;
  if (error)   return <ErrorState message={error} onRetry={refetch} />;

  if (!data) return (
    <EmptyState
      message="No AI prediction available yet."
      sub="Predictions are generated after your results are processed. Check back later." />
  );

  const handleSetTarget = async () => {
    const val = parseFloat(targetInput);
    if (isNaN(val) || val < 1.0 || val > 5.0) {
      setTargetMsg({ type: 'error', text: 'Enter a valid CGPA between 1.0 and 5.0' });
      return;
    }
    setSaving(true); setTargetMsg(null);
    try {
      await api.students.setTarget(val);
      setTargetMsg({ type: 'success', text: `Target CGPA set to ${val.toFixed(2)}` });
      setTargetInput('');
      refetchTarget();
    } catch (err) {
      setTargetMsg({ type: 'error', text: err.message });
    } finally {
      setSaving(false);
    }
  };

  const analysis  = targetData?.analysis;
  const targetSet = !!targetData?.target_cgpa;

  return (
    <>
      <PageHeader title="🤖 AI Academic Prediction"
        subtitle="Machine learning predictions powered by Random Forest + ScholarTrack AI" />

      <Grid3>
        <StatCard icon="🎯" label="Predicted Final CGPA"   value={data.predictedCgpa}
          delta="If current trend continues" bg="rgba(19,70,163,0.08)" />
        <StatCard icon="📉" label="Predicted Risk"          value={data.predictedRisk}
          delta="Next semester"             bg="rgba(217,119,6,0.1)"  />
        <StatCard icon="🏆" label="Expected Classification" value={data.classification}
          delta={data.classificationFull}  bg="rgba(5,150,105,0.1)"  />
      </Grid3>

      {/* Detailed analysis link */}
      <div style={{ display:'flex', justifyContent:'flex-end', marginBottom:16 }}>
        <Btn variant="secondary" size="sm" onClick={() => setShowAnalysis(true)}>
          📊 View Detailed Analysis →
        </Btn>
      </div>

      <Grid2>
        <Card>
          <CardTitle>Weak Areas Detected</CardTitle>
          {data.weakAreas?.length > 0
            ? data.weakAreas.map((w, i) => (
                <WeakAreaRow key={i} label={w.subject} desc={w.topics} risk={w.risk} />
              ))
            : <div style={{ padding:'24px 0', textAlign:'center', color:'#64748B', fontSize:13 }}>
                No weak areas detected — great work!
              </div>
          }
        </Card>
        <Card>
          <CardTitle>Strong Areas</CardTitle>
          {data.strongAreas?.length > 0
            ? data.strongAreas.map((s, i) => (
                <WeakAreaRow key={i} label={s.subject} desc={s.topics} risk="low" />
              ))
            : <div style={{ padding:'24px 0', textAlign:'center', color:'#64748B', fontSize:13 }}>
                Strong area data not yet available.
              </div>
          }
        </Card>
      </Grid2>

      {/* Target CGPA */}
      <Card style={{ marginBottom: 20 }}>
        <CardTitle>🎯 Target CGPA</CardTitle>
        {targetSet ? (
          <>
            <div style={{ display:'flex', gap:24, marginBottom:16, flexWrap:'wrap' }}>
              <div>
                <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase', letterSpacing:'0.5px' }}>Your Target</div>
                <div style={{ fontSize:28, fontWeight:800, color:T.blue }}>{targetData.target_cgpa?.toFixed(2)}</div>
              </div>
              <div>
                <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase', letterSpacing:'0.5px' }}>Current CGPA</div>
                <div style={{ fontSize:28, fontWeight:800,
                  color: parseFloat(targetData.current_cgpa) >= parseFloat(targetData.target_cgpa) ? T.green : T.amber }}>
                  {parseFloat(targetData.current_cgpa).toFixed(2)}
                </div>
              </div>
              {analysis && (
                <div>
                  <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase', letterSpacing:'0.5px' }}>Required Grade</div>
                  <div style={{ fontSize:28, fontWeight:800, color: analysis.achievable ? T.teal : T.red }}>
                    {analysis.achievable ? analysis.required_grade : 'Not Achievable'}
                  </div>
                </div>
              )}
            </div>
            {analysis && (
              <div style={{ background: analysis.achievable ? 'rgba(13,148,136,0.06)' : 'rgba(220,38,38,0.06)',
                border: `1px solid ${analysis.achievable ? 'rgba(13,148,136,0.2)' : 'rgba(220,38,38,0.2)'}`,
                borderRadius:10, padding:14, fontSize:13, color:T.g700, lineHeight:1.7, marginBottom:14 }}>
                {analysis.message}
              </div>
            )}
          </>
        ) : (
          <p style={{ fontSize:13, color:T.g500, marginBottom:14 }}>
            Set a target CGPA to see what grades you need in upcoming assessments to stay on track.
          </p>
        )}

        <div style={{ display:'flex', gap:10, alignItems:'flex-end', flexWrap:'wrap' }}>
          <FormField label={targetSet ? 'Update Target CGPA (1.0 – 5.0)' : 'Set Target CGPA (1.0 – 5.0)'}>
            <Input type="number" value={targetInput}
              onChange={e => setTargetInput(e.target.value)}
              placeholder={targetSet ? `Current: ${targetData.target_cgpa?.toFixed(2)}` : 'e.g. 4.50'}
              style={{ width: 180 }} />
          </FormField>
          <Btn onClick={handleSetTarget} disabled={saving || !targetInput}>
            {saving ? '⏳ Saving…' : targetSet ? '✏️ Update Target' : '🎯 Set Target'}
          </Btn>
        </div>
        {targetMsg && (
          <p style={{ marginTop:8, fontSize:12,
            color: targetMsg.type === 'success' ? T.green : T.red }}>
            {targetMsg.type === 'success' ? '✓' : '⚠'} {targetMsg.text}
          </p>
        )}
      </Card>

      {data.recommendation && (
        <AICard actions={<Btn size="sm">📬 Notify My Lecturer</Btn>}>
          <RecommendationList text={data.recommendation} />
        </AICard>
      )}

      {/* Detailed analysis modal */}
      {showAnalysis && <AnalysisModal onClose={() => setShowAnalysis(false)} />}
    </>
  );
}
