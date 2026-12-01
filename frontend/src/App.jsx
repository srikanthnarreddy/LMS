import { useState } from "react";
import Login from "./components/Login.jsx";
import NewTicketForm from "./components/NewTicketForm.jsx";
import TicketsView from "./components/TicketsView.jsx";

function loadSession() {
  try {
    const raw = sessionStorage.getItem("lms_user");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export default function App() {
  const [user, setUser] = useState(loadSession());
  const [tab, setTab] = useState("view");

  function handleLogin(u) {
    sessionStorage.setItem("lms_user", JSON.stringify(u));
    setUser(u);
  }
  function handleLogout() {
    sessionStorage.removeItem("lms_user");
    sessionStorage.removeItem("lms_token");
    setUser(null);
  }

  if (!user) return <Login onLogin={handleLogin} />;

  return (
    <div className="min-h-screen">
      <header className="flex items-center justify-between px-6 py-4 border-b bg-white">
        <div className="font-serif text-lg font-medium">Leads Management System</div>
        <div className="flex items-center gap-4">
          <span className="text-sm text-muted">
            {user.name} · {user.role}
            {user.team ? ` (${user.team})` : ""}
          </span>
          <button className="btn-ghost" onClick={handleLogout}>Log out</button>
        </div>
      </header>

      <nav className="flex gap-2 px-6 pt-5">
        <button
          className={tab === "input" ? "btn-primary" : "btn-ghost"}
          onClick={() => setTab("input")}
        >
          New case
        </button>
        <button
          className={tab === "view" ? "btn-primary" : "btn-ghost"}
          onClick={() => setTab("view")}
        >
          Cases
        </button>
      </nav>

      <main className="p-6">
        {tab === "input" ? (
          <NewTicketForm onCreated={() => setTab("view")} />
        ) : (
          <TicketsView user={user} />
        )}
      </main>
    </div>
  );
}
