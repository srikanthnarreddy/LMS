import { useState } from "react";
import { api } from "../api.js";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const session = await api.login(username, password);
      sessionStorage.setItem("lms_token", session.access_token);
      onLogin({
        name: session.full_name,
        role: session.role,
        team: session.team,
        username,
      });
    } catch (err) {
      setError(err.message || "Username or password is incorrect. Check them and try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen flex">
      <div
        className="hidden md:flex md:w-2/5 flex-col justify-between p-12 text-white"
        style={{ background: "linear-gradient(135deg, #14213A, #0E1830)" }}
      >
        <div className="text-lg font-semibold">Leads Management System</div>
        <div>
          <h1 className="font-serif text-4xl font-medium leading-tight mb-3">
            One ledger for every customer case.
          </h1>
          <p className="text-sm text-[#A9B7D0]">
            Capture complaints, route them to the right team, and track every case
            through resolution and sign-off.
          </p>
        </div>
        <div className="text-xs text-[#8392AD]">Cards · Loan · Insurance · Real Estate</div>
      </div>

      <div className="flex-1 flex items-center justify-center p-6">
        <form onSubmit={submit} className="w-full max-w-sm">
          <h2 className="font-serif text-3xl font-medium mb-1">Log in</h2>
          <p className="text-sm mb-8 text-muted">Use your work account to continue.</p>

          <label className="text-sm font-semibold block mb-1">Username</label>
          <input
            className="field mb-4"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="e.g. arjun.cards"
            autoComplete="username"
          />

          <label className="text-sm font-semibold block mb-1">Password</label>
          <input
            className="field mb-2"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
          />

          {error && <p className="text-sm mb-3 text-error">{error}</p>}

          <button type="submit" disabled={busy} className="btn-primary w-full mt-4">
            {busy ? "Logging in…" : "Log in"}
          </button>
        </form>
      </div>
    </div>
  );
}
