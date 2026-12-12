import { createContext, useCallback, useContext, useEffect, useState, ReactNode } from "react";
import { api, contextStore, tokenStore } from "./api";

export type Role = "producer" | "coproducer" | "coordinator";
export interface Membership {
  amap_id: string;
  amap_name: string;
  roles: Role[];
}
export interface User {
  id: string;
  name: string;
  email: string;
  memberships: Membership[]; // every AMAP the user belongs to, with the roles held there
  role: Role; // role the user is acting in now
  amap_id: string; // AMAP the user is acting in now
}

interface AuthState {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  switchContext: (amap_id: string, role: Role) => Promise<void>;
}

const Ctx = createContext<AuthState>(null!);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(!!tokenStore.get());

  useEffect(() => {
    if (!tokenStore.get()) return;
    api<User>("/auth/me")
      .then(setUser)
      .catch(() => {
        // Stale token, or a saved context the user no longer holds.
        tokenStore.clear();
        contextStore.clear();
      })
      .finally(() => setLoading(false));
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    contextStore.clear();
    const res = await api<{ access_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    tokenStore.set(res.access_token);
    if (res.user.amap_id) contextStore.set({ amap_id: res.user.amap_id, role: res.user.role });
    setUser(res.user);
  }, []);

  const logout = useCallback(() => {
    tokenStore.clear();
    contextStore.clear();
    setUser(null);
  }, []);

  const switchContext = useCallback(async (amap_id: string, role: Role) => {
    contextStore.set({ amap_id, role });
    setUser(await api<User>("/auth/me"));
  }, []);

  return (
    <Ctx.Provider value={{ user, loading, login, logout, switchContext }}>{children}</Ctx.Provider>
  );
}
