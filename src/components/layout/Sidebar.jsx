import { T } from '../../tokens.js';

export default function Sidebar({ nav, activePage, onNavigate }) {
  return (
    <div style={{ width:240, background:'white', borderRight:`1px solid ${T.g200}`,
      padding:'20px 14px', display:'flex', flexDirection:'column', gap:4,
      position:'sticky', top:64, height:'calc(100vh - 64px)', overflowY:'auto' }}>
      {nav.map((n, i) => {
        if (n.section) return (
          <div key={i} style={{ fontSize:10, fontWeight:700, color:T.g400, letterSpacing:1,
            textTransform:'uppercase', padding:'12px 10px 6px' }}>{n.section}</div>
        );
        const active = activePage === n.id;
        return (
          <div key={n.id} onClick={() => onNavigate(n.id)}
            style={{ display:'flex', alignItems:'center', gap:12, padding:'10px 14px',
              borderRadius:10, cursor:'pointer', transition:'all 0.15s',
              color: active ? T.blue : T.g600,
              fontWeight: active ? 700 : 500,
              fontSize:13.5,
              background: active ? 'rgba(19,70,163,0.06)' : 'transparent' }}
            onMouseEnter={e=>{ if(!active){ e.currentTarget.style.background=T.g50; e.currentTarget.style.color=T.g800; }}}
            onMouseLeave={e=>{ if(!active){ e.currentTarget.style.background='transparent'; e.currentTarget.style.color=T.g600; }}}>
            <span style={{ fontSize:17, width:24, textAlign:'center' }}>{n.icon}</span>
            {n.label}
            {n.badge != null && (
              <span style={{ marginLeft:'auto', background:T.red, color:'white',
                borderRadius:20, padding:'1px 7px', fontSize:10, fontWeight:700 }}>{n.badge}</span>
            )}
          </div>
        );
      })}
    </div>
  );
}
