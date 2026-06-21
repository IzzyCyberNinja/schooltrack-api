import { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext.jsx';
import { api } from '../../services/api.js';
import { useFetch } from '../../hooks/useFetch.js';
import { T } from '../../tokens.js';
import {
  Card, CardTitle, Grid2, PageHeader,
  FormField, Input, ToggleRow, Btn, LoadingState,
} from '../ui/index.jsx';

// ── GPA scale reference ───────────────────────────────────────────────────────
const GPA_CLASSES = [
  { min: 4.50, label: 'First Class Honours',          color: '#059669' },
  { min: 3.50, label: 'Second Class Upper Division',  color: '#1346A3' },
  { min: 2.40, label: 'Second Class Lower Division',  color: '#D97706' },
  { min: 1.50, label: 'Third Class',                  color: '#DC2626' },
  { min: 0.00, label: 'Pass',                         color: '#94A3B8' },
];

function cgpaClass(cgpa) {
  return GPA_CLASSES.find(c => cgpa >= c.min) ?? GPA_CLASSES.at(-1);
}

// ── Target CGPA card (students only) ─────────────────────────────────────────
function TargetCgpaCard() {
  const { user } = useAuth();
  const currentCgpa = parseFloat(user?.cgpa ?? 0);

  const { data: targetData, refetch: refetchTarget } = useFetch(() => api.students.getTarget());

  const [input,    setInput]    = useState('');
  const [saving,   setSaving]   = useState(false);
  const [msg,      setMsg]      = useState(null);

  // Pre-fill input when existing target loads
  useEffect(() => {
    if (targetData?.target_cgpa) {
      setInput(String(targetData.target_cgpa));
    }
  }, [targetData]);

  const analysis   = targetData?.analysis;
  const targetSet  = !!targetData?.target_cgpa;
  const targetVal  = targetData?.target_cgpa ?? null;
  const onTrack    = targetVal !== null && currentCgpa >= targetVal;
  const cls        = cgpaClass(currentCgpa);

  const handleSave = async () => {
    const val = parseFloat(input);
    if (isNaN(val) || val < 1.0 || val > 5.0) {
      setMsg({ type: 'error', text: 'Enter a value between 1.0 and 5.0' });
      return;
    }
    setSaving(true); setMsg(null);
    try {
      await api.students.setTarget(val);
      setMsg({ type: 'success', text: `Target CGPA updated to ${val.toFixed(2)}` });
      refetchTarget();
    } catch (err) {
      setMsg({ type: 'error', text: err.message });
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card style={{ marginTop: 20 }}>
      <CardTitle>🎯 Academic Target</CardTitle>
      <p style={{ fontSize:13, color:T.g500, marginBottom:20, lineHeight:1.6 }}>
        Set a target CGPA and ScholarTrack AI will calculate the grades you need
        in upcoming assessments to reach it, and alert you if you fall behind.
      </p>

      {/* Current CGPA + target side by side */}
      <div style={{ display:'flex', gap:24, flexWrap:'wrap', marginBottom:20 }}>

        {/* Current CGPA */}
        <div style={{ flex:1, minWidth:140, background: T.g50, borderRadius:12,
          padding:'16px 20px', borderLeft:`4px solid ${cls.color}` }}>
          <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase',
            letterSpacing:'0.5px', marginBottom:4 }}>Current CGPA</div>
          <div style={{ fontSize:32, fontWeight:800, color:cls.color, lineHeight:1 }}>
            {currentCgpa.toFixed(2)}
          </div>
          <div style={{ fontSize:12, color:T.g500, marginTop:4 }}>{cls.label}</div>
        </div>

        {/* Target CGPA (if set) */}
        {targetSet && (
          <div style={{ flex:1, minWidth:140, borderRadius:12, padding:'16px 20px',
            background: onTrack ? 'rgba(5,150,105,0.06)' : 'rgba(217,119,6,0.06)',
            borderLeft: `4px solid ${onTrack ? T.green : T.amber}` }}>
            <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase',
              letterSpacing:'0.5px', marginBottom:4 }}>Your Target</div>
            <div style={{ fontSize:32, fontWeight:800,
              color: onTrack ? T.green : T.amber, lineHeight:1 }}>
              {parseFloat(targetVal).toFixed(2)}
            </div>
            <div style={{ fontSize:12, color: onTrack ? T.green : T.amber, marginTop:4, fontWeight:600 }}>
              {onTrack ? '✓ On track' : `${(targetVal - currentCgpa).toFixed(2)} pts to go`}
            </div>
          </div>
        )}

        {/* Required grade (if analysis available) */}
        {analysis && !onTrack && (
          <div style={{ flex:1, minWidth:140, background:'rgba(19,70,163,0.05)',
            borderRadius:12, padding:'16px 20px', borderLeft:`4px solid ${T.blue}` }}>
            <div style={{ fontSize:11, color:T.g500, textTransform:'uppercase',
              letterSpacing:'0.5px', marginBottom:4 }}>Avg Grade Needed</div>
            <div style={{ fontSize:32, fontWeight:800,
              color: analysis.achievable ? T.blue : T.red, lineHeight:1 }}>
              {analysis.achievable ? analysis.required_grade : '—'}
            </div>
            <div style={{ fontSize:12, color:T.g500, marginTop:4 }}>
              {analysis.achievable
                ? `GP ${analysis.required_avg_gp} over ${analysis.semesters_left} sem(s)`
                : 'Not achievable'}
            </div>
          </div>
        )}
      </div>

      {/* Analysis message */}
      {analysis && (
        <div style={{ background: analysis.achievable
            ? (onTrack ? 'rgba(5,150,105,0.06)' : 'rgba(19,70,163,0.06)')
            : 'rgba(220,38,38,0.06)',
          border: `1px solid ${analysis.achievable
            ? (onTrack ? 'rgba(5,150,105,0.2)' : 'rgba(19,70,163,0.15)')
            : 'rgba(220,38,38,0.2)'}`,
          borderRadius:10, padding:'12px 16px',
          fontSize:13, color:T.g700, lineHeight:1.7, marginBottom:20 }}>
          {analysis.message}
        </div>
      )}

      {/* GPA scale reference */}
      <div style={{ marginBottom:20 }}>
        <div style={{ fontSize:11, color:T.g400, textTransform:'uppercase',
          letterSpacing:'0.5px', marginBottom:8 }}>5-Point GPA Scale (Nigerian Universities)</div>
        <div style={{ display:'flex', gap:8, flexWrap:'wrap' }}>
          {GPA_CLASSES.map(c => (
            <div key={c.label} style={{ display:'flex', alignItems:'center', gap:6,
              padding:'4px 10px', borderRadius:20,
              background:`${c.color}14`, border:`1px solid ${c.color}33` }}>
              <div style={{ width:8, height:8, borderRadius:'50%', background:c.color }} />
              <span style={{ fontSize:11, fontWeight:700, color:c.color }}>
                {c.min.toFixed(1)}+
              </span>
              <span style={{ fontSize:11, color:T.g500 }}>{c.label}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Input + save */}
      <div style={{ display:'flex', gap:10, alignItems:'flex-end', flexWrap:'wrap' }}>
        <FormField label={targetSet ? 'Update Target CGPA (1.0 – 5.0)' : 'Set Your Target CGPA (1.0 – 5.0)'}>
          <Input
            type="number"
            value={input}
            onChange={e => setInput(e.target.value)}
            placeholder={targetSet
              ? `Current target: ${parseFloat(targetVal).toFixed(2)}`
              : 'e.g. 4.50'}
            style={{ width: 200 }}
          />
        </FormField>
        <Btn onClick={handleSave} disabled={saving || !input}>
          {saving ? '⏳ Saving…' : targetSet ? '✏️ Update Target' : '🎯 Set Target'}
        </Btn>
        {targetSet && (
          <Btn variant="secondary" onClick={() => { setInput(''); setMsg(null); }}
            disabled={saving}>
            Clear
          </Btn>
        )}
      </div>

      {msg && (
        <p style={{ marginTop:10, fontSize:12,
          color: msg.type === 'success' ? T.green : T.red }}>
          {msg.type === 'success' ? '✓' : '⚠'} {msg.text}
        </p>
      )}
    </Card>
  );
}


