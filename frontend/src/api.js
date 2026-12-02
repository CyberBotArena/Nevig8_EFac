// Thin wrapper around the Navig8 EFac REST API (all paths are under /api/v1).
const BASE = "/api/v1";

let authToken = null;
export function setToken(t) {
  authToken = t;
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", params, json, form } = {}) {
  const url = new URL(BASE + path, window.location.origin);
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, v);
    });
  }
  const headers = {};
  let body;
  if (json) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(json);
  } else if (form) {
    body = new URLSearchParams(form); // OAuth2 login expects form-encoded
  }
  if (authToken) headers.Authorization = `Bearer ${authToken}`;

  let res;
  try {
    res = await fetch(url, { method, headers, body });
  } catch {
    throw new ApiError("Can't reach the server. Check that the backend is running.", 0);
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
      else if (Array.isArray(data.detail)) detail = data.detail.map((d) => d.msg).join(", ");
    } catch {
      /* keep default */
    }
    throw new ApiError(detail, res.status);
  }
  return res.json();
}

export const api = {
  listCheckpoints: () => request("/checkpoints"),
  identifyCheckpoint: (code) => request(`/checkpoints/${encodeURIComponent(code)}`),
  listBuildings: () => request("/buildings"),
  listFacilities: (params) => request("/facilities", { params }),
  listAssets: (params) => request("/assets", { params }),
  calculateRoute: (payload) => request("/routes", { method: "POST", json: payload }),
  verifyArrival: (payload) => request("/routes/verify-arrival", { method: "POST", json: payload }),
  login: (email, password) => request("/auth/login", { method: "POST", form: { username: email, password } }),
  me: () => request("/auth/me"),
  adminCheck: () => request("/auth/admin-check"),
};
