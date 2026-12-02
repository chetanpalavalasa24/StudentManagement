/*
 * API layer - the ONLY place that talks to the backend.
 * Integration method used across the whole client: JavaScript Fetch API.
 */
(function () {
  "use strict";

  const BASE = String(window.APP_CONFIG.apiBase || "").replace(/\/+$/, "");

  class ApiError extends Error {
    constructor(message, status, errors) {
      super(message);
      this.name = "ApiError";
      this.status = status;   // 0 = network failure
      this.errors = errors || {};
    }
  }

  async function parseBody(response) {
    if (response.status === 204) return null;
    const type = response.headers.get("content-type") || "";
    const text = await response.text();
    if (!text) return null;
    if (!type.includes("application/json")) return { __raw: true };
    try { return JSON.parse(text); } catch (e) { return { __raw: true }; }
  }

  function qs(params) {
    const q = new URLSearchParams();
    Object.entries(params || {}).forEach(([k, v]) => {
      if (v !== undefined && v !== null && String(v).trim() !== "") q.set(k, String(v).trim());
    });
    const s = q.toString();
    return s ? "?" + s : "";
  }

  async function request(method, path, body, params) {
    let response;
    try {
      response = await fetch(BASE + path + qs(params), {
        method: method,
        headers: { "Accept": "application/json", ...(body !== undefined ? { "Content-Type": "application/json" } : {}) },
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
    } catch (networkError) {
      throw new ApiError("Cannot reach the server. Check that the API is running and try again.", 0);
    }
    const data = await parseBody(response);
    if (!response.ok) {
      const valid = data && !data.__raw;
      let message = valid && data.message ? data.message : null;
      if (!message) {
        message = response.status === 404 ? "The requested record was not found."
          : response.status >= 500 ? "The server hit an unexpected error. Please try again."
          : "The request could not be completed.";
      }
      throw new ApiError(message, response.status, valid && data.errors ? data.errors : {});
    }
    if (data && data.__raw) throw new ApiError("The server sent an unexpected response.", response.status);
    return data;
  }

  const crud = (resource) => ({
    list: (params) => request("GET", `/${resource}/`, undefined, params),
    get: (id) => request("GET", `/${resource}/${id}/`),
    create: (payload) => request("POST", `/${resource}/`, payload),
    replace: (id, payload) => request("PUT", `/${resource}/${id}/`, payload),
    update: (id, payload) => request("PATCH", `/${resource}/${id}/`, payload),
    remove: (id) => request("DELETE", `/${resource}/${id}/`),
  });

  window.Api = {
    ApiError,
    departments: Object.assign(crud("departments"), {
      active: () => request("GET", "/departments/", undefined, { is_active: "true" }),
      students: (id, params) => request("GET", `/departments/${id}/students/`, undefined, params),
    }),
    students: crud("students"),
    dashboard: () => request("GET", "/dashboard/summary/"),
  };
})();
