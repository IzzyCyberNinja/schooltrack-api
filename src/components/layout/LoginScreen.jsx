import { useState } from 'react';
import { T } from '../../tokens.js';
import { useAuth } from '../../context/AuthContext.jsx';

const ROLES = [
  { id:'student',  icon:'🎓', label:'Student'  },
  { id:'lecturer', icon:'👨‍🏫', label:'Lecturer' },
  { id:'admin',    icon:'🛡️', label:'Admin'    },
];

const PILLS = [
  { color:'#14B8A6', label:'AI-Powered Risk Prediction' },
  { color:'#8B5CF6', label:'Early Intervention Alerts'  },
  { color:'#F59E0B', label:'Claude AI Recommendations'  },
  { color:'#3B82F6', label:'Nigerian University Context' },
];

export default function LoginScreen({ onLogin }) {
  const { login } = useAuth();
  const [role,       setRole]       = useState('student');
  const [identifier, setIdentifier] = useState('');
  const [password,   setPassword]   = useState('');
  const [loading,    setLoading]    = useState(false);
  const [error,      setError]      = useState(null);

  const handleSubmit = async e => {
    e.preventDefault();
    if (!identifier || !password) { setError('Please enter your ID and password.'); return; }
    setLoading(true); setError(null);
    try {
      const user = await login({ identifier, password, role });
      onLogin(user);
    } catch (err) {
      setError(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: '100vh',
      display:   'flex',
      alignItems: 'stretch',
      background: 'linear-gradient(135deg,#0A1628 0%,#1A2D50 50%,#0D2040 100%)',
      position: 'relative',
      overflow: 'hidden',
    }}>
      {/* Background glow */}
      <div style={{
        position: 'absolute', inset: 0, pointerEvents: 'none',
        background: `radial-gradient(ellipse at 30% 50%, rgba(19,70,163,0.3) 0%, transparent 60%),
                     radial-gradient(ellipse at 80% 20%, rgba(13,148,136,0.2) 0%, transparent 50%)`,
      }} />

      {/* ── Left panel — fills 50% on fullscreen ────────────────── */}
      <div style={{
        flex: 1,
        display: 'flex', flexDirection: 'column', justifyContent: 'center',
        padding: 'clamp(32px, 6vw, 80px)',
        position: 'relative', zIndex: 2,
      }}>
        {/* Logo */}
        <div style={{ display:'flex', alignItems:'center', gap:14, marginBottom:56 }}>
          <div style={{
            width:52, height:52,
            background:'linear-gradient(135deg,#0D9488,#1A5FCE)',
            borderRadius:16, display:'flex', alignItems:'center', justifyContent:'center',
            fontSize:24, boxShadow:'0 4px 20px rgba(13,148,136,0.4)',
          }}>🎓</div>
          <div>
            <div style={{ fontSize:22, fontWeight:800, color:'white', letterSpacing:-0.5 }}>
              ScholarTrack AI
            </div>
            <div style={{ fontSize:11, color:'rgba(255,255,255,0.5)', letterSpacing:1, textTransform:'uppercase' }}>
              Academic Intelligence Platform
            </div>
          </div>
        </div>

        {/* Headline */}
        <h1 style={{ fontSize:'clamp(28px,4vw,46px)', fontWeight:800, color:'white',
          lineHeight:1.15, marginBottom:20, letterSpacing:-1 }}>
          Predict. Identify.<br />
          <span style={{ color:'#14B8A6' }}>Improve. Succeed.</span>
        </h1>

        {/* Student-project description */}
        <p style={{ color:'rgba(255,255,255,0.65)', fontSize:15, lineHeight:1.8,
          maxWidth:460, marginBottom:12 }}>
          <strong style={{ color:'rgba(255,255,255,0.9)' }}>ScholarTrack AI</strong> is a
          final-year B.Sc. Computer Science project developed at <strong style={{ color:'rgba(255,255,255,0.9)' }}>Bowen University</strong>.
          It applies machine learning (Random Forest) and the Claude AI large language model
          to analyse student behavioural and academic data, detect at-risk learners early,
          and deliver personalised intervention recommendations — aligned with the Nigerian
          university grading structure.
        </p>

        <p style={{ color:'rgba(255,255,255,0.4)', fontSize:12, marginBottom:36, fontStyle:'italic' }}>
          B.Sc. Project · Dept. of Computer Science · 2025/2026 Session
        </p>

        {/* Feature pills */}
        <div style={{ display:'flex', flexWrap:'wrap', gap:10 }}>
          {PILLS.map(p => (
            <div key={p.label} style={{
              padding:'7px 16px', borderRadius:50,
              background:'rgba(255,255,255,0.07)', border:'1px solid rgba(255,255,255,0.12)',
              color:'rgba(255,255,255,0.75)', fontSize:12, fontWeight:500,
              display:'flex', alignItems:'center', gap:6,
            }}>
              <div style={{ width:6, height:6, borderRadius:'50%', background:p.color }} />
              {p.label}
            </div>
          ))}
        </div>
      </div>

      {/* ── Right panel — fills 50% on fullscreen, form centered inside ─ */}
      <div style={{
        flex: 1,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        padding: 'clamp(24px, 4vw, 60px)',
        position: 'relative', zIndex: 2,
      }}>
        <form onSubmit={handleSubmit} style={{
          width: '100%', maxWidth: 480,
          background: 'white', borderRadius: 24, padding: 'clamp(28px, 4vw, 44px)',
          boxShadow: '0 24px 80px rgba(0,0,0,0.35)',
        }}>
          <h2 style={{ fontSize:24, fontWeight:800, color:T.navy, marginBottom:4 }}>
            Welcome back 👋
          </h2>
          <div style={{ color:T.g500, fontSize:14, marginBottom:32 }}>
            Sign in to your account to continue
          </div>

          {/* Role selector */}
          <div style={{ fontSize:12, fontWeight:700, color:T.g500,
            textTransform:'uppercase', letterSpacing:'0.5px', marginBottom:10 }}>
            Select your role
          </div>
          <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:10, marginBottom:28 }}>
            {ROLES.map(r => (
              <button key={r.id} type="button" onClick={() => setRole(r.id)}
                style={{
                  border:`2px solid ${role===r.id ? T.blue : T.g200}`, borderRadius:14,
                  padding:'16px 8px', background: role===r.id ? 'rgba(19,70,163,0.04)' : 'white',
                  display:'flex', flexDirection:'column', alignItems:'center', gap:8,
                  cursor:'pointer', transition:'all 0.2s', fontFamily:"'Plus Jakarta Sans',sans-serif",
                }}>
                <div style={{
                  width:40, height:40, borderRadius:12, fontSize:18,
                  background: role===r.id ? T.blue : T.g200,
                  display:'flex', alignItems:'center', justifyContent:'center', transition:'all 0.2s',
                }}>{r.icon}</div>
                <div style={{ fontSize:12, fontWeight:700,
                  color: role===r.id ? T.blue : T.g600,
                  textTransform:'uppercase', letterSpacing:'0.5px',
                }}>{r.label}</div>
              </button>
            ))}
          </div>

          {/* Email / Matric */}
          <div style={{ marginBottom:18 }}>
            <label style={{ display:'block', fontSize:12, fontWeight:700, color:T.g600,
              marginBottom:7, textTransform:'uppercase', letterSpacing:'0.5px' }}>
              Email / Matric Number
            </label>
            <input type="text" value={identifier} onChange={e => setIdentifier(e.target.value)}
              placeholder="Enter your email or matric number"
              style={{ width:'100%', padding:'13px 16px', border:`2px solid ${T.g200}`, borderRadius:10,
                fontSize:14, fontFamily:"'Plus Jakarta Sans',sans-serif", color:T.g800,
                outline:'none', transition:'border 0.2s', boxSizing:'border-box' }}
              onFocus={e=>e.target.style.borderColor=T.blue}
              onBlur={e=>e.target.style.borderColor=T.g200} />
          </div>

          {/* Password */}
          <div style={{ marginBottom:24 }}>
            <label style={{ display:'block', fontSize:12, fontWeight:700, color:T.g600,
              marginBottom:7, textTransform:'uppercase', letterSpacing:'0.5px' }}>
              Password
            </label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              style={{ width:'100%', padding:'13px 16px', border:`2px solid ${T.g200}`, borderRadius:10,
                fontSize:14, fontFamily:"'Plus Jakarta Sans',sans-serif", color:T.g800,
                outline:'none', transition:'border 0.2s', boxSizing:'border-box' }}
              onFocus={e=>e.target.style.borderColor=T.blue}
              onBlur={e=>e.target.style.borderColor=T.g200} />
          </div>

          {error && (
            <div style={{ background:'rgba(220,38,38,0.06)', border:`1px solid rgba(220,38,38,0.2)`,
              borderRadius:8, padding:'10px 14px', fontSize:13, color:T.red, marginBottom:16 }}>
              {error}
            </div>
          )}

          <button type="submit" disabled={loading}
            style={{ width:'100%', padding:15, border:'none', borderRadius:12,
              cursor: loading ? 'wait' : 'pointer',
              background:'linear-gradient(135deg,#1346A3,#1A5FCE)', color:'white',
              fontSize:15, fontWeight:700, letterSpacing:'0.3px',
              fontFamily:"'Plus Jakarta Sans',sans-serif",
              transition:'all 0.2s', boxShadow:'0 4px 20px rgba(19,70,163,0.3)',
              opacity: loading ? 0.8 : 1 }}
            onMouseEnter={e=>{ if(!loading){ e.currentTarget.style.transform='translateY(-1px)'; e.currentTarget.style.boxShadow='0 8px 28px rgba(19,70,163,0.4)'; }}}
            onMouseLeave={e=>{ e.currentTarget.style.transform=''; e.currentTarget.style.boxShadow='0 4px 20px rgba(19,70,163,0.3)'; }}>
            {loading ? 'Signing in…' : 'Sign In →'}
          </button>

          <p style={{ textAlign:'center', margin:'20px 0 0', fontSize:11, color:T.g400 }}>
            B.Sc. Project · Bowen University · Dept. of Computer Science
          </p>
        </form>
      </div>
    </div>
  );
}
