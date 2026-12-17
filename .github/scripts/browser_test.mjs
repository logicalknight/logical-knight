// Headless Edge test over the DevTools protocol. Needs three local previews, see .github/docs/company-site.md:
//   8766 demonstration listings, 8767 the published pages without endpoint (e-mail mode), 8768 the published pages with the enquiry endpoint on.
// Node >= 22, no dependencies: node .github/scripts/browser_test.mjs <output dir for screenshots>
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";

// Other ports: LK_PORTS=8776,8777,8778
const PORTS = (process.env.LK_PORTS || "8766,8767,8768").split(",");
let BASE = `http://127.0.0.1:${PORTS[0]}`;
const OUT = process.argv[2];
mkdirSync(OUT, { recursive: true });
const edge = spawn("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  ["--headless=new", "--remote-debugging-port=9333", `--user-data-dir=${OUT}/profile`, "--no-first-run", "--disable-extensions", "about:blank"],
  { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch("http://127.0.0.1:9333/json")).json()).find((t) => t.type === "page"); } catch {}
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pending = new Map(); const events = [];
ws.addEventListener("message", (m) => {
  const d = JSON.parse(m.data);
  if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); } else events.push(d);
});
const cdp = (method, params = {}) => new Promise((r) => { id += 1; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expr) => {
  const r = await cdp("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails));
  return r.result.result.value;
};
await cdp("Page.enable"); await cdp("Runtime.enable");
const results = []; const ok = (name, cond, info = "") => { results.push(`${cond ? "PASS" : "FAIL"} ${name}${info ? " :: " + info : ""}`); };
const go = async (path, w = 1366, h = 900, mobile = false) => {
  await cdp("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile });
  await cdp("Page.navigate", { url: BASE + path });
  for (let i = 0; i < 40; i++) { await sleep(150); if (await ev("document.readyState") === "complete") break; }
  await sleep(400);
};
const shot = async (name, full = true) => {
  const r = await cdp("Page.captureScreenshot", { format: "png", captureBeyondViewport: full });
  writeFileSync(`${OUT}/${name}.png`, Buffer.from(r.result.data, "base64"));
};
const exceptions = () => events.filter((e) => e.method === "Runtime.exceptionThrown").map((e) => e.params.exceptionDetails.text + " " + (e.params.exceptionDetails.exception?.description || ""));

// Screenshots, desktop and mobile
for (const [p, n] of [["/", "home-en"], ["/de/", "home-de"], ["/en/hardware/", "hardware-en"], ["/en/hardware/catalogue/", "catalogue-en"],
  ["/de/hardware/katalog/", "catalogue-de"], ["/en/software/", "software-en"], ["/de/software/", "software-de"], ["/da/", "home-da"], ["/da/hardware/katalog/", "catalogue-da"]]) {
  await go(p); await ev("document.querySelectorAll('.is-pending').forEach(e=>e.classList.remove('is-pending')); document.querySelectorAll('.consent').forEach(e=>e.hidden=true); 1"); await sleep(900); await shot(`desktop-${n}`);
  await go(p, 390, 844, true); await ev("document.querySelectorAll('.is-pending').forEach(e=>e.classList.remove('is-pending')); document.querySelectorAll('.consent').forEach(e=>e.hidden=true); 1"); await sleep(900); await shot(`mobile-${n}`);
  ok(`no horizontal overflow on mobile ${p}`, await ev("document.documentElement.scrollWidth <= window.innerWidth + 1"), String(await ev("document.documentElement.scrollWidth")));
}

// Catalogue behaviour
await go("/en/hardware/catalogue/");
ok("count shows all", (await ev("document.querySelector('.filters__count').textContent")) === "14 of 14 listings");
await ev("const f=document.querySelector('form.filters'); f.q.value='thinkpad'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("search 'thinkpad' -> 2", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 2);
await ev("f.q.value='dell latitude'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("multi-word search -> 1", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 1);
await ev("f.reset(); 1"); await sleep(50);
ok("reset -> 14", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 14);
await ev("f.category.value='monitors'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("category monitors -> 2", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 2);
await ev("f.category.value='iphones'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("category iPhones -> 2", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 2);
await ev("f.category.value='samsung_smartphones'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("category Samsung smartphones -> 1", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 1);
ok("no grade filter, no per-listing grades", await ev("!f.grade && !document.querySelector('.listing[data-grades]')"));
ok("technical data shown", await ev("document.querySelectorAll('.listing .listing__facts div').length > 14*2"));
await ev("f.category.value=''; f.q.value='i5-8350u'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("search by spec -> 1", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 1);
await ev("f.brand.value='HP'; f.q.value='zzz'; f.dispatchEvent(new Event('input',{bubbles:true})); 1");
ok("no match message", await ev("!document.querySelector('.listings__none').hidden"));
await go("/en/hardware/catalogue/?category=tablets");
ok("?category=tablets preset", await ev("document.querySelectorAll('.listing:not([hidden])').length") === 2);

// Quote request
await go("/en/hardware/catalogue/");
await ev("document.querySelector('[data-code=\"DEMO-LAP-001\"] [data-add]').click(); document.querySelector('[data-code=\"DEMO-MON-001\"] [data-add]').click(); 1");
ok("two items in request", await ev("document.querySelectorAll('.quote__item').length") === 2);
ok("button shows Added", await ev("document.querySelector('[data-code=\"DEMO-LAP-001\"] [data-add]').textContent") === "Added");
await ev("document.querySelector('[data-code=\"DEMO-LAP-001\"] [data-add]').click(); 1");
ok("adding twice does not duplicate", await ev("document.querySelectorAll('.quote__item').length") === 2);
await ev("const r=document.querySelectorAll('.quote__item'); r[1].querySelector('button').click(); 1");
ok("remove restores button label", (await ev("document.querySelector('[data-code=\"DEMO-MON-001\"] [data-add]').textContent")).startsWith("Add to request"));
await ev("document.querySelector('[data-code=\"DEMO-MON-001\"] [data-add]').click(); 1");
const q = "document.querySelector('form.quote')";
await ev(`${q}.requestSubmit(); 1`);
ok("company required", await ev("document.querySelector('form.quote .field__error').textContent") === "Please enter your company.");
await ev(`const qf=${q}; const rows=document.querySelectorAll('.quote__item'); rows[0].querySelector('input').value='25'; rows[0].querySelector('select').value='A'; rows[1].querySelector('input').value='10';
  qf.company.value='Muster GmbH'; qf.name.value='A. Muster'; qf.email.value='not-an-email'; qf.country.value='Germany'; qf.message.value='Delivery in January.'; 1`);
await ev(`${q}.requestSubmit(); 1`);
ok("invalid e-mail refused", (await ev("document.querySelector('form.quote .field__error').textContent")).startsWith("Please enter a valid e-mail"));
await ev(`${q}.email.value='einkauf@muster.example'; ${q}.phone.value='+49 40 000000'; 1`);
await cdp("Page.setInterceptFileChooserDialog", { enabled: false });
events.length = 0;
await ev(`${q}.requestSubmit(); 1`); await sleep(600);
const nav = events.find((e) => e.method === "Page.frameRequestedNavigation" && e.params.url.startsWith("mailto:"));
ok("mailto navigation requested", !!nav);
if (nav) {
  const u = new URL(nav.params.url);
  const body = decodeURIComponent(nav.params.url.split("body=")[1]);
  writeFileSync(`${OUT}/mail-body.txt`, body);
  ok("mail to hello@", u.pathname === "hello@logicalknight.com");
  ok("subject", decodeURIComponent(u.search.split("subject=")[1].split("&")[0]) === "Quotation request from Muster GmbH");
  ok("item line 1", body.includes("- DEMO-LAP-001 | Lenovo ThinkPad T480 | qty 25 | grade A"), body);
  ok("item line 2", body.includes("- DEMO-MON-001 | Dell P2419H | qty 10 | grade -"));
  ok("contact lines", body.includes("E-mail: einkauf@muster.example") && body.includes("Phone: +49 40 000000"));
}
ok("sent note shown", await ev("!document.querySelector('form.quote .compose__sent').hidden"));

// Secure endpoint mode (same-origin path behind the proxy), with the request intercepted: nothing leaves this machine.
const EP = "/api/method/logicalknight_erp.api.website_enquiry";
await cdp("Fetch.enable", { patterns: [{ urlPattern: "*" + EP + "*" }] });
const endpointRun = async (status, reply) => {
  await go("/en/hardware/catalogue/");
  await ev(`const ef=document.querySelector('form.quote'); ef.dataset.endpoint='${EP}';
    document.querySelector('[data-code="DEMO-PHN-001"] [data-add]').click();
    const row=document.querySelector('.quote__item'); row.querySelector('input').value='30'; row.querySelector('select').value='A';
    ef.company.value='Fictional Retail GmbH'; ef.email.value='buyer@fictional.example'; 1`);
  await sleep(2700);   // a person takes longer than the 2.5 s bot threshold
  events.length = 0;
  await ev("document.querySelector('form.quote').requestSubmit(); 1");
  let paused;
  for (let i = 0; i < 40 && !paused; i++) { await sleep(100); paused = events.find((e) => e.method === "Fetch.requestPaused"); }
  if (!paused) return null;
  await cdp("Fetch.fulfillRequest", { requestId: paused.params.requestId, responseCode: status,
    responseHeaders: [{ name: "Content-Type", value: "application/json" }], body: Buffer.from(JSON.stringify(reply)).toString("base64") });
  await sleep(500);
  return paused.params.request;
};
const req = await endpointRun(200, { message: { ok: true, reference: "LK-ENQ-2026-00001" } });
ok("endpoint: POST sent", !!req && req.method === "POST");
if (req) {
  const sentBody = JSON.parse(req.postData);
  writeFileSync(`${OUT}/endpoint-body.json`, JSON.stringify(sentBody, null, 1));
  ok("endpoint: payload", sentBody.company === "Fictional Retail GmbH" && sentBody.email === "buyer@fictional.example" &&
    sentBody.items.length === 1 && sentBody.items[0].code === "DEMO-PHN-001" && sentBody.items[0].qty === 30 &&
    sentBody.items[0].condition === "A" && sentBody.website === "" && sentBody.elapsed_ms >= 2500 && sentBody.language === "en",
    req.postData);
  ok("endpoint: no name/price/secret fields", !/price|cost|key|token|secret/i.test(Object.keys(sentBody).join(" ")));
}
ok("endpoint: reference shown", (await ev("document.querySelector('form.quote .compose__sent').textContent")).includes("LK-ENQ-2026-00001"));
ok("endpoint: form locked after success", await ev("document.querySelector('form.quote button[type=submit]').disabled"));
const failed = await endpointRun(500, { exc_type: "ValidationError" });
ok("endpoint failure: request made", !!failed);
ok("endpoint failure: falls back to e-mail", events.some((e) => e.method === "Page.frameRequestedNavigation" && e.params.url.startsWith("mailto:")));
await cdp("Fetch.disable");

// German catalogue + no-JS
await go("/de/hardware/katalog/");
ok("DE count", (await ev("document.querySelector('.filters__count').textContent")) === "14 von 14 Einträgen");
await cdp("Emulation.setScriptExecutionDisabled", { value: true });
await go("/en/hardware/catalogue/");
ok("no-JS: listings and mail fallback visible", await ev("!document.documentElement.classList.contains('js') && document.querySelectorAll('.listing').length===14 && getComputedStyle(document.querySelector('#quote .nojs-only')).display!=='none' && getComputedStyle(document.querySelector('form.filters')).display==='none'"));
await shot("desktop-catalogue-nojs");
await cdp("Emulation.setScriptExecutionDisabled", { value: false });
// Published state: categories and a free-text request, no listings
BASE = `http://127.0.0.1:${PORTS[1]}`;
for (const [p, n] of [["/", "home-en"], ["/de/", "home-de"], ["/en/hardware/", "hardware-en"], ["/en/hardware/catalogue/", "request-en"],
  ["/de/hardware/katalog/", "request-de"], ["/en/contact/", "contact-en"], ["/de/kontakt/", "contact-de"], ["/de/software/", "software-de"], ["/datenschutz/", "privacy"],
  ["/da/", "home-da"], ["/da/hardware/", "hardware-da"], ["/da/hardware/katalog/", "request-da"], ["/da/software/", "software-da"], ["/da/virksomheden/", "company-da"],
  ["/da/kontakt/", "contact-da"], ["/da/juridiske-oplysninger/", "imprint-da"], ["/da/privatlivspolitik/", "privacy-da"], ["/en/software/", "software-en"], ["/en/company/", "company-en"], ["/en/legal-notice/", "imprint-en"], ["/impressum/", "imprint-de"], ["/findes-ikke/", "404"]]) {
  for (const [kind, w, h, m] of [["desktop", 1366, 900, false], ["mobile", 390, 844, true]]) {
    await go(p, w, h, m); await ev("document.querySelectorAll('.is-pending').forEach(e=>e.classList.remove('is-pending')); document.querySelectorAll('.consent').forEach(e=>e.hidden=true); 1"); await sleep(700); await shot(`published-${kind}-${n}`);
    ok(`published ${kind} ${p}: no horizontal overflow`, await ev("document.documentElement.scrollWidth <= window.innerWidth + 1"));
  }
}
await go("/en/hardware/catalogue/?category=laptops#quote");
const msg = "document.querySelector('form.quote').elements.message";
ok("published: category link starts the request", await ev(`${msg}.value`) === "Laptops and notebooks: ");
await ev("document.querySelector('[data-category-name=\"Monitors\"]').click(); 1");
ok("published: second category added once", await ev(`${msg}.value`) === "Laptops and notebooks:\nMonitors: ");
await ev("document.querySelector('form.quote').elements.company.value='Muster GmbH'; document.querySelector('form.quote').requestSubmit(); 1");
ok("published: category alone is not a request", await ev("document.querySelector('form.quote .field__error').textContent") === "Please describe briefly what you need.");
events.length = 0;
await ev(`${msg}.value='Laptops: 20 x 14 inch, German keyboard'; document.querySelector('form.quote').requestSubmit(); 1`); await sleep(500);
ok("published: opens e-mail with the text", events.some((e) => e.method === "Page.frameRequestedNavigation" && decodeURIComponent(e.params.url).includes("20 x 14 inch")));

// Danish: catalogue request by e-mail, error messages, consent notice
await go("/da/hardware/katalog/?category=laptops#quote");
ok("DA: category link starts the request", await ev(`${msg}.value`) === "Bærbare computere: ");
await ev("document.querySelector('form.quote').requestSubmit(); 1");
ok("DA: company required", await ev("document.querySelector('form.quote .field__error').textContent") === "Skriv venligst virksomhedens navn.");
events.length = 0;
await ev(`document.querySelector('form.quote').elements.company.value='Fiktiv Handel'; ${msg}.value='20 bærbare, dansk tastatur'; document.querySelector('form.quote').requestSubmit(); 1`); await sleep(500);
ok("DA: e-mail in Danish", events.some((e) => e.method === "Page.frameRequestedNavigation" && decodeURIComponent(e.params.url).includes("Forespørgsel om tilbud fra Fiktiv Handel") && decodeURIComponent(e.params.url).includes("Virksomhed: Fiktiv Handel")));
await go("/da/kontakt/");
await ev("document.querySelector('form.compose').requestSubmit(); 1");
ok("DA: contact error message", await ev("document.querySelector('form.compose .field__error').textContent") === "Beskriv venligst kort jeres projekt.");
events.length = 0;
await ev("const pf=document.querySelector('form.compose').elements; pf.company.value='Fiktiv Handel'; pf.problem.value='Ét program til ordrer'; pf.outcome.value='Færre fejl'; document.querySelector('form.compose').requestSubmit(); 1"); await sleep(500);
ok("DA: project enquiry opens e-mail to hello@ with requirements and result", events.some((e) => { const u = e.method === "Page.frameRequestedNavigation" ? decodeURIComponent(e.params.url) : ""; return u.startsWith("mailto:hello@logicalknight.com?subject=Softwareprojekt fra Fiktiv Handel") && u.includes("Projekt og krav:\nÉt program til ordrer") && u.includes("Ønsket resultat:\nFærre fejl"); }));
await go("/da/kontakt/");
for (const old of ["/en/ippc-ledger/", "/da/data-workbench/", "/de/produkte/", "/legal/shopify-app-terms-2026-11-08/", "/ippc-ledger/", "/assets/docs/ippc-ledger-product-overview.pdf"]) {
  ok(`retired address answers 404: ${old}`, (await fetch(BASE + old)).status === 404);
}
ok("DA: consent notice", await ev("document.querySelector('.consent__title').textContent") === "Frivillig statistik");
ok("DA: privacy link of the notice", await ev("document.querySelector('.consent__more a').getAttribute('href')") === "/da/privatlivspolitik/#statistik");

// Language switch and Danish as the default for browsers that prefer Danish
const here = () => ev("location.pathname");
const click = async (sel) => { await ev(`document.querySelector(${JSON.stringify(sel)}).click(); 1`); await sleep(900); };
await go("/da/software/");
await click('.site-header .lang a[hreflang="de"]'); ok("switch DA -> DE, same page", await here() === "/de/software/");
await click('.site-header .lang a[hreflang="en"]'); ok("switch DE -> EN, same page", await here() === "/en/software/");
await click('.site-header .lang a[hreflang="da"]'); ok("switch EN -> DA, same page", await here() === "/da/software/");
await click('#site-nav a[href="/da/hardware/"]'); ok("navigation keeps Danish", await here() === "/da/hardware/" && await ev("document.documentElement.lang") === "da");
const agent = await ev("navigator.userAgent");
await go("/"); ok("other browser language: English homepage", await here() === "/");
await cdp("Emulation.setUserAgentOverride", { userAgent: agent, acceptLanguage: "da-DK,da;q=0.9,en;q=0.8" });
await go("/"); await sleep(600);
ok("Danish browser: Danish homepage", await here() === "/da/", await ev("navigator.languages.join()"));
await click('.site-header .lang a[hreflang="en"]'); await sleep(400);
ok("Danish browser: choosing English stays English", await here() === "/");
await click('.site-header .lang a[hreflang="de"]'); ok("Danish browser: choosing German works", await here() === "/de/");
await go("/en/hardware/"); ok("Danish browser: direct English links stay", await here() === "/en/hardware/");
await cdp("Emulation.setUserAgentOverride", { userAgent: agent, acceptLanguage: "en-GB,en" });
await go("/da/", 390, 844, true);
await ev("document.querySelector('.nav-toggle').click(); 1"); await sleep(400);
ok("mobile menu shows three languages", await ev("[...document.querySelectorAll('.site-header .lang__item')].filter(e=>e.offsetParent).map(e=>e.textContent).join()") === "EN,DE,DA");
await shot("published-mobile-menu-da", false);
for (const w of [960, 1024, 1180]) {
  for (const p of ["/de/", "/da/", "/de/software/"]) {
    await go(p, w, 800); ok(`header fits at ${w} px ${p}`, await ev("document.documentElement.scrollWidth <= window.innerWidth + 1 && document.querySelector('.site-header').offsetHeight < 110"), String(await ev("document.querySelector('.site-header').offsetHeight")));
  }
}

// Enquiry endpoint on: both forms, German, fields and fallback. Requests are intercepted, nothing leaves this machine.
BASE = `http://127.0.0.1:${PORTS[2]}`;
const post = async (page, fill, status, reply) => {
  await cdp("Fetch.enable", { patterns: [{ urlPattern: "*/v1/enquiry*" }] });
  await go(page); await ev(fill); await sleep(2700); events.length = 0;
  await ev("document.querySelector('form.quote, form.compose').requestSubmit(); 1");
  let p;
  for (let i = 0; i < 40; i++) {
    await sleep(100); p = events.find((e) => e.method === "Fetch.requestPaused" && e.params.request.method === "POST");
    const pre = events.find((e) => e.method === "Fetch.requestPaused" && e.params.request.method === "OPTIONS" && !e.done);
    const cors = [{ name: "Access-Control-Allow-Origin", value: BASE }, { name: "Access-Control-Allow-Headers", value: "Content-Type" }, { name: "Content-Type", value: "application/json" }];
    if (pre) { pre.done = true; await cdp("Fetch.fulfillRequest", { requestId: pre.params.requestId, responseCode: 204, responseHeaders: cors }); }
    if (p) { await cdp("Fetch.fulfillRequest", { requestId: p.params.requestId, responseCode: status, responseHeaders: cors, body: Buffer.from(JSON.stringify(reply)).toString("base64") }); break; }
  }
  await sleep(600); await cdp("Fetch.disable");
  return p ? JSON.parse(p.params.request.postData) : null;
};
const fillC = "const f=document.querySelector('form.compose').elements; f.company.value='Muster GmbH'; f.email.value='a@muster.example'; f.problem.value='Wir tippen Lieferscheine ab.'; f.outcome.value='Excel'; 1";
let b = await post("/de/kontakt/", fillC, 202, { ok: true, reference: "W-TEST0001" });
ok("contact endpoint: Software enquiry", !!b && b.division === "Software" && b.language === "de" && b.company === "Muster GmbH" && b.message.includes("Lieferscheine") && b.message.includes("Excel") && b.elapsed_ms >= 2500 && b.website === "", JSON.stringify(b));
const contactDe = b;
b = await post("/da/hardware/katalog/", "const g=document.querySelector('form.quote').elements; g.company.value='Fiktiv Handel'; g.email.value='a@eksempel.example'; g.message.value='20 bærbare computere'; 1", 202, { ok: true, reference: "W-TEST0003" });
ok("DA endpoint: quotation carries the language", !!b && b.language === "da" && b.division === "Hardware" && b.message === "20 bærbare computere", JSON.stringify(b));
ok("DA endpoint: Danish confirmation", (await ev("document.querySelector('.compose__sent').textContent")) === "Tak. Vi har modtaget jeres forespørgsel med referencen W-TEST0003. Vi svarer på e-mail.");
b = await post("/da/kontakt/", fillC, 202, { ok: true, reference: "W-TEST0004" });
ok("DA endpoint: contact carries the language", !!b && b.language === "da" && b.division === "Software");
await post("/de/kontakt/", fillC, 202, { ok: true, reference: "W-TEST0001" }); b = contactDe;
ok("contact endpoint: reference shown, form locked", await ev("document.querySelector('.compose__sent').textContent.includes('W-TEST0001') && document.querySelector('form.compose button').disabled"));
b = await post("/de/kontakt/", fillC, 503, { ok: false });
ok("contact endpoint failure: falls back to e-mail", !!b && events.some((e) => e.method === "Page.frameRequestedNavigation" && e.params.url.startsWith("mailto:")));
await go("/en/contact/");
await ev("document.querySelector('form.compose').elements.problem.value='Something is slow'; document.querySelector('form.compose').requestSubmit(); 1");
ok("contact endpoint: company required", await ev("document.querySelector('form.compose .field__error').textContent") === "Please enter your company.");
b = await post("/en/hardware/catalogue/", "const g=document.querySelector('form.quote').elements; g.company.value='Muster GmbH'; g.email.value='a@muster.example'; g.message.value='20 laptops, 14 inch'; 1", 202, { ok: true, reference: "W-TEST0002" });
ok("quotation endpoint: free-text Hardware enquiry", !!b && b.division === "Hardware" && b.items.length === 0 && b.message === "20 laptops, 14 inch");
ok("quotation endpoint: reference shown", await ev("document.querySelector('.compose__sent').textContent.includes('W-TEST0002')"));

// Brand update 2026-12-17: the approved logo is shown whole, unaltered and in proportion on phone and desktop.
const logoCheck = `(() => { const bad = []; const imgs = [...document.querySelectorAll('img')].filter(i => i.offsetParent);
  for (const i of imgs) { const r = i.getBoundingClientRect(); const cs = getComputedStyle(i);
    if (!i.complete || i.naturalWidth !== 1584 || i.naturalHeight !== 1446) bad.push('not loaded ' + i.className);
    if (Math.abs(r.width / r.height - 1584 / 1446) > 0.01) bad.push('ratio ' + i.className + ' ' + r.width + 'x' + r.height);
    if (cs.filter !== 'none' || cs.opacity !== '1' || cs.transform !== 'none' || cs.clipPath !== 'none' || cs.borderRadius !== '0px' || cs.mixBlendMode !== 'normal') bad.push('altered ' + i.className);
    if (r.left < 0 || r.right > window.innerWidth + 1) bad.push('clipped ' + i.className); }
  return JSON.stringify({ n: imgs.length, bad, scroll: document.documentElement.scrollWidth <= window.innerWidth + 1 }); })()`;
for (const [w, h, m] of [[390, 844, true], [1366, 900, false]]) {
  for (const p of ["/", "/de/", "/da/", "/en/contact/", "/de/kontakt/", "/da/kontakt/", "/en/hardware/catalogue/", "/de/hardware/katalog/", "/da/hardware/katalog/", "/en/company/"]) {
    await go(p, w, h, m);
    const r = JSON.parse(await ev(logoCheck));
    ok(`logo intact at ${w} px ${p}`, r.n >= 1 && r.bad.length === 0 && r.scroll, JSON.stringify(r));
  }
}

ok("no JS exceptions", exceptions().length === 0, exceptions().join(" | "));

writeFileSync(`${OUT}/results.txt`, results.join("\n") + "\n");
console.log(results.join("\n"));
ws.close(); edge.kill();
process.exit(results.some((r) => r.startsWith("FAIL")) ? 1 : 0);