// ── Main settings page ────────────────────────────────────────────────────────
export default function SettingsPage() {
  const { user } = useAuth();
  const isStudent = user?.role === 'student';

  const { data: storedPrefs, loading: prefsLoading } = useFetch(() => api.users.getPreferences());

  const [saving, setSaving] = useState(false);
  const [msg,    setMsg]    = useState(null);

  const [prefs, setPrefs] = useState({
    aiPred: true, atRisk: true, results: true, email: false,
  });

  const [form, setForm] = useState({
    firstName: '', lastName: '', email: '', phone: '',
  });

  useEffect(() => {
    if (user) {
      setForm({
        firstName: user.first_name ?? user.name?.split(' ')[0] ?? '',
        lastName:  user.last_name  ?? user.name?.split(' ').slice(1).join(' ') ?? '',
        email:     user.email ?? '',
        phone:     user.phone ?? '',
      });
    }
  }, [user]);

  useEffect(() => {
    if (storedPrefs) {
      setPrefs({
        aiPred:  storedPrefs.aiPred  ?? storedPrefs.riskAlerts         ?? true,
        atRisk:  storedPrefs.atRisk  ?? storedPrefs.riskAlerts         ?? true,
        results: storedPrefs.results                                    ?? true,
        email:   storedPrefs.email   ?? storedPrefs.emailNotifications ?? false,
      });
    }
  }, [storedPrefs]);

  const toggle   = key  => setPrefs(p => ({ ...p, [key]: !p[key] }));
  const setField = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const saveAccount = async () => {
    setSaving(true); setMsg(null);
    try {
      await api.users.updateMe({ first_name: form.firstName, last_name: form.lastName, phone: form.phone });
      setMsg({ type: 'success', text: 'Account details updated.' });
    } catch (err) {
      setMsg({ type: 'error', text: err.message });
    } finally {
      setSaving(false);
    }
  };

  const savePrefs = async () => {
    setSaving(true); setMsg(null);
    try {
      await api.users.updatePreferences(prefs);
      setMsg({ type: 'success', text: 'Preferences saved.' });
    } catch (err) {
      setMsg({ type: 'error', text: err.message });
    } finally {
      setSaving(false);
    }
  };

  if (prefsLoading) return <LoadingState />;

  return (
    <>
      <PageHeader title="Settings" subtitle="Manage your account, preferences and academic target" />

      {msg && (
        <div style={{ padding:'10px 16px', borderRadius:8, marginBottom:16, fontSize:13,
          background: msg.type === 'success' ? 'rgba(5,150,105,0.08)' : 'rgba(220,38,38,0.08)',
          color: msg.type === 'success' ? '#059669' : '#DC2626',
          border: `1px solid ${msg.type === 'success' ? 'rgba(5,150,105,0.2)' : 'rgba(220,38,38,0.2)'}` }}>
          {msg.text}
        </div>
      )}

      <Grid2>
        {/* Account details */}
        <Card>
          <CardTitle>Account Settings</CardTitle>
          <div style={{ display:'flex', gap:14, marginBottom:14 }}>
            <FormField label="First Name">
              <Input value={form.firstName} onChange={e => setField('firstName', e.target.value)} />
            </FormField>
            <FormField label="Last Name">
              <Input value={form.lastName} onChange={e => setField('lastName', e.target.value)} />
            </FormField>
          </div>
          <div style={{ marginBottom:14 }}>
            <FormField label="Email">
              <Input value={form.email} disabled />
            </FormField>
          </div>
          <div style={{ marginBottom:20 }}>
            <FormField label="Phone">
              <Input value={form.phone} onChange={e => setField('phone', e.target.value)}
                placeholder="+234 xxx xxx xxxx" />
            </FormField>
          </div>
          <Btn onClick={saveAccount} disabled={saving}>Save Changes</Btn>
        </Card>

        {/* Notification preferences */}
        <Card>
          <CardTitle>Notification Preferences</CardTitle>
          <ToggleRow label="AI Predictions"
            desc="Receive alerts when new predictions are generated"
            on={prefs.aiPred}  onChange={() => toggle('aiPred')} />
          <ToggleRow label="At-Risk Alerts"
            desc="Get notified when risk level changes"
            on={prefs.atRisk}  onChange={() => toggle('atRisk')} />
          <ToggleRow label="Result Updates"
            desc="Notify when new results are published"
            on={prefs.results} onChange={() => toggle('results')} />
          <ToggleRow label="Email Digest"
            desc="Receive email notifications for risk alerts"
            on={prefs.email}   onChange={() => toggle('email')} />
          <Btn style={{ marginTop:16 }} onClick={savePrefs} disabled={saving}>
            Save Preferences
          </Btn>
        </Card>
      </Grid2>

      {/* Target CGPA — students only */}
      {isStudent && <TargetCgpaCard />}
    </>
  );
}
