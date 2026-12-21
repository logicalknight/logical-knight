/* Logical Knight company site: mobile menu, gentle scroll reveals, and the contact form that prepares an e-mail.
   No tracking, no storage. Network requests only if a form has a data-endpoint (our enquiry relay), on submit.
   Every page works without this file. */
(() => {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  /* ---------- Header ---------- */
  const header = $(".site-header");
  const toggle = $(".nav-toggle");
  const nav = $("#site-nav");
  if (header) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }
  if (header && toggle && nav) {
    const setOpen = (open) => {
      header.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      if (open) nav.querySelector("a")?.focus();
    };
    toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && header.classList.contains("is-open")) { setOpen(false); toggle.focus(); }
    });
    window.matchMedia("(min-width: 1100px)").addEventListener("change", (e) => { if (e.matches) setOpen(false); });
  }

  /* ---------- Reveal on scroll: only what starts below the fold is hidden, so nothing depends on it ---------- */
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.remove("is-pending");
      io.unobserve(en.target);
    }), { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });
    $$("[data-reveal]").forEach((el) => {
      if (el.getBoundingClientRect().top > window.innerHeight) { el.classList.add("is-pending"); io.observe(el); }
    });
  }

  /* ---------- Enquiry endpoint, shared with catalogue.js: resolves to the reference, rejects on any failure ---------- */
  const started = Date.now();
  window.lkSendEnquiry = async (endpoint, payload) => {
    const res = await fetch(endpoint, {
      method: "POST", headers: { "Content-Type": "application/json" }, credentials: "omit",
      signal: AbortSignal.timeout(15000), body: JSON.stringify({ ...payload, elapsed_ms: Date.now() - started }),
    });
    const body = await res.json().catch(() => ({}));
    const reply = body.message || body;
    if (!res.ok || !reply.ok) throw new Error("rejected");
    return reply.reference || "-";
  };

  /* ---------- Contact: prepare an e-mail in the visitor's own mail app; nothing is sent from the page ---------- */
  const form = $("form.compose");
  if (form) {
    const d = form.dataset;
    const error = $(".field__error", form);
    const sent = $(".compose__sent", form);
    const problem = form.elements.problem;
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const v = (name) => (form.elements[name].value || "").trim();
      if (!v("problem")) {
        problem.setAttribute("aria-invalid", "true");
        error.textContent = d.errProblem;
        error.hidden = false;
        problem.focus();
        return;
      }
      problem.removeAttribute("aria-invalid");
      if (d.endpoint) {
        const bad = [["company", v("company").length < 2, d.errCompany], ["email", !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(v("email")), d.errEmail]]
          .find(([n, wrong]) => { form.elements[n].toggleAttribute("aria-invalid", wrong); return wrong; });
        if (bad) {
          form.elements[bad[0]].setAttribute("aria-invalid", "true");
          error.textContent = bad[2];
          error.hidden = false;
          form.elements[bad[0]].focus();
          return;
        }
      }
      error.hidden = true;
      const who = [v("name"), v("company")].filter(Boolean).join(", ");
      const subject = who ? `${d.subject} ${d.subjectFrom} ${who}` : d.subject;
      const lines = [];
      if (v("name")) lines.push(`${d.labelName}: ${v("name")}`);
      if (v("company")) lines.push(`${d.labelCompany}: ${v("company")}`);
      lines.push("", `${d.labelProblem}:`, v("problem"));
      if (v("outcome")) lines.push("", `${d.labelOutcome}:`, v("outcome"));
      const href = `mailto:${d.to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
      if (d.endpoint) {
        const button = $('button[type="submit"]', form);
        const label = button.textContent;
        button.disabled = true;
        button.textContent = d.sending;
        try {
          const message = `${d.labelProblem}:\n${v("problem")}` + (v("outcome") ? `\n\n${d.labelOutcome}:\n${v("outcome")}` : "");
          const ref = await window.lkSendEnquiry(d.endpoint, {
            company: v("company"), name: v("name"), email: v("email"), message, website: form.elements.website.value,
            language: d.lang, division: "General Enquiry", items: [],
          });
          sent.textContent = d.ok.replace("{ref}", ref);
          sent.hidden = false;
          $$("input, textarea, button", form).forEach((el) => { el.disabled = true; });
          return;
        } catch (_) {
          error.textContent = d.errSend;
          error.hidden = false;
          button.disabled = false;
          button.textContent = label;
        }
      }
      sent.hidden = false;
      window.location.href = href;
    });
  }

  /* ---------- Footer year ---------- */
  $$("[data-year]").forEach((el) => { el.textContent = String(new Date().getFullYear()); });
})();
