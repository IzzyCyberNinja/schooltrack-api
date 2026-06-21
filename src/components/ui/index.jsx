import { useState, useRef } from 'react';
import { T } from '../../tokens.js';
import { api } from '../../services/api.js';

// ── Helpers ───────────────────────────────────────────────────────────────────
export const riskVariant   = r => r === 'high' ? 'red' : r === 'medium' ? 'amber' : 'green';
export const gradeVariant  = g => g === 'A' ? 'green' : g === 'B' ? 'teal' : g === 'C' ? 'blue' : g === 'D' ? 'amber' : 'red';
export const actionVariant = a => ({ CREATE:'green', UPLOAD:'blue', PREDICT:'purple', UPDATE:'amber', DELETE:'red' }[a] || 'gray');

// ── Badge ─────────────────────────────────────────────────────────────────────
export const Badge = ({ variant, children }) => {
  const map = {
    green:  { bg:'rgba(5,150,105,0.1)',   color:T.green  },
    red:    { bg:'rgba(220,38,38,0.08)',  color:T.red    },
    amber:  { bg:'rgba(217,119,6,0.1)',   color:T.amber  },
    blue:   { bg:'rgba(19,70,163,0.08)',  color:T.blue   },
    purple: { bg:'rgba(124,58,237,0.08)', color:T.purple },
    teal:   { bg:'rgba(13,148,136,0.1)',  color:T.teal   },
    gray:   { bg:T.g100,                  color:T.g600   },
  };
  const v = map[variant] || map.gray;
  return (
    <span style={{ display:'inline-flex', alignItems:'center', padding:'3px 10px',
      borderRadius:20, fontSize:11, fontWeight:700, background:v.bg, color:v.color }}>
      {children}
    </span>
  );
};

// ── Card ──────────────────────────────────────────────────────────────────────
export const Card = ({ children, style }) => (
  <div style={{ background:'white', borderRadius:14, padding:24,
    boxShadow:'0 4px 24px rgba(10,22,40,0.08)', border:`1px solid ${T.g100}`, ...style }}>
    {children}
  </div>
);

export const CardTitle = ({ children }) => (
  <h3 style={{ fontSize:15, fontWeight:700, color:T.navy, marginBottom:16 }}>{children}</h3>
);

// ── StatCard ──────────────────────────────────────────────────────────────────
export const StatCard = ({ icon, label, value, delta, deltaUp, bg }) => (
  <div style={{ background:'white', borderRadius:14, padding:22,
    boxShadow:'0 4px 24px rgba(10,22,40,0.08)', border:`1px solid ${T.g100}`,
    display:'flex', flexDirection:'column', gap:12, cursor:'default',
    transition:'transform 0.2s, box-shadow 0.2s' }}
    onMouseEnter={e=>{ e.currentTarget.style.transform='translateY(-2px)'; e.currentTarget.style.boxShadow='0 8px 40px rgba(10,22,40,0.14)'; }}
    onMouseLeave={e=>{ e.currentTarget.style.transform=''; e.currentTarget.style.boxShadow='0 4px 24px rgba(10,22,40,0.08)'; }}>
    <div style={{ width:44, height:44, borderRadius:12, background:bg,
      display:'flex', alignItems:'center', justifyContent:'center', fontSize:20 }}>{icon}</div>
    <div>
      <div style={{ fontSize:28, fontWeight:800, color:T.navy, lineHeight:1 }}>{value ?? '—'}</div>
      <div style={{ fontSize:12, color:T.g500, fontWeight:500, marginTop:3 }}>{label}</div>
      {delta && <div style={{ fontSize:12, fontWeight:600, color: deltaUp ? T.green : T.g500, marginTop:2 }}>{delta}</div>}
    </div>
  </div>
);

