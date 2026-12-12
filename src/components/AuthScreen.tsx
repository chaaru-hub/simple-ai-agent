import { useState, type FormEvent } from "react";
import { Loader2, Sparkles, Eye, EyeOff } from "lucide-react";
import { cn } from "../utils/cn";
import { login, register } from "../api/auth";
import type { Session } from "../hooks/useAuth";

interface AuthScreenProps {
  onAuthenticated: (session: Session) => void;
}

type Mode = "login" | "register";

const inputClass = cn(
  "w-full rounded-lg border border-border bg-background px-3 py-2.5 text-sm text-foreground",
  "placeholder:text-muted-foreground/60",
  "transition-colors duration-150",
  "focus:outline-none focus:border-primary/60 focus:ring-2 focus:ring-primary/20",
);

export default function AuthScreen({ onAuthenticated }: AuthScreenProps) {
  const [mode, setMode] = useState<Mode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const isLogin = mode === "login";

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    const user = email.trim();
    if (!user || !password) {
      setError("Enter your email and password.");
      return;
    }
    if (!isLogin && password.length < 6) {
      setError("Password must be at least 6 characters.");
      return;
    }
    setSubmitting(true);
    try {
      const result = isLogin
        ? await login(user, password)
        : await register(user, password);
      onAuthenticated({
        kind: "user",
        username: result.username,
        token: result.access_token,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  };

  const switchMode = (next: Mode) => {
    setMode(next);
    setError(null);
    setNotice(null);
  };

  return (
    <div className="flex min-h-screen w-full items-center justify-center bg-background px-4 py-10">
      <div className="rise-in w-full max-w-sm">
        {/* Brand */}
        <div className="mb-6 flex flex-col items-center text-center">
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-primary text-on-primary shadow-lg shadow-primary/25">
            <Sparkles className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {isLogin ? "Welcome back" : "Create your account"}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            {isLogin
              ? "Log in to continue to Simple AI Agent"
              : "Sign up to start using Simple AI Agent"}
          </p>
        </div>

        {/* Card */}
        <form
          onSubmit={handleSubmit}
          className="rounded-2xl border border-border bg-surface p-5 shadow-xl shadow-black/5"
          noValidate
        >
          <label className="block">
            <span className="mb-1.5 block text-xs font-semibold text-foreground">Email</span>
            <input
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className={inputClass}
            />
          </label>

          <label className="mt-4 block">
            <span className="mb-1.5 block text-xs font-semibold text-foreground">Password</span>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                autoComplete={isLogin ? "current-password" : "new-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={isLogin ? "Enter your password" : "At least 6 characters"}
                className={cn(inputClass, "pr-10")}
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                className="absolute inset-y-0 right-0 flex w-10 items-center justify-center text-muted-foreground hover:text-foreground cursor-pointer"
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
          </label>

          {isLogin && (
            <div className="mt-2 flex justify-end">
              <button
                type="button"
                onClick={() =>
                  setNotice("Password reset isn't available yet. Create a new account or continue as a guest.")
                }
                className="text-xs font-medium text-primary hover:underline cursor-pointer"
              >
                Forgot password?
              </button>
            </div>
          )}

          {(error || notice) && (
            <p
              className={cn(
                "mt-3 rounded-lg px-3 py-2 text-xs",
                error
                  ? "bg-destructive/10 text-destructive"
                  : "bg-muted text-muted-foreground",
              )}
              role={error ? "alert" : "status"}
            >
              {error ?? notice}
            </p>
          )}

          <button
            type="submit"
            disabled={submitting}
            className={cn(
              "mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-primary px-4 py-2.5",
              "text-sm font-semibold text-on-primary",
              "transition-all duration-150 hover:opacity-90 active:scale-[0.99]",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-surface",
              "disabled:opacity-60 cursor-pointer",
            )}
          >
            {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
            {isLogin ? "Log in" : "Create account"}
          </button>

          <button
            type="button"
            onClick={() => onAuthenticated({ kind: "guest" })}
            className={cn(
              "mt-2.5 w-full rounded-lg border border-border bg-transparent px-4 py-2.5",
              "text-sm font-semibold text-foreground",
              "transition-colors duration-150 hover:bg-muted",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer",
            )}
          >
            Continue as guest
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-muted-foreground">
          {isLogin ? "New here? " : "Already have an account? "}
          <button
            type="button"
            onClick={() => switchMode(isLogin ? "register" : "login")}
            className="font-semibold text-primary underline-offset-2 hover:underline cursor-pointer"
          >
            {isLogin ? "Create an account" : "Log in"}
          </button>
        </p>
      </div>
    </div>
  );
}
