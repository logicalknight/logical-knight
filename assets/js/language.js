/* "/" (English homepage) only: a visitor whose browser prefers Danish and who arrives from outside gets the Danish
   homepage. Links inside the site, including the language switch, always lead to the language chosen there. Reads the
   browser's preferred language, stores nothing, sends nothing. The query and fragment are kept. */
(() => {
  "use strict";
  const target = document.currentScript?.getAttribute("data-da");
  const preferred = (navigator.languages && navigator.languages[0]) || navigator.language || "";
  let inside = false;
  try { inside = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (_) { /* no referrer */ }
  if (target && !inside && /^da\b/i.test(preferred)) location.replace(target + location.search + location.hash);
})();
