import { useState } from "react";
import { api } from "../api.js";
import { TEAMS, SENTIMENTS } from "../constants.js";

const EMPTY = {
  customer_name: "",
  contact_details: "",
  product_type: "Cards",
  issue_description: "",
  sentiment: "Neutral",
  requested_outcome: "",
};

export default function NewTicketForm({ onCreated }) {
  const [form, setForm] = useState(EMPTY);
  const [created, setCreated] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const field = (k) => ({
    value: form[k],
    onChange: (e) => setForm({ ...form, [k]: e.target.value }),
  });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const ticket = await api.createTicket(form);
      setCreated(ticket);
      setForm(EMPTY);
      onCreated?.(ticket);
    } catch (err) {
      setError(err.message || "Could not create the case. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="grid md:grid-cols-5 gap-6">
      <form onSubmit={submit} className="case-card p-6 md:col-span-3 space-y-4">
        <h3 className="font-serif text-xl font-medium">New case</h3>

        <div>
          <label className="text-sm font-semibold block mb-1">Customer name</label>
          <input className="field" {...field("customer_name")} required />
        </div>
        <div>
          <label className="text-sm font-semibold block mb-1">Contact details</label>
          <input className="field" placeholder="phone or email" {...field("contact_details")} required />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm font-semibold block mb-1">Product</label>
            <select className="field" {...field("product_type")}>
              {TEAMS.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-sm font-semibold block mb-1">Customer sentiment</label>
            <select className="field" {...field("sentiment")}>
              {SENTIMENTS.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
        </div>
        <div>
          <label className="text-sm font-semibold block mb-1">Issue description</label>
          <textarea className="field" rows={3} {...field("issue_description")} required />
        </div>
        <div>
          <label className="text-sm font-semibold block mb-1">Requested outcome</label>
          <textarea className="field" rows={2} {...field("requested_outcome")} required />
        </div>

        {error && <p className="text-sm text-error">{error}</p>}

        <button type="submit" disabled={busy} className="btn-primary">
          {busy ? "Creating…" : "Create and route case"}
        </button>
      </form>

      <div className="md:col-span-2">
        {created ? (
          <div className="case-card p-6">
            <div className="text-xs font-semibold text-muted">CASE CREATED</div>
            <div className="font-serif text-2xl mt-1 mb-3">{created.ticket_number}</div>
            <div className="text-sm space-y-1">
              <div>Routed to: <b>{created.owner_team}</b></div>
              <div>Priority: <b>{created.priority}</b></div>
              <div>SLA due: <b>{new Date(created.sla_due_at).toLocaleString()}</b></div>
            </div>
          </div>
        ) : (
          <div className="case-card p-6 text-sm text-muted">
            Fill in the case details. It will be routed automatically to the team that
            owns the product type, with priority set from the customer's sentiment.
          </div>
        )}
      </div>
    </div>
  );
}
