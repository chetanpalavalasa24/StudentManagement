(function () {
  "use strict";
  const { $, el, clear, setState, deptBadge, describeError } = UI;

  function renderBars(rows) {
    const box = $("#deptBars"); clear(box);
    if (!rows.length) { box.appendChild(el("p", { class: "muted", text: "No departments yet. Add one to get started." })); return; }
    const max = Math.max(1, ...rows.map((r) => r.student_count));
    rows.forEach((r) => {
      box.appendChild(el("div", { class: "bar-row" }, [
        el("a", { class: "bar-label", href: `/students/?department=${r.id}`, text: r.department_name }),
        el("div", { class: "bar-track", role: "img", "aria-label": `${r.student_count} students` },
          [el("div", { class: "bar-fill" + (r.is_active ? "" : " is-inactive"), style: `width:${(r.student_count / max) * 100}%` })]),
        el("span", { class: "bar-value", text: String(r.student_count) }),
      ]));
    });
  }

  function renderRows(rows) {
    const body = $("#deptRows"); clear(body);
    if (!rows.length) { body.appendChild(el("tr", {}, [el("td", { colspan: "4", class: "muted", text: "No departments to show." })])); return; }
    rows.forEach((r) => body.appendChild(el("tr", {}, [
      el("td", {}, [el("a", { href: `/departments/${r.id}/`, text: r.department_name })]),
      el("td", { text: r.department_code }),
      el("td", { class: "num", text: String(r.student_count) }),
      el("td", {}, [deptBadge(r.is_active)]),
    ])));
  }

  async function load() {
    const state = $("#dashState");
    setState(state, "loading", "Loading dashboard…");
    $("#kpis").hidden = true; $("#dashGrid").hidden = true;
    try {
      const d = await Api.dashboard();
      $("#kpiDepartments").textContent = d.total_departments;
      $("#kpiDepartmentsNote").textContent = `${d.active_departments} active · ${d.inactive_departments} inactive`;
      $("#kpiStudents").textContent = d.total_students;
      $("#kpiStudentsNote").textContent = `${d.graduated_students} graduated`;
      $("#kpiActive").textContent = d.active_students;
      $("#kpiInactive").textContent = d.inactive_students;
      renderBars(d.department_wise_counts);
      renderRows(d.department_wise_counts);
      setState(state, null);
      $("#kpis").hidden = false; $("#dashGrid").hidden = false;
    } catch (err) {
      setState(state, "error", describeError(err), load);
    }
  }
  load();
})();
