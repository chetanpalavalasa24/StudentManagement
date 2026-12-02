(function () {
  "use strict";
  const { $, el, clear, setState, badge, debounce, confirmDialog, toast, fmtDate, describeError } = UI;
  let requestId = 0;

  async function loadDepartments() {
    try {
      const depts = await Api.departments.list();   // all departments (incl. inactive) for filtering
      const sel = $("#departmentFilter");
      depts.forEach((d) => sel.appendChild(el("option", { value: d.id, text: d.department_name + (d.is_active ? "" : " (inactive)") })));
      const q = new URLSearchParams(location.search);
      if (q.get("department")) sel.value = q.get("department");
    } catch (err) { toast("Could not load departments for the filter. " + describeError(err), "error"); }
  }

  async function load() {
    const mine = ++requestId;
    const state = $("#listState"), table = $("#studentTable");
    setState(state, "loading", "Loading students…"); table.hidden = true; $("#resultCount").textContent = "";
    try {
      const rows = await Api.students.list({ search: $("#search").value, department: $("#departmentFilter").value, status: $("#statusFilter").value });
      if (mine !== requestId) return;
      render(rows);
    } catch (err) { if (mine === requestId) setState(state, "error", describeError(err), load); }
  }

  function render(rows) {
    const body = $("#studentBody"), state = $("#listState"), table = $("#studentTable");
    clear(body);
    if (!rows.length) {
      const filtered = $("#search").value || $("#departmentFilter").value || $("#statusFilter").value;
      setState(state, "empty", filtered ? "No students match your filters." : "No students yet. Register your first student.");
      table.hidden = true; return;
    }
    setState(state, null);
    rows.forEach((s) => {
      const dept = el("td", {}, [s.department_name, s.department_is_active ? null : el("span", { class: "tag-inactive", text: " inactive" })]);
      body.appendChild(el("tr", {}, [
        el("td", {}, [el("strong", { text: s.roll_number })]),
        el("td", {}, [el("a", { href: `/students/${s.id}/`, text: s.full_name })]),
        el("td", { text: s.email }), el("td", { text: s.phone_number }), dept,
        el("td", { text: s.course_name }), el("td", { class: "num", text: Number(s.percentage).toFixed(2) }),
        el("td", { text: fmtDate(s.admission_date) }), el("td", {}, [badge(s.student_status)]),
        el("td", { class: "actions-col" }, [el("div", { class: "row-actions" }, [
          el("a", { class: "btn btn-light btn-sm", href: `/students/${s.id}/`, "aria-label": `View ${s.full_name}`, text: "View" }),
          el("a", { class: "btn btn-light btn-sm", href: `/students/${s.id}/edit/`, "aria-label": `Edit ${s.full_name}`, text: "Edit" }),
          el("button", { class: "btn btn-danger-outline btn-sm", type: "button", "aria-label": `Delete ${s.full_name}`, text: "Delete", onclick: () => remove(s) }),
        ])]),
      ]));
    });
    table.hidden = false;
    $("#resultCount").textContent = `${rows.length} student${rows.length === 1 ? "" : "s"}`;
  }

  async function remove(s) {
    if (!(await confirmDialog(`Delete student ${s.full_name} (${s.roll_number})? This cannot be undone.`))) return;
    try { await Api.students.remove(s.id); toast(`Student ${s.full_name} deleted.`, "success"); load(); }
    catch (err) { toast(describeError(err), "error"); }
  }

  $("#search").addEventListener("input", debounce(load, 300));
  $("#departmentFilter").addEventListener("change", load);
  $("#statusFilter").addEventListener("change", load);
  $("#clearFilters").addEventListener("click", () => { $("#search").value = ""; $("#departmentFilter").value = ""; $("#statusFilter").value = ""; load(); });

  const initialStatus = new URLSearchParams(location.search).get("status");
  if (initialStatus) $("#statusFilter").value = initialStatus;
  loadDepartments().then(load);
})();
