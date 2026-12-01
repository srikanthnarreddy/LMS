import { useEffect, useState, useCallback } from "react";
import { api } from "../api.js";
import { TEAMS, STATUS_COLOR } from "../constants.js";
import Badge from "./Badge.jsx";
import TicketDetail from "./TicketDetail.jsx";

export default function TicketsView({ user }) {
  const [teamFilter, setTeamFilter] = useState(user.role === "Team Member" ? user.team : "All");
  const [list, setList] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const refreshList = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.listTickets({ team: teamFilter });
      setList(data);
      if (!selectedId && data.length) setSelectedId(data[0].id);
    } catch (err) {
      setError(err.message || "Could not load cases.");
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [teamFilter]);

  useEffect(() => {
    refreshList();
  }, [refreshList]);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }
    api.getTicket(selectedId).then(setDetail).catch(() => setDetail(null));
  }, [selectedId]);

  function onChanged() {
    refreshList();
    if (selectedId) api.getTicket(selectedId).then(setDetail).catch(() => {});
  }

  return (
    <div className="grid md:grid-cols-5 gap-6">
      <div className="md:col-span-2 case-card overflow-hidden">
        <div className="p-4 border-b flex items-center justify-between">
          <span className="font-semibold text-sm">Case ledger</span>
          <select
            className="field"
            style={{ width: "auto" }}
            value={teamFilter}
            onChange={(e) => setTeamFilter(e.target.value)}
            disabled={user.role === "Team Member"}
          >
            {["All", ...TEAMS].map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>

        {loading && <div className="p-6 text-sm text-muted">Loading…</div>}
        {error && <div className="p-6 text-sm text-error">{error}</div>}
        {!loading && !error && list.length === 0 && (
          <div className="p-6 text-sm text-muted">No cases here yet.</div>
        )}
        {!loading &&
          list.map((t) => (
            <div
              key={t.id}
              className="ledger-row p-4 cursor-pointer hover:bg-slate-50"
              style={{ background: selectedId === t.id ? "#F0F3FB" : "transparent" }}
              onClick={() => setSelectedId(t.id)}
            >
              <div className="flex items-center justify-between">
                <span className="font-serif text-sm font-medium">{t.ticket_number}</span>
                <Badge text={t.status} color={STATUS_COLOR[t.status]} />
              </div>
              <div className="text-xs mt-1 text-muted">
                {t.customer_name} · {t.owner_team}
              </div>
            </div>
          ))}
      </div>

      <div className="md:col-span-3">
        {detail ? (
          <TicketDetail ticket={detail} user={user} onChanged={onChanged} />
        ) : (
          <div className="case-card p-6 text-sm text-muted">Select a case to view its details.</div>
        )}
      </div>
    </div>
  );
}