// ── Btn ───────────────────────────────────────────────────────────────────────
export const Btn = ({ children, variant='primary', size='md', onClick, style, disabled }) => {
  const variants = {
    primary:   { background:T.blue,  color:'white', border:'none', boxShadow:'0 2px 10px rgba(19,70,163,0.25)' },
    secondary: { background:'white', color:T.g700,  border:`1.5px solid ${T.g200}` },
    teal:      { background:T.teal,  color:'white', border:'none' },
    danger:    { background:T.red,   color:'white', border:'none' },
  };
  const sizes = { md:{ padding:'9px 20px', fontSize:13 }, sm:{ padding:'6px 14px', fontSize:12 } };
  const v = variants[variant];
  const s = sizes[size];
  return (
    <button onClick={onClick} disabled={disabled}
      style={{ ...v, ...s, borderRadius:9, fontWeight:700, cursor: disabled ? 'not-allowed' : 'pointer',
        opacity: disabled ? 0.6 : 1, display:'inline-flex', alignItems:'center', gap:7,
        fontFamily:"'Plus Jakarta Sans',sans-serif", transition:'all 0.2s', ...style }}
      onMouseEnter={e=>{ if(!disabled && variant==='primary'){ e.currentTarget.style.background=T.blueLt; e.currentTarget.style.transform='translateY(-1px)'; }}}
      onMouseLeave={e=>{ if(!disabled && variant==='primary'){ e.currentTarget.style.background=T.blue; e.currentTarget.style.transform=''; }}}>
      {children}
    </button>
  );
};

// ── BarChart ──────────────────────────────────────────────────────────────────
export const BarChart = ({ values, labels, colors }) => {
  const max = Math.max(...values, 1);
  return (
    <div style={{ height:180, background:'linear-gradient(180deg,rgba(19,70,163,0.04),transparent)',
      borderRadius:10, display:'flex', alignItems:'flex-end', padding:12, gap:6 }}>
      {values.map((v, i) => (
        <div key={i} style={{ flex:1, display:'flex', flexDirection:'column', alignItems:'center', gap:4, height:'100%' }}>
          <div style={{ flex:1, display:'flex', alignItems:'flex-end', width:'100%' }}>
            <div style={{ height:`${Math.max(Math.round(v/max*100), 8)}%`, background:colors[i % colors.length],
              width:'100%', borderRadius:'4px 4px 0 0', position:'relative', minHeight:12 }}>
              <div style={{ position:'absolute', top:-18, left:'50%', transform:'translateX(-50%)',
                fontSize:9, fontWeight:700, color:T.g600, whiteSpace:'nowrap' }}>{v}</div>
            </div>
          </div>
          <div style={{ fontSize:9, color:T.g400, textAlign:'center' }}>{labels[i]}</div>
        </div>
      ))}
    </div>
  );
};

// ── ProgressRow ───────────────────────────────────────────────────────────────
export const ProgressRow = ({ label, pct, color }) => (
  <div style={{ marginBottom:10 }}>
    <div style={{ display:'flex', justifyContent:'space-between', fontSize:12, marginBottom:4 }}>
      <span style={{ color:T.g600, fontWeight:500 }}>{label}</span>
      <span style={{ fontWeight:700, color:T.g700 }}>{pct}</span>
    </div>
    <div style={{ height:6, background:T.g100, borderRadius:3, overflow:'hidden' }}>
      <div style={{ height:'100%', width:pct, background:color, borderRadius:3, transition:'width 0.6s' }} />
    </div>
  </div>
);

// ── DataTable ─────────────────────────────────────────────────────────────────
export const DataTable = ({ columns, children }) => (
  <div style={{ overflowX:'auto' }}>
    <table style={{ width:'100%', borderCollapse:'collapse', fontSize:13 }}>
      <thead>
        <tr>{columns.map((c, i) => (
          <th key={i} style={{ padding:'10px 14px', textAlign:'left', fontSize:11, fontWeight:700,
            color:T.g500, textTransform:'uppercase', letterSpacing:'0.5px',
            borderBottom:`2px solid ${T.g100}`, background:T.g50, whiteSpace:'nowrap' }}>{c}</th>
        ))}</tr>
      </thead>
      <tbody>{children}</tbody>
    </table>
  </div>
);

