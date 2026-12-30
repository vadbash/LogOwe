import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import { GroupPage } from "./pages/GroupPage";
import { HomePage } from "./pages/HomePage";
import type { Group } from "./types";
import "./style.css";

function App() {
  const [selectedGroup, setSelectedGroup] = useState<Group | null>(null);

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => setSelectedGroup(null)}>
          <span className="brand-mark">L</span>
          logowe
        </button>
        <span className="topbar-note">Shared costs, made simple.</span>
      </header>
      <div className="content">
        {selectedGroup ? (
          <GroupPage
            group={selectedGroup}
            onBack={() => setSelectedGroup(null)}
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
