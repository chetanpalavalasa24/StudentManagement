(function () {
  "use strict";
  const { $, el, clear, setState, deptBadge, debounce, confirmDialog, toast, describeError } = UI;
  let requestId = 0;

  async function load() {
    const mine = ++requestId;
    const state = $("#listState"), table = $("#deptTable");
    setState(state, "loading", "Loading departments…");
    table.hidden = true; $("#resultCount").textContent = "";
    try {
      const rows = await Api.departments.list({ search: $("#search").value, is_active: $("#statusFilter").value });
      if (mine !== requestId) return; // a newer request superseded this one
      render(rows);
    } catch (err) {
      if (mine !== requestId) return;
      setState(state, "error", describeError(err), load);
    }
  }

  function render(rows) {
    const body = $("#deptBody"), state = $("#listState"), table = $("#deptTable");
    clear(body);
    if (!rows.length) {
      const filtered = $("#search").value || $("#statusFilter").value;
      setState(state, "empty", filtered ? "No departments match your search." : "No departments yet. Add your first department.");
      table.hidden = true; return;
    }
    setState(state, null);
    rows.forEach((d) => {
      const actions = el("td", { class: "actions-col" }, [
        el("div", { class: "row-actions" }, [
          el("a", { class: "btn btn-light btn-sm", href: `/departments/${d.id}/`, "aria-label": `View ${d.department_name}`, text: "View" }),
          el("a", { class: "btn btn-light btn-sm", href: `/departments/${d.id}/edit/`, "aria-label": `Edit ${d.department_name}`, text: "Edit" }),
          el("button", { class: "btn btn-danger-outline btn-sm", type: "button", "aria-label": `Delete ${d.department_name}`, text: "Delete", onclick: () => remove(d) }),
        ]),
      ]);
      body.appendChild(el("tr", {}, [
        el("td", {}, [el("strong", { text: d.department_code })]),
        el("td", {}, [el("a", { href: `/departments/${d.id}/`, text: d.department_name })]),
        el("td", { text: d.hod_name }),
        el("td", { text: d.email }),
        el("td", { text: d.contact_number }),
        el("td", { class: "num" }, [el("a", { href: `/students/?department=${d.id}`, text: String(d.student_count) })]),
        el("td", {}, [deptBadge(d.is_active)]),
        actions,
      ]));
    });
    table.hidden = false;
    $("#resultCount").textContent = `${rows.length} department${rows.length === 1 ? "" : "s"}`;
  }

  async function remove(d) {
    const ok = await confirmDialog(`Delete department "${d.department_name}"? This cannot be undone.`);
    if (!ok) return;
    try {
      await Api.departments.remove(d.id);
      toast(`Department "${d.department_name}" deleted.`, "success");
      load();
    } catch (err) {
      toast(describeError(err), "error");   // e.g. "has N associated student(s)"
    }
  }

  $("#search").addEventListener("input", debounce(load, 300));
  $("#statusFilter").addEventListener("change", load);
  $("#clearFilters").addEventListener("click", () => { $("#search").value = ""; $("#statusFilter").value = ""; load(); });
  load();
})();