export const TR = ({ children, onClick }) => (
  <tr onClick={onClick} style={{ cursor: onClick ? 'pointer' : 'default' }}
    onMouseEnter={e=>{ e.currentTarget.querySelectorAll('td').forEach(td=>td.style.background='rgba(19,70,163,0.02)'); }}
    onMouseLeave={e=>{ e.currentTarget.querySelectorAll('td').forEach(td=>td.style.background=''); }}>
    {children}
  </tr>
);

export const TD = ({ children, style }) => (
  <td style={{ padding:'12px 14px', borderBottom:`1px solid ${T.g100}`, color:T.g700, ...style }}>{children}</td>
);

// ── NotifItem ─────────────────────────────────────────────────────────────────
export const NotifItem = ({ level, msg, time, onDismiss }) => {
  const colors = { high:T.red, medium:T.amber, info:T.blue };
  return (
    <div style={{ display:'flex', gap:14, padding:'14px 0', borderBottom:`1px solid ${T.g100}` }}>
      <div style={{ width:10, height:10, borderRadius:'50%', background:colors[level] || T.g400, marginTop:5, flexShrink:0 }} />
      <div style={{ flex:1 }}>
        <p style={{ fontSize:13, color:T.g700 }}>{msg}</p>
        <small style={{ fontSize:11, color:T.g400 }}>{time}</small>
      </div>
      {onDismiss && <Btn variant="secondary" size="sm" onClick={onDismiss}>Mark Read</Btn>}
    </div>
  );
};

// ── RecommendationList ────────────────────────────────────────────────────────
/**
 * Parses a numbered/plain recommendation string into styled bullet-point items.
 * Handles formats: "1. text", "1) text", "- text", "• text", or bare lines.
 */
export const RecommendationList = ({ text }) => {
  if (!text) return null;

  const lines = text
    .split('\n')
    .map(l => l.trim())
    .filter(Boolean)
    // strip leading numbering: "1." "1)" "•" "-"
    .map(l => l.replace(/^(\d+[.)]\s*|[-•]\s*)/, '').trim())
    .filter(Boolean);

  if (!lines.length) return null;

  return (
    <ul style={{ margin:0, padding:0, listStyle:'none', display:'flex', flexDirection:'column', gap:10 }}>
      {lines.map((item, i) => {
        // Split on the first colon or em-dash to highlight a bold lead phrase
        const colonIdx  = item.indexOf(':');
        const dashIdx   = item.indexOf(' — ');
        const splitIdx  = colonIdx > 0 && colonIdx < 40 ? colonIdx
                        : dashIdx  > 0 && dashIdx  < 40 ? dashIdx
                        : -1;

        const lead = splitIdx > 0 ? item.slice(0, splitIdx) : null;
        const rest = splitIdx > 0 ? item.slice(splitIdx + (item[splitIdx] === ':' ? 1 : 3)) : item;

        return (
          <li key={i} style={{ display:'flex', gap:12, alignItems:'flex-start' }}>
            {/* bullet dot */}
            <div style={{ width:22, height:22, borderRadius:'50%', flexShrink:0, marginTop:1,
              background:'rgba(124,58,237,0.12)', display:'flex', alignItems:'center',
              justifyContent:'center', fontSize:11, fontWeight:800, color:T.purple }}>
              {i + 1}
            </div>
            <span style={{ fontSize:13.5, color:T.g700, lineHeight:1.65 }}>
              {lead && (
                <strong style={{ color:T.navy, fontWeight:700 }}>{lead}:</strong>
              )}{' '}
              {rest.trim()}
            </span>
          </li>
        );
      })}
    </ul>
  );
};

