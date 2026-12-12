import { useState, useCallback } from "react";

const STORAGE_KEY = "ai-agent-session";

export type Session =
  | { kind: "user"; username: string; token: string }
  | { kind: "guest" };

function readSession(): Session | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Session;
    if (parsed.kind === "guest" || (parsed.kind === "user" && parsed.token)) {
      return parsed;
    }
  } catch {
    // ignore
  }
  return null;
}

export function useAuth() {
  const [session, setSession] = useState<Session | null>(readSession);

  const signIn = useCallback((next: Session) => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      // ignore
    }
    setSession(next);
  }, []);

  const signOut = useCallback(() => {
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
    setSession(null);
  }, []);

  return { session, signIn, signOut };
}
