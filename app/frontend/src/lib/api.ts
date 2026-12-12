// Thin fetch wrapper. Every story calls the backend through this, so the token
// handling lives in one place.
const TOKEN_KEY = "amaply.token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t: string) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

// Active context: which AMAP and which role the user is acting in (SRS FR-02, FR-03).
// Sent on every request as X-Amap-Id / X-Role; the backend checks it against the
// user's memberships and exposes it to the stories as user.amap_id / user.role.
const CONTEXT_KEY = "amaply.context";
export interface ActiveContext { amap_id: string; role: string }

export const contextStore = {
  get: (): ActiveContext | null => {
    try { return JSON.parse(localStorage.getItem(CONTEXT_KEY) ?? "null"); } catch { return null; }
  },
  set: (c: ActiveContext) => localStorage.setItem(CONTEXT_KEY, JSON.stringify(c)),
  clear: () => localStorage.removeItem(CONTEXT_KEY),
};

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export async function api<T = unknown>(path: string, init: RequestInit = {}): Promise<T> {
  const token = tokenStore.get();
  const context = contextStore.get();
  const res = await fetch(`/api${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(context ? { "X-Amap-Id": context.amap_id, "X-Role": context.role } : {}),
      ...init.headers,
    },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail ?? res.statusText);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}
