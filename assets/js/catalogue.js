/* Hardware catalogue: search, filters and the quotation request. No storage. If the form has a data-endpoint (the
   enquiry relay in front of ERPNext), the request is POSTed there as JSON (site.js); otherwise, or if that
   fails, it opens the visitor's e-mail app. Mail line format "- CODE | name | qty N | grade G" is parsed by
   erpnext_bridge.parse_quote_mail() into an ERPNext Opportunity. No keys or secrets are in this file. */
(() => {
  "use strict";
  const root = document.querySelector(".catalogue");
  const form = document.querySelector("form.quote");
  if (!root || !form) return;
  const d = root.dataset;
  const filters = root.querySelector("form.filters");
  const cards = Array.from(root.querySelectorAll(".listing"));
  const none = root.querySelector(".listings__none");
  const count = root.querySelector(".filters__count");
  const list = form.querySelector(".quote__items ul");
  const empty = form.querySelector(".quote__empty");
  const error = form.querySelector(".field__error");
  const sent = form.querySelector(".compose__sent");
  const items = new Map(); // code -> {name, row}

  /* ---------- Filters ---------- */
  const apply = () => {
    if (!filters) return;
    const f = filters.elements;
    const q = f.q.value.trim().toLowerCase();
    let shown = 0;
    cards.forEach((c) => {
      const ok = (!q || q.split(/\s+/).every((w) => c.dataset.search.includes(w))) &&
        (!f.category.value || c.dataset.category === f.category.value) &&
        (!f.brand.value || c.dataset.brand === f.brand.value);
      c.hidden = !ok;
      if (ok) shown += 1;
    });
    none.hidden = shown > 0;
    count.textContent = d.count.replace("{n}", shown).replace("{total}", cards.length);
  };
  const preset = new URLSearchParams(window.location.search).get("category");
  if (preset && filters && filters.elements.category.querySelector(`option[value="${CSS.escape(preset)}"]`)) {
    filters.elements.category.value = preset;
  }
  if (filters) {
    filters.addEventListener("input", apply);
    filters.addEventListener("submit", (ev) => ev.preventDefault());
    filters.addEventListener("reset", () => setTimeout(apply, 0));
    apply();
  }

  /* ---------- No listings published: a category starts the free-text request ---------- */
  const startWith = (link, focus) => {
    const m = form.elements.message;
    const line = `${link.dataset.categoryName}: `;
    if (!m.value.split("\n").some((l) => l.startsWith(line.trim()))) m.value = (m.value.trim() ? `${m.value.trimEnd()}\n` : "") + line;
    if (focus) { m.focus(); m.setSelectionRange(m.value.length, m.value.length); }
  };
  root.querySelectorAll("[data-category-name]").forEach((link) => {
    const key = new URLSearchParams(link.search).get("category");
    link.addEventListener("click", (ev) => { ev.preventDefault(); startWith(link, true); });
    if (key === preset) startWith(link, false);
  });

  /* ---------- Request list ---------- */
  let seq = 0;
  const refresh = () => { empty.hidden = items.size > 0; };
  const add = (card) => {
    const code = card.dataset.code;
    const btn = card.querySelector("[data-add]");
    if (items.has(code)) { items.get(code).row.querySelector("input").focus(); return; }
    seq += 1;
    const grades = d.grades.split(" ");
    const li = document.createElement("li");
    li.className = "quote__item";
    const name = document.createElement("span");
    name.className = "quote__name";
    name.textContent = `${card.dataset.name} (${code})`;
    const qtyId = `qty-${seq}`, gradeId = `grade-${seq}`;
    li.append(name);
    li.insertAdjacentHTML("beforeend",
      `<label for="${qtyId}">${d.qty}</label><input id="${qtyId}" type="number" min="1" max="100000" step="1" value="1" inputmode="numeric">` +
      `<label for="${gradeId}">${d.grade}</label><select id="${gradeId}"><option value="">${d.anyGrade}</option>` +
      grades.map((g) => `<option value="${g}">${g}</option>`).join("") + "</select>" +
      `<button type="button" class="linkish">${d.remove}</button>`);
    li.querySelector("button").addEventListener("click", () => {
      items.delete(code);
      li.remove();
      btn.innerHTML = btn.dataset.label;
      btn.removeAttribute("aria-pressed");
      refresh();
      btn.focus();
    });
    list.append(li);
    items.set(code, { name: card.dataset.name, row: li });
    btn.textContent = btn.dataset.addedLabel;
    btn.setAttribute("aria-pressed", "true");
    refresh();
  };
  cards.forEach((c) => c.querySelector("[data-add]").addEventListener("click", () => add(c)));
  // Keep the original label (with its screen-reader suffix) to restore it when the item is removed.
  cards.forEach((c) => { const b = c.querySelector("[data-add]"); b.dataset.label = b.innerHTML; });

  /* ---------- Send ---------- */
  const EMAIL = /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i;
  const collect = () => {
    const out = [];
    items.forEach((it, code) => out.push({
      code, name: it.name,
      qty: Math.max(1, Math.min(100000, parseInt(it.row.querySelector("input").value, 10) || 1)),
      condition: it.row.querySelector("select").value || "any",
    }));
    return out;
  };
  const compose = (v, lines) => {
    const subject = `${d.subject} ${d.subjectFrom} ${v("company")}`;
    sent.hidden = false;
    window.location.href = `mailto:${d.to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
  };
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const v = (n) => (form.elements[n].value || "").trim();
    const endpoint = form.dataset.endpoint;
    const fail = (msg, el) => { error.textContent = msg; error.hidden = false; el.setAttribute("aria-invalid", "true"); el.focus(); };
    ["company", "message", "email"].forEach((n) => form.elements[n].removeAttribute("aria-invalid"));
    if (!v("company")) return fail(d.errCompany, form.elements.company);
    if ((endpoint || v("email")) && !EMAIL.test(v("email"))) return fail(d.errEmail, form.elements.email);
    const names = Array.from(root.querySelectorAll("[data-category-name]")).map((l) => `${l.dataset.categoryName}:`);
    const text = v("message").split("\n").filter((l) => !names.includes(l.trim())).join("\n").trim();
    if (!items.size && text.length < (endpoint ? 10 : 1)) return fail(d.errItems, form.elements.message);
    error.hidden = true;
    const list = collect();
    const lines = [`${d.labelCompany}: ${v("company")}`];
    ["name", "email", "phone", "country"].forEach((n) => {
      const key = "label" + n[0].toUpperCase() + n.slice(1);
      if (v(n)) lines.push(`${d[key]}: ${v(n)}`);
    });
    if (list.length) {
      lines.push("", `${d.labelItems}:`);
      list.forEach((i) => lines.push(`- ${i.code} | ${i.name} | qty ${i.qty} | grade ${i.condition === "any" ? "-" : i.condition}`));
    }
    if (v("message")) lines.push("", `${d.labelMessage}:`, v("message"));
    if (!endpoint) return compose(v, lines);

    const button = form.querySelector('button[type="submit"]');
    const label = button.textContent;
    button.disabled = true;
    button.textContent = d.sending;
    try {
      const ref = await window.lkSendEnquiry(endpoint, {
        company: v("company"), name: v("name"), email: v("email"), phone: v("phone"), country: v("country"),
        message: v("message"), website: form.elements.website.value, language: d.lang, division: "Hardware",
        items: list.map(({ code, qty, condition }) => ({ code, qty, condition })),
      });
      sent.textContent = d.ok.replace("{ref}", ref);
      sent.hidden = false;
      form.querySelectorAll("input, textarea, select, button").forEach((el) => { el.disabled = true; });
    } catch (_) {
      error.textContent = d.errSend;
      error.hidden = false;
      button.disabled = false;
      button.textContent = label;
      compose(v, lines);
    }
  });
})();
