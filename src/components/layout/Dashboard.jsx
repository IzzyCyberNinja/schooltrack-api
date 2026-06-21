import { useState, lazy, Suspense } from 'react';
import { T } from '../../tokens.js';
import { NAV_CONFIGS } from '../../config/nav.js';
import Topbar from './Topbar.jsx';
import Sidebar from './Sidebar.jsx';
import { LoadingState } from '../ui/index.jsx';
import { useAuth } from '../../context/AuthContext.jsx';
import PAGE_COMPONENTS from '../../config/pages.jsx';

export default function Dashboard({ onLogout }) {
  const { user } = useAuth();
  const role = user?.role ?? 'student';
  const cfg  = NAV_CONFIGS[role];
  const firstPage = cfg.nav.find(n => n.id);
  const [activePage, setActivePage] = useState(firstPage?.id);

  const PageComp = activePage ? PAGE_COMPONENTS[activePage] : null;

  return (
    <div style={{ display:'flex', flexDirection:'column', minHeight:'100vh',
      fontFamily:"'Plus Jakarta Sans',sans-serif" }}>
      <Topbar cfg={cfg} onLogout={onLogout} onNotifClick={() => setActivePage(`${role[0]}-notifs`)} />
      <div style={{ display:'flex', flex:1 }}>
        <Sidebar nav={cfg.nav} activePage={activePage} onNavigate={setActivePage} />
        <div style={{ flex:1, padding:28, overflowY:'auto', background:T.g50, minHeight:'calc(100vh - 64px)' }}>
          <Suspense fallback={<LoadingState />}>
            {PageComp
              ? <PageComp />
              : <div style={{ color:T.g500 }}>Page not found.</div>}
          </Suspense>
        </div>
      </div>
    </div>
  );
}
