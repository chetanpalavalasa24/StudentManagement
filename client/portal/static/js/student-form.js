(function () {
  "use strict";
  const { $, el, clear, setState, validateForm, showApiErrors, setBusy, toast, flashNext, describeError, todayISO, maxBirthISO } = UI;
  const form = $("#studentForm");
  const id = window.APP_CONFIG.pk;
  const editing = id !== null && id !== undefined;
  const FIELDS = ["roll_number", "first_name", "last_name", "email", "phone_number", "date_of_birth", "gender", "address",
                  "admission_date", "course_name", "percentage", "student_status"];

  $("#date_of_birth").max = maxBirthISO();
  $("#admission_date").max = todayISO();

  function fillDepartments(active, current) {
    const sel = $("#department"); clear(sel);
    sel.appendChild(el("option", { value: "", text: "Select department" }));
    active.forEach((d) => sel.appendChild(el("option", { value: d.id, text: `${d.department_name} (${d.department_code})` })));
    const note = $("#inactiveDeptNote");
    if (current && !current.department_is_active) {
      // The student's current department was deactivated: show it clearly, keep it selectable
      // so the record can still be edited, and explain that a move needs an active department.
      sel.appendChild(el("option", { value: current.department, text: `${current.department_name} (inactive – current)` }));
      note.textContent = `${current.department_name} is currently inactive. You can keep this student there while editing other details, or choose an active department to transfer them.`;
      note.hidden = false;
    } else { note.hidden = true; }
    if (!active.length && !current) sel.options[0].textContent = "No active departments available";
  }

  async function init() {
    setState($("#formState"), "loading", editing ? "Loading student…" : "Loading form…");
    form.hidden = true;
    try {
      const [active, student] = await Promise.all([Api.departments.active(), editing ? Api.students.get(id) : Promise.resolve(null)]);
      fillDepartments(active, student);
      if (student) {
        $("#formHeading").textContent = "Edit student";
        FIELDS.forEach((f) => (form.elements[f].value = student[f] == null ? "" : student[f]));
        form.elements.department.value = student.department;
      }
      setState($("#formState"), null);
      form.hidden = false;
    } catch (err) { setState($("#formState"), "error", describeError(err), init); }
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!validateForm(form)) return;
    const payload = {};
    FIELDS.forEach((f) => (payload[f] = form.elements[f].value.trim()));
    payload.department = Number(form.elements.department.value);
    const btn = $("#saveBtn");
    setBusy(btn, true);
    try {
      const saved = editing ? await Api.students.replace(id, payload) : await Api.students.create(payload);
      flashNext(`Student ${saved.full_name} ${editing ? "updated" : "registered"} successfully.`, "success");
      window.location.href = `/students/${saved.id}/`;
    } catch (err) {
      setBusy(btn, false);
      if (err.status === 400) showApiErrors(form, err);
      toast(describeError(err), "error");
    }
  });

  init();
})();
