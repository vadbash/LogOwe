import { useState, type FormEvent } from "react";
import { api } from "../api/client";
import type { User } from "../types";

interface AuthPageProps {
  initialError: string;
  onAuthenticated: (user: User) => void;
}

export function AuthPage({ initialError, onAuthenticated }: AuthPageProps) {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(initialError);
  const [submitting, setSubmitting] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const user = isRegistering
        ? await api.register(username, password)
        : await api.login(username, password);
      onAuthenticated(user);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not authenticate.");
    } finally {
      setSubmitting(false);
    }
  }

  function toggleMode() {
    setIsRegistering((current) => !current);
    setError("");
  }

  return (
    <main className="auth-page">
      <form className="card form-stack auth-card" onSubmit={submit}>
        <p className="eyebrow">{isRegistering ? "CREATE YOUR ACCOUNT" : "WELCOME BACK"}</p>
        <h1>{isRegistering ? "Create account" : "Log in"}</h1>
        <label>
          Username
          <input
            required
            minLength={3}
            maxLength={32}
            pattern="[A-Za-z0-9_]+"
            autoComplete="username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="Your username"
          />
          {isRegistering && (
            <small className="muted">3–32 letters, numbers, or underscores.</small>
          )}
        </label>
        <label>
          Password
          <input
            required
            minLength={isRegistering ? 8 : 1}
            maxLength={128}
            type="password"
            autoComplete={isRegistering ? "new-password" : "current-password"}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder={isRegistering ? "At least 8 characters" : "Your password"}
          />
        </label>
        {error && <p className="error">{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? "Please wait…" : isRegistering ? "Create account" : "Log in"}
        </button>
        <p className="auth-switch">
          {isRegistering ? "Already have an account?" : "New here?"}{" "}
          <button className="text-button" type="button" onClick={toggleMode}>
            {isRegistering ? "Log in" : "Create an account"}
          </button>
        </p>
      </form>
    </main>
  );
}
