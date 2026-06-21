import { T } from '../../tokens.js';
import { useAuth } from '../../context/AuthContext.jsx';

const roleColors  = { student:T.blue, lecturer:T.teal, admin:T.purple };
const roleTagBg   = { student:'rgba(19,70,163,0.08)', lecturer:'rgba(13,148,136,0.1)', admin:'rgba(124,58,237,0.08)' };

export default function Topbar({ cfg, onLogout, onNotifClick }) {
  const { user } = useAuth();
  const role = user?.role ?? 'student';
  const initials = user?.name
    ? user.name.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase()
    : cfg.avatar;

  return (
    <div style={{ height:64, background:'white', borderBottom:`1px solid ${T.g200}`,
      display:'flex', alignItems:'center', padding:'0 28px', gap:20,
      position:'sticky', top:0, zIndex:100, boxShadow:'0 1px 12px rgba(0,0,0,0.04)' }}>
      <div style={{ display:'flex', alignItems:'center', gap:10, fontWeight:800, fontSize:17, color:T.navy }}>
        <div style={{ width:34, height:34, background:'linear-gradient(135deg,#0D9488,#1A5FCE)',
          borderRadius:10, display:'flex', alignItems:'center', justifyContent:'center', fontSize:16 }}>🎓</div>
        ScholarTrack AI
      </div>
      <div style={{ marginLeft:20, fontSize:13, fontWeight:600, color:T.g500,
        paddingLeft:20, borderLeft:`1px solid ${T.g200}` }}>{cfg.title}</div>
      <div style={{ flex:1 }} />
      <div style={{ display:'flex', alignItems:'center', gap:12 }}>
        <button onClick={onNotifClick}
          style={{ width:38, height:38, border:'none', background:T.g100, borderRadius:10,
            display:'flex', alignItems:'center', justifyContent:'center', fontSize:16, cursor:'pointer',
            position:'relative' }}>
          🔔
        </button>
        <div style={{ width:36, height:36, borderRadius:10,
          background:'linear-gradient(135deg,#1346A3,#0D9488)',
          display:'flex', alignItems:'center', justifyContent:'center',
          fontSize:13, fontWeight:700, color:'white' }}>
          {initials}
        </div>
        <span style={{ padding:'4px 12px', borderRadius:20, fontSize:11, fontWeight:700,
          textTransform:'uppercase', letterSpacing:'0.8px',
          background:roleTagBg[role], color:roleColors[role] }}>
          {cfg.roleLabel}
        </span>
        <button onClick={onLogout}
          style={{ padding:'7px 16px', border:`1.5px solid ${T.g200}`, borderRadius:8,
            background:'white', fontSize:12, fontWeight:600, color:T.g600, cursor:'pointer',
            fontFamily:"'Plus Jakarta Sans',sans-serif", transition:'all 0.2s' }}
          onMouseEnter={e=>{ e.currentTarget.style.borderColor=T.red; e.currentTarget.style.color=T.red; }}
          onMouseLeave={e=>{ e.currentTarget.style.borderColor=T.g200; e.currentTarget.style.color=T.g600; }}>
          Log out
        </button>
      </div>
    </div>
  );
}
