(function () {
  "use strict";
  const { $, el, clear, setState, badge, deptBadge, fmtDate, confirmDialog, toast, flashNext, describeError, setBusy } = UI;
  const id = window.APP_CONFIG.pk;
  let student = null;

  function add(dl, label, value) { dl.appendChild(el("dt", { text: label })); dl.appendChild(el("dd", { text: value == null || value === "" ? "—" : String(value) })); }

  function render(s) {
    student = s;
    $("#detailHeading").textContent = s.full_name;
    $("#studentTitle").textContent = `${s.roll_number} · ${s.full_name}`;
    const st = $("#studentStatus"); clear(st); st.appendChild(badge(s.student_status));
    const dl = $("#studentDetails"); clear(dl);
    [["Email", s.email], ["Phone", s.phone_number], ["Date of birth", fmtDate(s.date_of_birth)], ["Gender", s.gender],
     ["Address", s.address], ["Course", s.course_name], ["Admission date", fmtDate(s.admission_date)],
     ["Percentage", Number(s.percentage).toFixed(2) + "%"]].forEach(([l, v]) => add(dl, l, v));

    const card = $("#deptCard"); clear(card);
    card.appendChild(el("div", { class: "dept-card" }, [
      el("div", {}, [el("a", { href: `/departments/${s.department}/`, text: s.department_name }), el("span", { class: "muted", text: `  ${s.department_code}` })]),
      deptBadge(s.department_is_active),
    ]));
    const warn = $("#inactiveWarn");
    if (!s.department_is_active) { warn.textContent = `${s.department_name} is inactive. This student remains on record there; transfer them to an active department below if needed.`; warn.hidden = false; }
    else warn.hidden = true;
    $("#editLink").href = `/students/${s.id}/edit/`; $("#editLink").hidden = false;
    $("#deleteBtn").hidden = false;
  }

  async function fillTransfer(s) {
    const sel = $("#transferTo"); clear(sel);
    try {
      const active = await Api.departments.active();
      sel.appendChild(el("option", { value: "", text: "Select department" }));
      active.filter((d) => d.id !== s.department).forEach((d) => sel.appendChild(el("option", { value: d.id, text: `${d.department_name} (${d.department_code})` })));
      if (sel.options.length === 1) sel.options[0].textContent = "No other active departments";
    } catch (err) { sel.appendChild(el("option", { value: "", text: "Could not load departments" })); toast(describeError(err), "error"); }
  }

  async function load() {
    setState($("#detailState"), "loading", "Loading student…"); $("#detailBody").hidden = true;
    try {
      const s = await Api.students.get(id);
      render(s); await fillTransfer(s);
      setState($("#detailState"), null); $("#detailBody").hidden = false;
    } catch (err) { setState($("#detailState"), "error", describeError(err), load); }
  }

  $("#transferForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target, btn = $("#transferBtn"), msg = $("#transferError");
    msg.textContent = "";
    const target = form.elements.department.value;
    if (!target) { msg.textContent = "Select a department to transfer to."; return; }
    setBusy(btn, true, "Transferring…");
    try {
      const updated = await Api.students.update(id, { department: Number(target) });
      toast(`${updated.full_name} transferred to ${updated.department_name}.`, "success");
      render(updated); await fillTransfer(updated);
    } catch (err) {
      msg.textContent = (err.errors && err.errors.department && err.errors.department.join(" ")) || describeError(err);
      toast(describeError(err), "error");
    } finally { setBusy(btn, false); }
  });

  $("#deleteBtn").addEventListener("click", async () => {
    if (!student || !(await confirmDialog(`Delete student ${student.full_name} (${student.roll_number})? This cannot be undone.`))) return;
    try { await Api.students.remove(id); flashNext("Student deleted.", "success"); window.location.href = "/students/"; }
    catch (err) { toast(describeError(err), "error"); }
  });

  load();
})();
