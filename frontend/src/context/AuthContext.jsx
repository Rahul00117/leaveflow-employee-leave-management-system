import { createContext, useContext, useEffect, useMemo, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("leaveflow_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/api/auth/me")
      .then((res) => setUser(res.data.user))
      .catch(() => {
        localStorage.removeItem("leaveflow_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const onUnauthorized = () => {
      setUser(null);
      setLoading(false);
    };
    window.addEventListener("leaveflow:unauthorized", onUnauthorized);
    return () => window.removeEventListener("leaveflow:unauthorized", onUnauthorized);
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      setUser,
      async login(credentials) {
        const res = await api.post("/api/auth/login", credentials);
        localStorage.setItem("leaveflow_token", res.data.access_token);
        setUser(res.data.user);
        return res.data.user;
      },
      logout() {
        localStorage.removeItem("leaveflow_token");
        setUser(null);
      },
      async refreshUser() {
        const res = await api.get("/api/auth/me");
        setUser(res.data.user);
        return res.data.user;
      },
    }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
