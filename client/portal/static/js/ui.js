/* Shared UI helpers: safe rendering, toasts, confirm dialog, states, validation. */
(function () {
  "use strict";

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  /** Build an element; text is always inserted via textContent (safe against XSS). */
  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([k, v]) => {
      if (v === null || v === undefined || v === false) return;
      if (k === "class") node.className = v;
      else if (k === "text") node.textContent = v;
      else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v === true ? "" : v);
    });
    [].concat(children || []).forEach((c) => {
      if (c === null || c === undefined) return;
      node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    });
    return node;
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  function badge(status) {
    const key = String(status).toLowerCase();
    return el("span", { class: "badge badge-" + key }, [el("span", { class: "dot", "aria-hidden": "true" }), String(status)]);
  }
  function deptBadge(isActive) { return badge(isActive ? "Active" : "Inactive"); }

  function toast(message, type) {
    const box = $("#toasts");
    const t = el("div", { class: "toast toast-" + (type || "info") }, [
      el("span", { text: message }),
      el("button", { class: "toast-close", type: "button", "aria-label": "Dismiss", text: "×", onclick: () => t.remove() }),
    ]);
    box.appendChild(t);
    setTimeout(() => t.remove(), type === "error" ? 8000 : 4500);
  }
  // Show a toast on the next page (after redirects such as save -> list)
  function flashNext(message, type) { try { sessionStorage.setItem("flash", JSON.stringify({ message, type })); } catch (e) {} }
  function showFlash() {
    try {
      const raw = sessionStorage.getItem("flash");
      if (!raw) return;
      sessionStorage.removeItem("flash");
      const f = JSON.parse(raw);
      toast(f.message, f.type);
    } catch (e) {}
  }

  function confirmDialog(text, okLabel) {
    return new Promise((resolve) => {
      const modal = $("#confirmModal");
      $("#confirmText").textContent = text;
      $("#confirmOk").textContent = okLabel || "Delete";
      modal.hidden = false;
      const previous = document.activeElement;
      $("#confirmCancel").focus();
      const done = (value) => {
        modal.hidden = true;
        $("#confirmOk").onclick = $("#confirmCancel").onclick = null;
        document.removeEventListener("keydown", onKey);
        if (previous && previous.focus) previous.focus();
        resolve(value);
      };
      const onKey = (e) => { if (e.key === "Escape") done(false); };
      document.addEventListener("keydown", onKey);
      $("#confirmOk").onclick = () => done(true);
      $("#confirmCancel").onclick = () => done(false);
    });
  }

  /** Render loading / empty / error state into a container. */
  function setState(container, kind, message, onRetry) {
    clear(container);
    if (!kind) return;
    const box = el("div", { class: "state state-" + kind, role: kind === "error" ? "alert" : "status" });
    if (kind === "loading") box.appendChild(el("span", { class: "spinner", "aria-hidden": "true" }));
    box.appendChild(el("p", { text: message }));
    if (kind === "error" && onRetry) box.appendChild(el("button", { class: "btn btn-light btn-sm", type: "button", text: "Try again", onclick: onRetry }));
    container.appendChild(box);
  }

  function debounce(fn, ms) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }

  function fmtDate(iso) {
    if (!iso) return "";
    const [y, m, d] = String(iso).split("-").map(Number);
    return new Date(y, m - 1, d).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
  }
  function todayISO() {
    const n = new Date();
    return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`;
  }
  function maxBirthISO() { const n = new Date(); n.setFullYear(n.getFullYear() - 16); return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`; }

  // ---- form errors -------------------------------------------------------
  function clearErrors(form) {
    $$("[data-error-for]", form).forEach((p) => (p.textContent = ""));
    $$("[aria-invalid]", form).forEach((i) => i.removeAttribute("aria-invalid"));
    const alert = $("#formAlert", form); if (alert) { alert.hidden = true; alert.textContent = ""; }
  }
  function setFieldError(form, name, message) {
    const p = $(`[data-error-for="${name}"]`, form);
    const input = form.elements[name];
    if (p) p.textContent = message;
    if (input && input.setAttribute) input.setAttribute("aria-invalid", "true");
    return !!p;
  }
  /** Show backend errors beside their fields; unknown/non-field errors go to the alert box. */
  function showApiErrors(form, err) {
    const unplaced = [];
    Object.entries(err.errors || {}).forEach(([field, msgs]) => {
      const text = [].concat(msgs).join(" ");
      if (!setFieldError(form, field, text)) unplaced.push(text);
    });
    const alert = $("#formAlert", form);
    if (alert && (unplaced.length || !Object.keys(err.errors || {}).length)) {
      alert.textContent = unplaced.length ? unplaced.join(" ") : err.message;
      alert.hidden = false;
    }
    const firstBad = $("[aria-invalid]", form);
    if (firstBad) firstBad.focus();
  }

  // ---- client-side checks (the backend enforces the same rules) ---------
  const RULES = {
    email: (v) => (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? "" : "Enter a valid email address."),
    phone10: (v) => (/^\d{10}$/.test(v) ? "" : "Enter exactly 10 digits."),
    pastdate: (v) => (v > todayISO() ? "Date cannot be in the future." : ""),
    age16: (v) => (v > todayISO() ? "Date cannot be in the future." : v > maxBirthISO() ? "Student must be at least 16 years old." : ""),
    percent: (v) => { const n = Number(v); return v !== "" && n >= 0 && n <= 100 ? "" : "Enter a value between 0 and 100."; },
  };
  function validateForm(form) {
    clearErrors(form);
    let ok = true;
    Array.from(form.elements).forEach((input) => {
      if (!input.name || input.type === "checkbox" || input.type === "submit" || input.type === "button") return;
      const value = String(input.value || "").trim();
      let msg = "";
      if (input.required && !value) msg = "This field is required.";
      else if (value && input.dataset.rule && RULES[input.dataset.rule]) msg = RULES[input.dataset.rule](value);
      if (msg) { ok = false; setFieldError(form, input.name, msg); }
    });
    if (!ok) { const bad = form.querySelector("[aria-invalid]"); if (bad) bad.focus(); }
    return ok;
  }

  function setBusy(button, busy, busyText) {
    if (!button) return;
    if (busy) { button.dataset.label = button.textContent; button.textContent = busyText || "Saving…"; button.disabled = true; }
    else { button.textContent = button.dataset.label || button.textContent; button.disabled = false; }
  }

  function describeError(err) {
    return err instanceof window.Api.ApiError ? err.message : "Something went wrong. Please try again.";
  }

  // Mobile navigation toggle
  document.addEventListener("DOMContentLoaded", () => {
    const toggle = $("#menuToggle"), sidebar = $("#sidebar");
    if (toggle) toggle.addEventListener("click", () => {
      const open = sidebar.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    showFlash();
  });

  window.UI = { $, $$, el, clear, badge, deptBadge, toast, flashNext, confirmDialog, setState, debounce, fmtDate,
                todayISO, maxBirthISO, clearErrors, setFieldError, showApiErrors, validateForm, setBusy, describeError };
})();
