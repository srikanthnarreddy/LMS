// Talks to the FastAPI backend in /backend. Set VITE_API_BASE_URL in a .env
// file (see .env.example) if it isn't running on http://localhost:8000.
const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, options = {}) {
  const token = sessionStorage.getItem("lms_token");
  const res = await fetch(BASE_URL + path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch (_) {
      /* no JSON body */
    }
    throw new ApiError(detail, res.status);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // -- auth: POST /auth/login -> schemas.LoginResponse -------------------
  login: (username, password) =>
    request("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  // -- tickets: POST /tickets (schemas.TicketCreate -> TicketOut) --------
  createTicket: (payload) =>
    request("/tickets", { method: "POST", body: JSON.stringify(payload) }),

  // -- tickets: GET /tickets?team=&status= -> TicketListOut[] ------------
  listTickets: (filters = {}) => {
    const params = new URLSearchParams();
    if (filters.team && filters.team !== "All") params.set("team", filters.team);
    if (filters.status) params.set("status", filters.status);
    const qs = params.toString();
    return request(`/tickets${qs ? "?" + qs : ""}`);
  },

  // -- tickets: GET /tickets/{id} -> TicketOut (with history) ------------
  getTicket: (id) => request(`/tickets/${id}`),

  // -- tickets: PATCH /tickets/{id}/reassign ------------------------------
  reassignTicket: (id, to_team, reason) =>
    request(`/tickets/${id}/reassign`, {
      method: "PATCH",
      body: JSON.stringify({ to_team, reason }),
    }),

  // -- tickets: PATCH /tickets/{id}/resolve -------------------------------
  resolveTicket: (id, resolution_notes) =>
    request(`/tickets/${id}/resolve`, {
      method: "PATCH",
      body: JSON.stringify({ resolution_notes }),
    }),

  // -- tickets: PATCH /tickets/{id}/closure-decision ----------------------
  closureDecision: (id, approve, feedback) =>
    request(`/tickets/${id}/closure-decision`, {
      method: "PATCH",
      body: JSON.stringify({ approve, feedback }),
    }),
};

export { ApiError };
