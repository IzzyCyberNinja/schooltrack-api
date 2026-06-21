import { useCallback } from 'react';
import { useAuth } from './context/AuthContext.jsx';
import LoginScreen from './components/layout/LoginScreen.jsx';
import Dashboard   from './components/layout/Dashboard.jsx';

export default function App() {
  const { isAuthenticated, logout, initializing } = useAuth();

  const handleLogin  = useCallback(() => {}, []);
  const handleLogout = useCallback(() => logout(), [logout]);

  if (initializing) {
    return (
      <div style={{ minHeight:'100vh', display:'flex', alignItems:'center', justifyContent:'center',
        background:'linear-gradient(135deg,#0A1628,#1A2D50)', color:'rgba(255,255,255,0.5)', fontSize:14 }}>
        Loading ScholarTrack AI…
      </div>
    );
  }

  return isAuthenticated
    ? <Dashboard onLogout={handleLogout} />
    : <LoginScreen onLogin={handleLogin} />;
}