// ── AICard ────────────────────────────────────────────────────────────────────
export const AICard = ({ children, actions }) => (
  <div style={{ background:'linear-gradient(135deg,rgba(124,58,237,0.06),rgba(19,70,163,0.04))',
    border:'1px solid rgba(124,58,237,0.15)', borderRadius:14, padding:20 }}>
    <div style={{ display:'inline-flex', alignItems:'center', gap:6, background:T.purple,
      color:'white', borderRadius:6, padding:'3px 10px', fontSize:11, fontWeight:700, marginBottom:12 }}>
      ✨ ScholarTrack AI Recommendation
    </div>
    <div style={{ fontSize:13.5, color:T.g700, lineHeight:1.7 }}>{children}</div>
    {actions && <div style={{ marginTop:14, display:'flex', gap:10 }}>{actions}</div>}
  </div>
);

// ── ToggleRow ─────────────────────────────────────────────────────────────────
export const ToggleRow = ({ label, desc, on, onChange }) => (
  <div style={{ display:'flex', alignItems:'center', justifyContent:'space-between',
    padding:'12px 0', borderBottom:`1px solid ${T.g100}` }}>
    <div>
      <div style={{ fontSize:13, fontWeight:600, color:T.g800 }}>{label}</div>
      <div style={{ fontSize:12, color:T.g500 }}>{desc}</div>
    </div>
    <div onClick={onChange} style={{ width:44, height:24, background: on ? T.blue : T.g200,
      borderRadius:12, position:'relative', cursor:'pointer', transition:'background 0.2s' }}>
      <div style={{ width:18, height:18, background:'white', borderRadius:'50%',
        position:'absolute', top:3, transition:'all 0.2s',
        [on ? 'right' : 'left']: 3, boxShadow:'0 1px 4px rgba(0,0,0,0.2)' }} />
    </div>
  </div>
);

// ── Layout helpers ────────────────────────────────────────────────────────────
export const PageHeader = ({ title, subtitle }) => (
  <div style={{ marginBottom:24 }}>
    <h2 style={{ fontSize:22, fontWeight:800, color:T.navy, marginBottom:3 }}>{title}</h2>
    {subtitle && <p style={{ fontSize:13, color:T.g500 }}>{subtitle}</p>}
  </div>
);

export const StatGrid = ({ children }) => (
  <div style={{ display:'grid', gap:16, gridTemplateColumns:'repeat(auto-fit,minmax(190px,1fr))', marginBottom:24 }}>
    {children}
  </div>
);

export const Grid2 = ({ children }) => (
  <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:18, marginBottom:20 }}>
    {children}
  </div>
);

export const Grid3 = ({ children }) => (
  <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:18, marginBottom:20 }}>
    {children}
  </div>
);

// ── Form controls ─────────────────────────────────────────────────────────────
export const FormField = ({ label, children }) => (
  <div style={{ display:'flex', flexDirection:'column', gap:5, flex:1 }}>
    <label style={{ fontSize:11, fontWeight:700, color:T.g500, textTransform:'uppercase', letterSpacing:'0.5px' }}>{label}</label>
    {children}
  </div>
);

export const Input = ({ value, onChange, placeholder, type='text', style, disabled }) => (
  <input type={type} value={value} onChange={onChange} placeholder={placeholder} disabled={disabled}
    style={{ padding:'9px 12px', border:`1.5px solid ${T.g200}`, borderRadius:8, fontSize:13,
      fontFamily:"'Plus Jakarta Sans',sans-serif", outline:'none', transition:'border 0.2s',
      background: disabled ? T.g50 : 'white', color:T.g800, ...style }}
    onFocus={e=>{ if(!disabled) e.target.style.borderColor=T.blue; }}
    onBlur={e=>{ e.target.style.borderColor=T.g200; }} />
);

export const Select = ({ value, onChange, children, style, disabled }) => (
  <select value={value} onChange={onChange} disabled={disabled}
    style={{ padding:'9px 12px', border:`1.5px solid ${T.g200}`, borderRadius:8, fontSize:13,
      fontFamily:"'Plus Jakarta Sans',sans-serif", outline:'none',
      background: disabled ? T.g50 : 'white', color:T.g800, cursor:'pointer', ...style }}
    onFocus={e=>{ if(!disabled) e.target.style.borderColor=T.blue; }}
    onBlur={e=>{ e.target.style.borderColor=T.g200; }}>
    {children}
  </select>
);

