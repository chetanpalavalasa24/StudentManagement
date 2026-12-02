(function () {
  "use strict";
  const { $, setState, validateForm, showApiErrors, setBusy, toast, flashNext, describeError, todayISO } = UI;
  const form = $("#deptForm");
  const id = window.APP_CONFIG.pk;
  const editing = id !== null && id !== undefined;
  const FIELDS = ["department_name", "department_code", "description", "hod_name", "email", "contact_number", "established_date"];

  $("#established_date").max = todayISO();

  async function init() {
    if (!editing) { form.hidden = false; return; }
    $("#formHeading").textContent = "Edit department";
    setState($("#formState"), "loading", "Loading department…");
    try {
      const d = await Api.departments.get(id);
      FIELDS.forEach((f) => (form.elements[f].value = d[f] == null ? "" : d[f]));
      form.elements.is_active.checked = !!d.is_active;
      setState($("#formState"), null);
      form.hidden = false;
    } catch (err) {
      setState($("#formState"), "error", describeError(err), init);
    }
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!validateForm(form)) return;
    const payload = {};
    FIELDS.forEach((f) => (payload[f] = form.elements[f].value.trim()));
    payload.department_code = payload.department_code.toUpperCase();
    payload.is_active = form.elements.is_active.checked;
    const btn = $("#saveBtn");
    setBusy(btn, true);
    try {
      const saved = editing ? await Api.departments.replace(id, payload) : await Api.departments.create(payload);
      flashNext(`Department "${saved.department_name}" ${editing ? "updated" : "created"} successfully.`, "success");
      window.location.href = "/departments/";
    } catch (err) {
      setBusy(btn, false);
      if (err.status === 400) showApiErrors(form, err);
      toast(describeError(err), "error");
    }
  });

  init();
})();
