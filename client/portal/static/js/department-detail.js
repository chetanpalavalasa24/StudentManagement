(function () {
  "use strict";
  const { $, el, clear, setState, deptBadge, badge, fmtDate, confirmDialog, toast, flashNext, describeError } = UI;
  const id = window.APP_CONFIG.pk;

  function row(label, value) { return [el("dt", { text: label }), el("dd", {}, [value instanceof Node ? value : String(value == null || value === "" ? "—" : value)])]; }

  async function load() {
    setState($("#detailState"), "loading", "Loading department…");
    $("#detailBody").hidden = true;
    try {
      const d = await Api.departments.get(id);
      $("#detailHeading").textContent = d.department_name;
      $("#deptTitle").textContent = `${d.department_code} · ${d.department_name}`;
      const st = $("#deptStatus"); clear(st); st.appendChild(deptBadge(d.is_active));
      const dl = $("#deptDetails"); clear(dl);
      [["Head of department", d.hod_name], ["Email", d.email], ["Contact number", d.contact_number],
       ["Established", fmtDate(d.established_date)], ["Students", d.student_count], ["Description", d.description]]
        .forEach(([l, v]) => row(l, v).forEach((n) => dl.appendChild(n)));
      const edit = $("#editLink"); edit.href = `/departments/${id}/edit/`; edit.hidden = false;
      const del = $("#deleteBtn"); del.hidden = false;
      del.onclick = async () => {
        if (!(await confirmDialog(`Delete department "${d.department_name}"? This cannot be undone.`))) return;
        try { await Api.departments.remove(id); flashNext("Department deleted.", "success"); window.location.href = "/departments/"; }
        catch (err) { toast(describeError(err), "error"); }
      };
      setState($("#detailState"), null);
      $("#detailBody").hidden = false;
      loadStudents();
    } catch (err) {
      setState($("#detailState"), "error", describeError(err), load);
    }
  }

  async function loadStudents() {
    const state = $("#studentsState"), table = $("#studentsTable"), body = $("#studentsBody");
    setState(state, "loading", "Loading students…"); table.hidden = true; clear(body);
    try {
      const rows = await Api.departments.students(id);
      if (!rows.length) { setState(state, "empty", "No students are enrolled in this department yet."); return; }
      setState(state, null);
      rows.forEach((s) => body.appendChild(el("tr", {}, [
        el("td", {}, [el("a", { href: `/students/${s.id}/`, text: s.roll_number })]),
        el("td", { text: s.full_name }), el("td", { text: s.course_name }),
        el("td", { class: "num", text: Number(s.percentage).toFixed(2) }), el("td", {}, [badge(s.student_status)]),
      ])));
      table.hidden = false;
    } catch (err) { setState(state, "error", describeError(err), loadStudents); }
  }
  load();
})();
