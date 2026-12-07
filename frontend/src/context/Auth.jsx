import { createContext, useContext, useEffect, useState } from 'react';
import { authApi } from '../api';
import { clearAnalysis } from '../api/analysisJob';
import { tokenStore } from '../api/tokenStore';

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(tokenStore.get()));

  const clear = () => {
    tokenStore.clear();
    clearAnalysis();
    setUser(null);
  };

  useEffect(() => {
    window.addEventListener('cxr:signed-out', clear);
    if (tokenStore.get()) authApi.me().then(setUser).catch(clear).finally(() => setLoading(false));
    return () => window.removeEventListener('cxr:signed-out', clear);
  }, []);

  const start = (session) => {
    tokenStore.set(session.access_token);
    setUser(session.user);
  };

  const value = {
    user,
    loading,
    clear,
    start,
    setUser,
    login: async (body) => start(await authApi.login(body)),
    register: async (body) => start(await authApi.register(body)),
    logout: async () => {
      await authApi.logout().catch(() => {});
      clear();
    },
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