export const Tabs = ({ tabs, active, onChange }) => (
  <div style={{ display:'flex', gap:4, background:T.g100, borderRadius:10, padding:4,
    marginBottom:20, width:'fit-content' }}>
    {tabs.map(tab => (
      <button key={tab} onClick={() => onChange(tab)}
        style={{ padding:'8px 20px', borderRadius:8, fontSize:13, fontWeight:600,
          color: active===tab ? T.navy : T.g500,
          background: active===tab ? 'white' : 'transparent',
          boxShadow: active===tab ? '0 1px 8px rgba(0,0,0,0.08)' : 'none',
          border:'none', cursor:'pointer', transition:'all 0.2s',
          fontFamily:"'Plus Jakarta Sans',sans-serif" }}>
        {tab}
      </button>
    ))}
  </div>
);

// ── Specialised rows ──────────────────────────────────────────────────────────
export const WeakAreaRow = ({ label, desc, risk }) => {
  const icons = { high:'🔴', medium:'🟡', low:'🟢' };
  const variants = { high:'red', medium:'amber', low:'green' };
  return (
    <div style={{ display:'flex', alignItems:'center', gap:12, padding:'12px 0', borderBottom:`1px solid ${T.g100}` }}>
      <span style={{ fontSize:18 }}>{icons[risk]}</span>
      <div style={{ flex:1 }}>
        <div style={{ fontSize:13, fontWeight:700, color:T.g800 }}>{label}</div>
        <div style={{ fontSize:12, color:T.g500 }}>{desc}</div>
      </div>
      <Badge variant={variants[risk]}>{risk.toUpperCase()}</Badge>
    </div>
  );
};

export const AlertCard = ({ name, matric, weaknesses, risk, action, onNotify, onViewProfile }) => {
  const riskLower = (risk || '').toLowerCase();
  const weakStr   = Array.isArray(weaknesses) ? weaknesses.join(', ') : (weaknesses || '—');
  return (
  <div style={{ border:`1.5px solid rgba(220,38,38,0.15)`, borderRadius:12, padding:18, marginBottom:14, background:'rgba(220,38,38,0.02)' }}>
    <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:10 }}>
      <div>
        <div style={{ fontWeight:700, color:T.navy, fontSize:15 }}>
          {name} <span style={{ fontSize:12, color:T.g400, fontFamily:'monospace' }}>{matric}</span>
        </div>
        <div style={{ fontSize:12, color:T.g500, marginTop:3 }}>Weak areas: {weakStr}</div>
      </div>
      <Badge variant={riskLower === 'high' ? 'red' : 'amber'}>{risk}</Badge>
    </div>
    <div style={{ fontSize:12.5, color:T.g700, lineHeight:1.6, marginBottom:12 }}>📋 Recommended action: {action}</div>
    <div style={{ display:'flex', gap:8 }}>
      <Btn variant="teal" size="sm" onClick={onNotify}>📬 Send Notification</Btn>
      <Btn variant="secondary" size="sm" onClick={onViewProfile}>👤 View Profile</Btn>
    </div>
  </div>
  );
};

export const ActivityRow = ({ icon, text, time }) => (
  <div style={{ display:'flex', gap:10, alignItems:'center', padding:'10px 0', borderBottom:`1px solid ${T.g100}` }}>
    <span style={{ fontSize:18 }}>{icon}</span>
    <div style={{ flex:1, fontSize:13, color:T.g700 }}>{text}</div>
    <span style={{ fontSize:11, color:T.g400, whiteSpace:'nowrap' }}>{time}</span>
  </div>
);

