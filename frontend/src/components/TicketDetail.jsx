import { useState } from "react";
import { api } from "../api.js";
import { TEAMS, STATUS_COLOR } from "../constants.js";
import Badge from "./Badge.jsx";

export default function TicketDetail({ ticket, user, onChanged }) {
  const [reassignTo, setReassignTo] = useState(
    TEAMS.find((t) => t !== ticket.owner_team)
  );
  const [reason, setReason] = useState("");
  const [notes, setNotes] = useState("");
  const [feedback, setFeedback] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const canAct =
    user.role === "Team Member" &&
    user.team === ticket.owner_team &&
    ["New", "Under Review", "Reassigned", "Returned to Team"].includes(ticket.status);
  const canDecide = user.role === "Manager" && ticket.status === "Pending Closure Approval";

  async function run(action) {
    setBusy(true);
    setError("");
    try {
      await action();
      onChanged?.();
    } catch (err) {
      setError(err.message || "That action didn't go through. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="case-card p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="font-serif text-2xl">{ticket.ticket_number}</div>
          <div className="text-sm text-muted">
            {ticket.customer_name} · {ticket.product_type}
          </div>
        </div>
        <Badge text={ticket.status} color={STATUS_COLOR[ticket.status]} />
      </div>

      <div className="grid sm:grid-cols-2 gap-4 text-sm mb-5">
        <div>
          <div className="font-semibold mb-1">Issue</div>
          <p>{ticket.issue_description}</p>
        </div>
        <div>
          <div className="font-semibold mb-1">Requested outcome</div>
          <p>{ticket.requested_outcome}</p>
        </div>
        <div>
          <div className="font-semibold mb-1">Priority / SLA</div>
          <p>{ticket.priority} · due {new Date(ticket.sla_due_at).toLocaleString()}</p>
        </div>
        <div>
          <div className="font-semibold mb-1">Current owner</div>
          <p>{ticket.owner_team}</p>
        </div>
      </div>

      {ticket.resolution_notes && (
        <div className="text-sm mb-4"><b>Resolution notes: </b>{ticket.resolution_notes}</div>
      )}
      {ticket.manager_feedback && (
        <div className="text-sm mb-4 text-error"><b>Manager feedback: </b>{ticket.manager_feedback}</div>
      )}
      {error && <div className="text-sm mb-4 text-error">{error}</div>}

      {canAct && (
        <div className="border-t pt-4 mt-2 grid sm:grid-cols-2 gap-6">
          <div>
            <div className="font-semibold text-sm mb-2">Reassign</div>
            <select
              className="field mb-2"
              value={reassignTo}
              onChange={(e) => setReassignTo(e.target.value)}
            >
              {TEAMS.filter((t) => t !== ticket.owner_team).map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
            <textarea
              className="field mb-2"
              rows={2}
              placeholder="Reason / handoff notes"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
            />
            <button
              className="btn-ghost"
              disabled={busy || !reason}
              onClick={() => run(() => api.reassignTicket(ticket.id, reassignTo, reason))}
            >
              Reassign case
            </button>
          </div>
          <div>
            <div className="font-semibold text-sm mb-2">Resolve & send for closure</div>
            <textarea
              className="field mb-2"
              rows={2}
              placeholder="Resolution notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
            <button
              className="btn-primary"
              disabled={busy || !notes}
              onClick={() => run(() => api.resolveTicket(ticket.id, notes))}
            >
              Resolve case
            </button>
          </div>
        </div>
      )}

      {canDecide && (
        <div className="border-t pt-4 mt-2">
          <div className="font-semibold text-sm mb-2">Manager review</div>
          <textarea
            className="field mb-2"
            rows={2}
            placeholder="Feedback (required if rejecting)"
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
          />
          <div className="flex gap-3">
            <button
              className="btn-primary"
              disabled={busy}
              onClick={() => run(() => api.closureDecision(ticket.id, true, feedback))}
            >
              Approve & close
            </button>
            <button
              className="btn-ghost"
              disabled={busy || !feedback}
              onClick={() => run(() => api.closureDecision(ticket.id, false, feedback))}
            >
              Send back to team
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
