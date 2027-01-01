import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, ApiError } from "./api/client";
import { AuthPage } from "./pages/AuthPage";
import { GroupPage } from "./pages/GroupPage";
import { HomePage } from "./pages/HomePage";
import type { Group, User } from "./types";
import "./style.css";

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [selectedGroup, setSelectedGroup] = useState<Group | null>(null);
  const [checkingSession, setCheckingSession] = useState(true);
  const [authError, setAuthError] = useState("");

  useEffect(() => {
    let active = true;
    api.me()
      .then((currentUser) => {
        if (active) setUser(currentUser);
      })
      .catch((caught) => {
        if (!active) return;
        if (caught instanceof ApiError && caught.status === 401) {
          setUser(null);
        } else {
          setAuthError(caught instanceof Error ? caught.message : "Could not check login.");
        }
      })
      .finally(() => {
        if (active) setCheckingSession(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function logout() {
    try {
      await api.logout();
      setUser(null);
      setSelectedGroup(null);
      setAuthError("");
    } catch (caught) {
      setAuthError(caught instanceof Error ? caught.message : "Could not log out.");
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => setSelectedGroup(null)}>
          <span className="brand-mark">L</span>
          logowe
        </button>
        {user ? (
          <div className="topbar-account">
            <span>{user.username}</span>
            <button className="text-button" onClick={() => void logout()}>
              Log out
            </button>
          </div>
        ) : (
          <span className="topbar-note">Shared costs, made simple.</span>
        )}
      </header>
      <div className="content">
        {checkingSession ? (
          <p className="muted">Checking your session…</p>
        ) : !user ? (
          <AuthPage
            initialError={authError}
            onAuthenticated={(authenticatedUser) => {
              setUser(authenticatedUser);
              setAuthError("");
            }}
          />
        ) : selectedGroup ? (
          <GroupPage
            group={selectedGroup}
            currentUserId={user.id}
            onBack={() => setSelectedGroup(null)}
            onLeaveGroup={() => setSelectedGroup(null)}
          />
        ) : (
          <HomePage onSelectGroup={setSelectedGroup} />
        )}
      </div>
      <footer>Spend together. Settle simply.</footer>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
