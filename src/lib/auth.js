/**
 * Government sign-in (client side). The account and the password check live on the MAWRED server
 * (backend/.env); the browser only keeps the signed session token the server returns, for 12 hours.
 */
import { API_BASE } from "../services/api";

const KEY = "mawred.session.v1";
/** Fired when the server refuses the session (expired or signed out elsewhere). */
export const AUTH_EVENT = "mawred:signed-out";

export class AuthError extends Error {
  constructor(reason = "unauthorized") {
    super("sign-in required");
    this.name = "AuthError";
    this.reason = reason;
  }
}

export function getSession() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || "null");
    if (s?.token && s.expiresAt * 1000 > Date.now()) return s;
  } catch {
    /* ignore */
  }
  return null;
}

export function clearSession() {
  try {
    localStorage.removeItem(KEY);
  } catch {
    /* ignore */
  }
}

/** Authorization header for the MAWRED server, when signed in. */
export function authHeaders() {
  const s = getSession();
  return s ? { Authorization: `Bearer ${s.token}` } : {};
}

/** Called when the server answers 401: forget the session and let the app send the user to the sign-in page. */
export function sessionRefused() {
  clearSession();
  window.dispatchEvent(new Event(AUTH_EVENT));
}

/** Signs in. Throws AuthError with reason "wrong" | "locked" | "unavailable". */
export async function signIn(email, password) {
  let res;
  try {
    res = await fetch(`${API_BASE}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ email, password }),
    });
  } catch {
    throw new AuthError("unavailable");
  }
  if (res.status === 401) throw new AuthError("wrong");
  if (res.status === 429) throw new AuthError("locked");
  if (!res.ok) throw new AuthError("unavailable");
  const data = await res.json();
  localStorage.setItem(KEY, JSON.stringify({ token: data.token, email: data.email, expiresAt: data.expiresAt }));
  return data;
}

export function signOut() {
  clearSession();
}

/**
 * Does this server require sign-in? true / false, or null when the server cannot be reached.
 * (A development server without an account configured lets everyone in.)
 */
export async function serverRequiresSignIn() {
  try {
    const res = await fetch(`${API_BASE}/health`, { headers: { Accept: "application/json" } });
    if (!res.ok) return null;
    return Boolean((await res.json()).auth);
  } catch {
    return null;
  }
}