// Template CSV content keyed by upload type
const TEMPLATE_CONTENT = {
  students: [
    'first_name,last_name,email,password,matric_number,department_code,level,gender,session_admitted',
    'Israel,Bamidele,israel@bowen.edu.ng,Student@123,CSC/22/0010,CSC,300,Male,2022/2023',
    'Fatima,Yusuf,fatima@bowen.edu.ng,Student@123,MAT/21/0005,MAT,400,Female,2021/2022',
  ].join('\r\n'),
  results: [
    'matric_number,course_code,type,score,session',
    'CSC/22/0010,CSC301,CA,25,2024/2025',
    'CSC/22/0010,CSC301,exam,55,2024/2025',
    'CSC/22/0010,CSC302,CA,22,2024/2025',
    'CSC/22/0010,CSC302,exam,43,2024/2025',
  ].join('\r\n'),
  registrations: [
    'matric_number,course_code,session,semester',
    'CSC/22/0010,CSC301,2024/2025,first',
    'CSC/22/0010,CSC302,2024/2025,first',
    'CSC/22/0010,GES301,2024/2025,first',
  ].join('\r\n'),
};

function downloadCsvTemplate(type, filename) {
  const csv  = TEMPLATE_CONTENT[type] ?? '';
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

// ── UploadCard — functional file upload ───────────────────────────────────────
export const UploadCard = ({ icon, title, desc, type, template, onUploadSuccess }) => {
  const [file, setFile]       = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError]     = useState(null);
  const [success, setSuccess] = useState(false);
  const fileRef = useRef(null);

  const handleFile = f => {
    if (f && (f.type === 'text/csv' || f.name.endsWith('.csv'))) {
      setFile(f); setError(null); setSuccess(false);
    } else {
      setError('Please select a valid CSV file.');
    }
  };

  const handleDrop = e => { e.preventDefault(); handleFile(e.dataTransfer.files[0]); };

  const handleUpload = async () => {
    if (!file || uploading) return;
    setUploading(true); setError(null);
    try {
      const fd = new FormData();
      fd.append('file', file);
      await api.uploads.uploadFile(type, fd);
      setFile(null); setSuccess(true);
      onUploadSuccess?.();
    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <Card>
      <div style={{ fontSize:32, marginBottom:12 }}>{icon}</div>
      <h3 style={{ fontSize:15, fontWeight:700, color:T.navy, marginBottom:6 }}>{title}</h3>
      <p style={{ fontSize:12, color:T.g500, marginBottom:16 }}>{desc}</p>
      <input ref={fileRef} type="file" accept=".csv" style={{ display:'none' }}
        onChange={e => handleFile(e.target.files[0])} />
      <div onDrop={handleDrop} onDragOver={e => e.preventDefault()}
        onClick={() => fileRef.current?.click()}
        style={{ border:`2px dashed ${file ? T.green : T.g300}`, borderRadius:14, padding:36,
          textAlign:'center', cursor:'pointer', transition:'all 0.2s',
          background: file ? 'rgba(5,150,105,0.04)' : '' }}
        onMouseEnter={e=>{ if(!file){ e.currentTarget.style.borderColor=T.blue; e.currentTarget.style.background='rgba(19,70,163,0.02)'; }}}
        onMouseLeave={e=>{ if(!file){ e.currentTarget.style.borderColor=T.g300; e.currentTarget.style.background=''; }}}>
        {file ? (
          <>
            <div style={{ fontSize:14, fontWeight:700, color:T.green, marginBottom:4 }}>✓ {file.name}</div>
            <div style={{ fontSize:12, color:T.g400 }}>{(file.size / 1024).toFixed(1)} KB — ready to upload</div>
          </>
        ) : (
          <>
            <div style={{ fontSize:15, fontWeight:700, color:T.g700, marginBottom:6 }}>Drop CSV here</div>
            <div style={{ fontSize:13, color:T.g400 }}>or click to browse</div>
          </>
        )}
      </div>
      {error   && <p style={{ fontSize:12, color:T.red,   marginTop:8 }}>⚠ {error}</p>}
      {success && <p style={{ fontSize:12, color:T.green, marginTop:8 }}>✓ File uploaded and processing started.</p>}
      <div style={{ marginTop:12, display:'flex', gap:8 }}>
        <Btn size="sm" onClick={handleUpload} disabled={!file || uploading}>
          {uploading ? '⏳ Uploading…' : '📤 Upload'}
        </Btn>
        <Btn variant="secondary" size="sm"
          onClick={() => downloadCsvTemplate(type, template)}>
          ⬇ Template
        </Btn>
      </div>
    </Card>
  );
};

// ── Loading / Empty / Error states ────────────────────────────────────────────
export const LoadingState = ({ message = 'Loading…' }) => (
  <div style={{ textAlign:'center', padding:'48px 0', color:T.g400, fontSize:14 }}>{message}</div>
);

export const ErrorState = ({ message, onRetry }) => (
  <div style={{ textAlign:'center', padding:'48px 0' }}>
    <div style={{ color:T.red, marginBottom:12, fontSize:14 }}>⚠ {message}</div>
    {onRetry && <Btn variant="secondary" size="sm" onClick={onRetry}>Retry</Btn>}
  </div>
);

export const EmptyState = ({ message = 'No data available.', sub }) => (
  <div style={{ textAlign:'center', padding:'40px 0', color:T.g400 }}>
    <div style={{ fontSize:32, marginBottom:12 }}>📭</div>
    <div style={{ fontSize:14, fontWeight:600, color:T.g600, marginBottom:4 }}>{message}</div>
    {sub && <div style={{ fontSize:13 }}>{sub}</div>}
  </div>
);

// ── Pagination ────────────────────────────────────────────────────────────────
export const Pagination = ({ page, pages, total, pageSize, onChange }) => {
  if (!pages || pages <= 1) return null;

  const start = (page - 1) * pageSize + 1;
  const end   = Math.min(page * pageSize, total);

  // Build page number list with ellipsis
  const nums = [];
  for (let i = 1; i <= pages; i++) {
    if (i === 1 || i === pages || (i >= page - 1 && i <= page + 1)) {
      nums.push(i);
    } else if (nums[nums.length - 1] !== '…') {
      nums.push('…');
    }
  }

  const btnBase = {
    border: `1.5px solid ${T.g200}`, borderRadius: 8,
    padding: '6px 12px', fontSize: 13, fontWeight: 600,
    cursor: 'pointer', fontFamily: "'Plus Jakarta Sans',sans-serif",
    transition: 'all 0.15s',
  };

  return (
    <div style={{ display:'flex', alignItems:'center', justifyContent:'space-between',
      marginTop:16, paddingTop:14, borderTop:`1px solid ${T.g100}`, flexWrap:'wrap', gap:10 }}>

      <span style={{ fontSize:12, color:T.g500 }}>
        Showing <strong>{start}–{end}</strong> of <strong>{total}</strong>
      </span>

      <div style={{ display:'flex', gap:6, alignItems:'center' }}>
        <button
          style={{ ...btnBase, background: page === 1 ? T.g100 : 'white',
            color: page === 1 ? T.g400 : T.g700, cursor: page === 1 ? 'not-allowed' : 'pointer' }}
          disabled={page === 1}
          onClick={() => onChange(page - 1)}>
          ← Prev
        </button>

        {nums.map((n, i) =>
          n === '…'
            ? <span key={i} style={{ fontSize:13, color:T.g400, padding:'0 4px' }}>…</span>
            : <button key={n}
                onClick={() => onChange(n)}
                style={{ ...btnBase, minWidth:34, textAlign:'center',
                  background: n === page ? T.blue  : 'white',
                  color:      n === page ? 'white' : T.g700,
                  border:     n === page ? `1.5px solid ${T.blue}` : `1.5px solid ${T.g200}`,
                }}>
                {n}
              </button>
        )}

        <button
          style={{ ...btnBase, background: page === pages ? T.g100 : 'white',
            color: page === pages ? T.g400 : T.g700, cursor: page === pages ? 'not-allowed' : 'pointer' }}
          disabled={page === pages}
          onClick={() => onChange(page + 1)}>
          Next →
        </button>
      </div>
    </div>
  );
};
