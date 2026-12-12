import { useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router";
import { AUTH_EVENT, getSession, serverRequiresSignIn } from "../lib/auth";

/**
 * Lets signed-in government users into the map app. Without a session the user is sent to /login
 * (and comes back here after signing in). A development server with no account configured lets everyone in.
 */
export default function RequireAuth({ children }) {
  const location = useLocation();
  const [state, setState] = useState(() => (getSession() ? "ok" : "checking"));

  useEffect(() => {
    if (state !== "checking") return undefined;
    let alive = true;
    serverRequiresSignIn().then((required) => {
      if (alive) setState(required === false ? "ok" : "signin");
    });
    return () => {
      alive = false;
    };
  }, [state]);

  // The server refused the session (expired, or the account changed): back to the sign-in page.
  useEffect(() => {
    const onRefused = () => setState("signin");
    window.addEventListener(AUTH_EVENT, onRefused);
    return () => window.removeEventListener(AUTH_EVENT, onRefused);
  }, []);

  if (state === "signin") {
    const next = `${location.pathname}${location.search}`;
    return <Navigate to={`/login?next=${encodeURIComponent(next)}`} replace />;
  }
  if (state === "checking") {
    return (
      <div className="grid min-h-screen place-items-center" role="status" aria-label="Loading">
        <span className="h-8 w-8 animate-spin rounded-full border-4 border-track border-t-secondary" />
      </div>
    );
  }
  return children;
}
