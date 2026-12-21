"""Focused site tests (stdlib only): python .github/scripts/test_site.py

Routes and language parity (EN, DE, DA), the company identity, the language switch, internal links and assets, the approved crest, the watermark, page
metadata, forms, external links, and copy rules (brand name, no retired positioning, no hype words)."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as site  # noqa: E402
import privacy_guard  # noqa: E402

ROOT = site.ROOT
CREST_SHA256 = "31adb6cacaa43d002d21247e381c2bf7aa515a8065375668392ae12a7ff3a87b"   # logical-knight.webp, brand update 2026-12-17
ALLOWED_EMAILS = {"hello@logicalknight.com", "support@logicalknight.com"}
LANGS = tuple(site.LANGS)
HYPE = ("leverage", "empower", "transformative", "cutting-edge", "next-generation", "ecosystem", "seamless",
        "innovative", "unlock", "revolution", "world-class", "best-in-class", "ai-powered", "synergy")
STALE = ("Logical Knights", "Applied technology", "angewandte Technik", "Private development", "AI, automation",
         "Agent Research", "x402", "mark-64.png", "og.png", "instrument-sans", "logo_clean")


from html import escape as html_escape  # noqa: E402

# Owner-approved sentences (21 Dec 2026) that say "suppliers" generically. Everything else on the hardware pages is still
# checked for supplier, price list and margin wording.
APPROVED_SUPPLIER_SENTENCES = [
    site.b2b.B2B["en"]["launch"]["started"][2],          # "Why we started", owner's wording of 21 Dec 2026
    site.b2b.B2B["de"]["launch"]["started"][2],
    site.b2b.B2B["da"]["launch"]["started"][2],
    site.b2b.B2B["en"]["launch"]["volume"][2].split(". ")[0] + ".",
    site.b2b.B2B["de"]["launch"]["volume"][2].split(". ")[0] + ".",
    site.b2b.B2B["da"]["launch"]["volume"][2].split(". ")[0] + ".",
]

class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict]] = []
        self.text: list[str] = []
        self._skip = 0
        self._nav = 0                      # depth inside <header>/<nav>/<footer>: site navigation

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("header", "nav", "footer"):
            self._nav += 1
        if tag == "a" and self._nav:
            a["_in_nav"] = True
        self.tags.append((tag, a))
        if tag in ("script", "style", "title"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("header", "nav", "footer") and self._nav:
            self._nav -= 1
        if tag in ("script", "style", "title") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)

    def all(self, tag):
        return [a for t, a in self.tags if t == tag]


def html_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.html")
                  if not any(part.startswith((".", "_")) or part in ("var", "node_modules") for part in p.relative_to(ROOT).parts))


def parse_text(text: str) -> "Doc":
    d = Doc()
    d.feed(text)
    return d


def parse(p: Path) -> Doc:
    d = Doc()
    d.feed(p.read_text(encoding="utf-8"))
    return d


def resolve(url: str) -> Path | None:
    """Local file a site-relative URL is served from (GitHub Pages rules), or None if it does not exist."""
    url = url.split("#")[0].split("?")[0]
    if not url:
        return None
    p = ROOT / url.lstrip("/")
    if url.endswith("/"):
        p = p / "index.html"
    return p if p.is_file() else None


def page_file(route: str) -> Path:
    return ROOT / route.lstrip("/") / "index.html"


REDIRECT_FILES = {page_file(p) for p in site.REDIRECTS}
CONTENT = [p for p in html_files() if p not in REDIRECT_FILES]


class Build(unittest.TestCase):
    def test_committed_pages_match_the_source(self):
        for rel, text in site.outputs().items():
            with self.subTest(rel):
                self.assertEqual((ROOT / rel).read_text(encoding="utf-8"), text, "run build_site.py and commit")

    def test_privacy_policy_is_complete_in_every_language(self):
        """Same sections in all three languages, every placeholder filled."""
        counts = set()
        for lang in LANGS:
            text = page_file(site.path("privacy", lang)).read_text(encoding="utf-8")
            self.assertNotIn("{{", text)
            self.assertIn(site.PRIVACY_VERSION, text)
            self.assertIn("datatilsynet.dk", text)
            counts.add(len(re.findall(r"<h2", text)))
        self.assertEqual(len(counts), 1, counts)


class Routes(unittest.TestCase):
    def test_every_route_exists_in_every_language(self):
        for key in site.ROUTES:
            for lang, route in site.versions(key).items():
                with self.subTest(key=key, lang=lang):
                    f = page_file(route)
                    self.assertTrue(f.is_file(), route)
                    self.assertIn(f'<html lang="{lang}">', f.read_text(encoding="utf-8"))

    def test_hreflang_and_language_switch_point_to_the_same_page(self):
        for key in site.ROUTES:
            for lang, route in site.versions(key).items():
                others = {l: p for l, p in site.versions(key).items() if l != lang}
                with self.subTest(route):
                    doc = parse(page_file(route))
                    alts = {a.get("hreflang"): a.get("href") for a in doc.all("link") if a.get("rel") == "alternate"}
                    self.assertEqual(alts, {**{l: site.SITE + p for l, p in site.versions(key).items()}, "x-default": site.SITE + site.path(key, "en")})
                    switch = [(a["hreflang"], a["href"]) for a in doc.all("a") if "lang__item" in (a.get("class") or "")]
                    self.assertEqual(switch, list(others.items()) * 2)     # header and footer, same page each time
                    canon = [a["href"] for a in doc.all("link") if a.get("rel") == "canonical"]
                    self.assertEqual(canon, [site.SITE + route])

    def test_old_addresses_still_lead_somewhere(self):
        for old, target in {**site.REDIRECTS, "/impressum/": None, "/datenschutz/": None}.items():
            with self.subTest(old):
                f = page_file(old)
                self.assertTrue(f.is_file())
                if target:
                    self.assertIn(f'url={target}"', f.read_text(encoding="utf-8"))
                    self.assertIsNotNone(resolve(target))

    def test_old_addresses_keep_only_the_approved_campaign_codes(self):
        # the redirect page loads the campaign filter with exactly the analytics tag's list, then redirect.js
        tag = parse(page_file("/en/contact/")).all("script")
        consent = next(t for t in tag if t.get("src") == "/assets/js/consent.js")
        for old, target in site.REDIRECTS.items():
            with self.subTest(old):
                scripts = parse(page_file(old)).all("script")
                self.assertEqual([t.get("src") for t in scripts], ["/assets/js/umami-campaign.js", "/assets/js/redirect.js"])
                for k in ("data-utm-source", "data-utm-medium", "data-utm-campaign"):
                    self.assertEqual(scripts[0].get(k), consent.get(k), k)
                self.assertEqual(scripts[1].get("data-target"), target)
                self.assertFalse(any("defer" in t or "async" in t for t in scripts))  # both run before the refresh
        js = (ROOT / "assets/js/redirect.js").read_text(encoding="utf-8")
        self.assertEqual(js.count("location.search"), 1)  # read once, only through the approved-codes filter
        self.assertIn("filter(location.search)", js)

    def test_sitemap_lists_every_page(self):
        sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        for key in site.ROUTES:       # every page
            for p in site.versions(key).values():
                self.assertIn(f"<loc>{site.SITE}{p}</loc>", sm)
        for old in site.REDIRECTS:
            self.assertNotIn(f"<loc>{site.SITE}{old}</loc>", sm)


    def test_grades_are_marked_provisional(self):
        self.assertTrue(site.GRADES_PROVISIONAL)
        for lang in LANGS:
            for key in ("hardware", "catalogue"):
                self.assertIn(site.GRADES_NOTE[lang], page_file(site.path(key, lang)).read_text(encoding="utf-8"), (lang, key))

    def test_catalogue_shows_no_prices_no_stock_and_labels_demo_data(self):
        """Catalogue with listings (demonstration build, in memory; the published pages are checked below)."""
        price = re.compile(r"(€|EUR|\bUSD\b|\$\s?\d|\d+[.,]\d{2}\s*(€|EUR))")
        demo = site.outputs(site.DEMO_LISTINGS)
        for lang in LANGS:
            for key in ("hardware", "catalogue", "home"):
                text = " ".join(parse(page_file(site.path(key, lang))).text)
                self.assertIsNone(price.search(text), (lang, key))
            html = demo[site.path("catalogue", lang).strip("/") + "/index.html"]
            cat = parse_text(html)
            self.assertIsNone(price.search(" ".join(cat.text)))
            self.assertIn(site.CATALOGUE[lang]["demo"], html)
            listings = [a for t, a in cat.tags if t == "li" and "listing" in (a.get("class") or "").split()]
            self.assertEqual(len(listings), len(site.DEMO_LISTINGS))
            for a in listings:
                self.assertTrue(a["data-code"].startswith("DEMO-"))
            self.assertNotRegex(html.lower(), r"warrant|garanti|gewährleistung|in stock|auf lager|på lager|lieferzeit|leveringstid|delivery within")
            self.assertTrue(all(a.get("data-grades") is None for a in listings))   # no per-listing condition claims
            for item in site.DEMO_LISTINGS:   # technical data shown for every listing
                self.assertIn({"en": item["tech"][0][0], "de": item["tech"][0][1], "da": site.da.TECH_LABELS[item["tech"][0][0]]}[lang], html)
            form = next(a for t, a in cat.tags if t == "form" and "quote" in (a.get("class") or "").split())
            self.assertEqual(form.get("data-endpoint"), site.ENQUIRY_ENDPOINT)
            self.assertIn('name="website"', html)        # honeypot present
            self.assertNotRegex(html, r"(?i)api[_-]?key|api[_-]?secret|password|bearer |authorization")

    def test_published_pages_carry_no_demo_listings(self):
        """Without approved listings the catalogue page offers the categories and a free-text request, nothing else."""
        self.assertEqual([x for x in site.PUBLISHED_LISTINGS if x.get("demo")], [])
        for f in html_files():
            text = f.read_text(encoding="utf-8")
            for bad in ('data-code="DEMO-', site.CATALOGUE["en"]["demo"], site.CATALOGUE["de"]["demo"], site.CATALOGUE["da"]["demo"], "tag--demo"):
                self.assertNotIn(bad, text, str(f))
        if site.PUBLISHED_LISTINGS:
            return
        for li, lang in enumerate(LANGS):
            html = page_file(site.path("catalogue", lang)).read_text(encoding="utf-8")
            for names in site.CATEGORIES.values():
                self.assertIn(f'data-category-name="{names[li]}"', html)
            self.assertNotIn('class="filters', html)
            self.assertNotIn(site.HARDWARE[lang]["cta1"], page_file(site.path("home", lang)).read_text(encoding="utf-8"))

    def test_enquiry_endpoint_mode_is_complete(self):
        """Both forms post to the relay only when the endpoint is set, and then the privacy policy says so."""
        ep = "https://enquiry.example/v1/enquiry"
        off, on = site.outputs(endpoint=""), site.outputs(endpoint=ep)
        for lang, key, division in [(l, k, d) for l in LANGS for k, d in (("contact", "compose"), ("catalogue", "quote"))]:
            rel = site.path(key, lang).strip("/") + "/index.html"
            self.assertNotIn(ep, off[rel])
            doc = parse_text(on[rel])
            form = next(a for t, a in doc.tags if t == "form" and division in (a.get("class") or "").split())
            self.assertEqual(form.get("data-endpoint"), ep)
            fields = {a.get("name"): a for a in doc.all("input") + doc.all("textarea")}
            for name in ("company", "email"):
                self.assertIn("required", fields[name], (rel, name))
            self.assertIn("website", fields)                       # honeypot
            self.assertIn("{ref}", on[rel])
            self.assertIn(f'data-lang="{lang}"', on[rel])          # ERPNext gets the customer's language
        for lang, anchor in (("de", "formular"), ("en", "forms"), ("da", "formularer")):
            policy = site.path("privacy", lang).strip("/") + "/index.html"
            self.assertNotIn(f'id="{anchor}"', off[policy])
            self.assertIn(f'id="{anchor}"', on[policy])
            self.assertIn(site.PRIVACY[lang]["note"].strip(), off[policy])
            self.assertNotIn(site.PRIVACY[lang]["note"].strip(), on[policy])
        self.assertEqual(site.ENQUIRY_ENDPOINT, "https://enquiry.logicalknight.com/v1/enquiry")
        js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
        self.assertIn('division: "General Enquiry"', js)                 # the contact form is a general enquiry, not a software lead
        self.assertNotIn('division: "Software"', js)   # live since 14 Dec 2026, owner approved

    def test_only_the_approved_supplier_sentences_are_exempt(self):
        """The exemption is exact: the same word anywhere else still fails, and each sentence names no supplier."""
        self.assertEqual(len(APPROVED_SUPPLIER_SENTENCES), 6)
        for s in APPROVED_SUPPLIER_SENTENCES:
            self.assertNotRegex(s, r"(?i)price list|purchase price|margin|marge|avance|€|\d+ ?%")
        self.assertRegex("Our supplier is X.", r"(?i)\bsupplier")

    def test_no_commercial_secrets_in_published_pages(self):
        for f in html_files():
            rel = f.relative_to(ROOT).as_posix()
            if not any(k in rel for k in ("hardware", "software/", "kontakt", "contact")) and rel not in ("index.html", "de/index.html", "da/index.html"):
                continue
            text = f.read_text(encoding="utf-8")
            for approved in APPROVED_SUPPLIER_SENTENCES:       # the owner's own wording (21 Dec 2026): generic, no names
                text = text.replace(html_escape(approved, quote=False), "")
            self.assertNotRegex(text, r"(?i)einkaufspreis|purchase price|\bsupplier|\blieferant|\bmarge\b|profit margin|price list|preisliste|\bleverandør|indkøbspris|\bavance\b|dækningsbidrag|prisliste", rel)


class Links(unittest.TestCase):
    def test_internal_links_and_assets_exist(self):
        for f in html_files():
            doc = parse(f)
            urls = [a.get("href") for a in doc.all("a")] + [a.get("href") for a in doc.all("link")] + \
                   [a.get("src") for a in doc.all("img")] + [a.get("src") for a in doc.all("script")]
            for u in filter(None, urls):
                if u.startswith("/") and not u.startswith("//"):
                    with self.subTest(page=str(f.relative_to(ROOT)), url=u):
                        self.assertIsNotNone(resolve(u), u)

    def test_anchors_exist(self):
        for f in CONTENT:
            doc = parse(f)
            ids = {a.get("id") for _, a in doc.tags if a.get("id")}
            for a in doc.all("a"):
                h = a.get("href") or ""
                target = None
                if h.startswith("#") and len(h) > 1:
                    target = f, h[1:]
                elif h.startswith("/") and "#" in h:
                    target = resolve(h), h.split("#", 1)[1]
                if target and target[0]:
                    tid = {x.get("id") for _, x in parse(target[0]).tags if x.get("id")} if target[0] != f else ids
                    with self.subTest(page=str(f.relative_to(ROOT)), href=h):
                        self.assertIn(target[1], tid)

    def test_css_urls_exist(self):
        css = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
        for u in re.findall(r'url\("?(/[^")]+)"?\)', css):
            self.assertIsNotNone(resolve(u), u)

    def test_external_links_are_https_and_safe(self):
        for f in html_files():
            for _, a in parse(f).tags:
                for attr in ("href", "src"):
                    v = a.get(attr) or ""
                    with self.subTest(page=str(f.relative_to(ROOT)), url=v):
                        self.assertFalse(v.startswith("http://"), v)
                if a.get("target") == "_blank":
                    self.assertIn("noopener", a.get("rel") or "")


class Crest(unittest.TestCase):
    def test_approved_crest_is_unchanged(self):
        data = (ROOT / site.CREST.lstrip("/")).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), CREST_SHA256)

    def test_no_other_logo_files(self):
        imgs = {p.name for p in (ROOT / "assets/img").glob("*.png")} | {p.name for p in ROOT.glob("*.png")}
        self.assertEqual(imgs, {"logical-knight-logo.png"})

    def test_logo_on_every_real_page_and_no_seal(self):
        """Header and footer lockups, favicon, touch icon, social preview and structured data all use the one approved
        logo file; the old crest and the decorative seal are gone from every page."""
        for f in CONTENT:
            text = f.read_text(encoding="utf-8")
            doc = parse(f)
            with self.subTest(str(f.relative_to(ROOT))):
                brand = [a for a in doc.all("a") if "brand" in (a.get("class") or "").split()]
                self.assertEqual(len(brand), 1, "header lockup; the footer names the company in text (fewer logos, 21 Dec 2026)")
                self.assertIn('<p class="site-footer__name">', text)
                icons = [a["href"] for a in doc.all("link") if a.get("rel") in ("icon", "apple-touch-icon")]
                self.assertEqual(set(icons), {site.CREST})
                self.assertIn(f'<meta property="og:image" content="{site.SITE}{site.CREST}">', text)
                imgs = [i for i in doc.all("img")]
                self.assertTrue(imgs)
                for i in imgs:
                    self.assertEqual(i.get("src"), site.CREST)
                    self.assertEqual((i.get("width"), i.get("height")), (str(site.CREST_W), str(site.CREST_H)))
                    self.assertEqual(i.get("alt"), "")
                self.assertNotIn("logical-knight-logo.png", text)
                self.assertNotIn("brand-seal", text)
                self.assertNotIn("lk-seal-ring", text)
                if '"@type": "Organization"' in text:
                    self.assertIn(f'"logo": "{site.SITE}{site.CREST}"', text)
        for f in REDIRECT_FILES:
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertNotIn("brand-seal", f.read_text(encoding="utf-8"))

    def test_home_shows_the_full_logo_once(self):
        for lang in LANGS:
            text = page_file(site.path("home", lang)).read_text(encoding="utf-8")
            with self.subTest(lang):
                self.assertEqual(text.count('class="lk-master"'), 1)
                self.assertNotIn("hero__bg", text)
        for f in CONTENT:                                    # fewer repetitions (21 Dec 2026): header, plus the hero on the homepage
            text = f.read_text(encoding="utf-8")
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertLessEqual(text.count(f'src="{site.CREST}"'), 2 if 'class="lk-master"' in text else 1)

    def test_old_crest_file_is_kept_but_unused(self):
        """Old links (mail signatures, shared previews) to the earlier crest keep working; no page shows it."""
        old = ROOT / "assets/img/logical-knight-logo.png"
        self.assertTrue(old.is_file())
        self.assertEqual(hashlib.sha256(old.read_bytes()).hexdigest(),
                         "eecf11b45128edef585e8aeeae73c20e3b85112d66a6991f0aafa7e03c839fde")
        for f in html_files():
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertNotIn("logical-knight-logo.png", f.read_text(encoding="utf-8"))

    def test_brand_name_in_new_headings_is_protected(self):
        for key in ("home", "company"):
            for lang in LANGS:
                text = page_file(site.path(key, lang)).read_text(encoding="utf-8")
                for h in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", text):
                    with self.subTest(key=key, lang=lang, h=h):
                        if "Logical Knight" in h:
                            self.assertIn('<span translate="no" class="notranslate">Logical Knight</span>', h)

    def test_logo_is_only_scaled_never_altered(self):
        """The file is a 1584 x 1446 WebP on its own white canvas without alpha; CSS may only scale it proportionally."""
        data = (ROOT / site.CREST.lstrip("/")).read_bytes()
        self.assertEqual((data[:4], data[8:12], data[12:16]), (b"RIFF", b"WEBP", b"VP8X"))
        self.assertFalse(data[20] & 0x10, "no alpha channel: the white canvas is part of the logo")
        self.assertEqual((1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")), (1584, 1446))
        css = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
        tail = css[css.index("/* Preserve the complete original on white"):]
        self.assertIn(".brand img { width: 68px; height: auto; flex: none; }", tail)
        self.assertIn(".hero .lk-master { width: clamp(180px, 23vw, 274px); height: auto; }", tail)
        for sel in (r"\.brand img", r"\.lk-master"):
            for rule in re.findall(sel + r"[^{]*\{([^}]*)\}", css):
                for bad in ("filter", "opacity", "transform", "clip", "mask", "border-radius", "object-fit: cover", "mix-blend"):
                    self.assertNotIn(bad, rule, (sel, rule))

    def test_old_hero_crest_and_watermark_are_gone(self):
        css = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
        for f in html_files():
            text = f.read_text(encoding="utf-8")
            with self.subTest(str(f.relative_to(ROOT))):
                for old in ('class="seal"', 'class="seal__crest"', "seal__rings", 'class="watermark"', "notfound__crest"):
                    self.assertNotIn(old, text)
        for old in (".watermark", "\n.seal {", ".seal__rings", "\n.seal__crest"):
            self.assertNotIn(old, css)


class Pages(unittest.TestCase):
    def test_titles_descriptions_and_one_h1(self):
        seen_titles, seen_desc = {}, {}
        for f in CONTENT:
            text = f.read_text(encoding="utf-8")
            doc = parse(f)
            with self.subTest(str(f.relative_to(ROOT))):
                title = re.search(r"<title>(.*?)</title>", text).group(1)
                desc = [a["content"] for a in doc.all("meta") if a.get("name") == "description"]
                self.assertEqual(len(desc), 1)
                self.assertEqual(len(doc.all("h1")), 1)
                self.assertNotIn(title, seen_titles, seen_titles.get(title))
                self.assertNotIn(desc[0], seen_desc, seen_desc.get(desc[0]))
                seen_titles[title] = seen_desc[desc[0]] = f
                self.assertIn('class="skip-link" href="#main"', text)
                self.assertIn('id="main"', text)

    def test_images_have_alt_and_form_fields_have_labels(self):
        for f in CONTENT:
            doc = parse(f)
            labels = {a.get("for") for a in doc.all("label")}
            for img in doc.all("img"):
                self.assertIn("alt", img, f)
            for tag in ("input", "textarea", "select"):
                for field in doc.all(tag):
                    self.assertIn(field.get("id"), labels, (f, field))


class Commercial(unittest.TestCase):
    """The site offers two things: refurbished hardware for businesses and software to order. Former standalone products
    are retired: their pages, pictures and documents are gone (an old address answers with the 404 page)."""

    RETIRED = re.compile(r"shopify|data.?workbench|logical knight workbench|ippc|ispm|growth.?desk|bow.?making|bogenbau|buemager|early access|"
                         r"vorabzugang|tidlig adgang|\bpilot|matrixify|timber|fernambuk", re.I)
    OLD = ("en/products", "de/produkte", "da/produkter", "en/data-workbench", "de/data-workbench", "da/data-workbench", "en/ippc-ledger",
           "de/ippc-ledger", "da/ippc-ledger", "ippc-ledger", "legal", "assets/docs", "assets/media", "assets/img/ippc", "assets/img/bow")

    def published(self):
        return [p for p in ROOT.rglob("*") if p.is_file() and not any(x.startswith(".") for x in p.relative_to(ROOT).parts)]

    def test_no_retired_product_in_any_published_file(self):
        for f in self.published():
            rel = f.relative_to(ROOT).as_posix()
            with self.subTest(rel):
                self.assertIsNone(self.RETIRED.search(rel))
                if f.suffix not in (".png", ".webp"):
                    self.assertIsNone(self.RETIRED.search(f.read_text(encoding="utf-8")))

    def test_no_retired_product_in_the_source_of_the_pages(self):
        for f in [*(ROOT / ".github/scripts").glob("*.py"), *(ROOT / ".github/site").rglob("*.html"), *(ROOT / ".github/docs").glob("*.md")]:
            if f.name not in ("test_site.py", "company-site.md"):
                with self.subTest(f.name):
                    self.assertIsNone(self.RETIRED.search(f.read_text(encoding="utf-8")))

    def test_old_pages_are_removed_not_hidden(self):
        for old in self.OLD:
            self.assertFalse([p for p in (ROOT / old).rglob("*") if p.is_file()], old)

    def test_only_expected_files_are_published(self):
        """No downloads, archives, videos or stray files: pages, the crest, scripts, styles and the standard root files."""
        for f in self.published():
            rel = f.relative_to(ROOT).as_posix()
            self.assertRegex(rel, r"^((.+/)?index\.html|404\.html|CNAME|robots\.txt|sitemap\.xml|assets/(css/[\w-]+\.css|js/[\w-]+\.js|img/logical-knight-logo\.png|img/logical-knight\.webp))$")

    def test_no_link_into_the_applications(self):
        for f in html_files():
            for a in parse(f).all("a"):
                self.assertNotRegex(a.get("href") or "", r"//(app|workbench|staff|stats)\.logicalknight\.com", str(f))

    def test_two_divisions_with_the_agreed_offer(self):
        for lang in LANGS:
            hrefs = {a.get("href") for a in parse(page_file(site.path("home", lang))).all("a")}
            for key in ("hardware", "catalogue", "software", "company", "contact", "imprint", "privacy"):
                self.assertIn(site.path(key, lang), hrefs, (lang, key))
            self.assertEqual(len(site.SOFTWARE[lang]["services"]), 6)          # "AI solutions" removed (owner, 21 Dec 2026)
            self.assertNotRegex(page_file(site.path("software", lang)).read_text(encoding="utf-8"), r"\b(AI|KI)\b|AI-|KI-")
            text = " ".join(parse(page_file(site.path("software", lang))).text)
            for title, _ in site.SOFTWARE[lang]["services"]:
                self.assertIn(title, text)
        self.assertEqual(list(site.CATEGORIES), ["iphones", "samsung_smartphones", "laptops", "desktops", "tablets", "monitors", "accessories"])

    def test_no_amounts_of_money_on_any_page(self):
        for f in html_files():
            self.assertNotRegex(" ".join(parse(f).text), r"(€|£|\$|\bEUR|\bDKK|\bUSD)\s*\d|\d\s*(€|£|EUR\b|DKK\b|USD\b|kr\.)", str(f))

    def test_existing_users_keep_their_privacy_information(self):
        for lang, anchor in (("en", "applications"), ("de", "anwendungen"), ("da", "programmer")):
            html = page_file(site.path("privacy", lang)).read_text(encoding="utf-8")
            self.assertIn(f'<h2 id="{anchor}">5. ', html)
            for fact in ("app.logicalknight.com", "workbench.logicalknight.com", "Hetzner", "Brevo", "Render Services", "3 January 2027" if lang == "en" else "2027"):
                self.assertIn(fact, html, lang)
            text = re.sub(r"\s+", " ", html)                     # discontinued, only encrypted backups, real rotation
            for fact in {"en": ("discontinued on 14 December 2026", "only in encrypted backups", "14 most recent backups and one per month for 12 months"),
                         "de": ("am 14. Dezember 2026 eingestellt", "nur in verschlüsselten Sicherungen", "die 14 neuesten Sicherungen und zwölf Monate lang eine je Monat"),
                         "da": ("nedlagt 14. december 2026", "kun i krypterede sikkerhedskopier", "de 14 nyeste kopier og en pr. måned i 12 måneder")}[lang]:
                self.assertIn(fact, text, lang)
            self.assertNotIn("35 ", re.search(r"5\. .*?6\. ", text).group(0), lang)

    def test_not_found_page_leads_to_both_divisions_in_every_language(self):
        hrefs = {a.get("href") for a in parse(ROOT / "404.html").all("a")}
        for lang in LANGS:
            self.assertLessEqual({site.path(k, lang) for k in ("home", "hardware", "software")}, hrefs)

    def test_contact_form_asks_for_project_requirements_and_result(self):
        for lang in LANGS:
            names = {a.get("name") for t, a in parse(page_file(site.path("contact", lang))).tags if t in ("input", "textarea")}
            self.assertLessEqual({"name", "company", "problem", "outcome"}, names)


class Identity(unittest.TestCase):
    """Registered company, CVR number and management, in all three languages (company_identity.py)."""

    def test_cvr_number_on_every_page_with_a_link_to_the_register(self):
        for f in CONTENT:
            with self.subTest(str(f.relative_to(ROOT))):
                text = f.read_text(encoding="utf-8")
                footer = text[text.index('<footer class="site-footer"'):]
                self.assertIn("46989988", footer)
                self.assertIn('href="https://datacvr.virk.dk/enhed/virksomhed/46989988"', footer)

    def test_cvr_number_in_the_text_of_the_company_contact_and_legal_pages(self):
        for lang in LANGS:
            for key in ("company", "contact", "imprint", "privacy"):
                with self.subTest(key=key, lang=lang):
                    text = page_file(site.path(key, lang)).read_text(encoding="utf-8")
                    self.assertIn("46989988", text[text.index("<main"):text.index("</main>")])

    def test_owner_and_title_in_every_language(self):
        titles = {"en": "Owner &amp; CEO", "de": "Inhaberin", "da": "Indehaver og direktør"}
        for lang in LANGS:
            for key in ("company", "imprint"):
                text = page_file(site.path(key, lang)).read_text(encoding="utf-8")
                self.assertRegex(text, re.escape(titles[lang]) + r"</dt><dd><span[^>]*>Cecilie Wraae King</span>", (lang, key))
            self.assertIn("Cecilie Wraae King", page_file(site.path("privacy", lang)).read_text(encoding="utf-8"))

    def test_registration_certificate(self):
        """Legal form, address, start date and VAT number as on the certificate; private data from it nowhere."""
        facts = {"en": ("Sole proprietorship", "14 December 2026", "Denmark"), "de": ("Einzelunternehmen", "14. Dezember 2026", "Dänemark"),
                 "da": ("Enkeltmandsvirksomhed", "14. december 2026", "Danmark")}
        for lang, words in facts.items():
            for key in ("imprint", "company"):
                html = page_file(site.path(key, lang)).read_text(encoding="utf-8")
                for w in (*words, "Alsgade 10, 1. tv, 6400 Sønderborg", "DK46989988"):
                    self.assertIn(w, html, (lang, key))
        for f in html_files():
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"\b\d{6}-\d{4}\b|@gmail\.|\bCPR\b", str(f))

    def test_structured_data(self):
        for lang in LANGS:
            for key in ("home", "company", "contact", "imprint"):
                text = page_file(site.path(key, lang)).read_text(encoding="utf-8")
                found = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text)
                self.assertEqual(len(found), 1, (lang, key))
                d = json.loads(found[0])
                self.assertEqual((d["name"], d["identifier"]["value"], d["address"]["addressCountry"], d["employee"]["name"]),
                                 ("Logical Knight", "46989988", "DK", "Cecilie Wraae King"))

    def test_former_identity_is_gone(self):
        """Former owner, former address and any claim to another legal form: nowhere in what is published or in its source."""
        form = re.compile(r"Logical Knight(?:</span>)?\s*(?:UG|GmbH|ApS|A/S|IVS)\b|haftungsbeschränkt|registered German|deutsche UG")
        files = [p for p in ROOT.rglob("*") if p.suffix in (".html", ".js", ".css", ".xml", ".txt", ".md") and ".git" not in p.relative_to(ROOT).parts]
        files += list((ROOT / ".github/scripts").glob("*.py"))
        for f in files:
            text = f.read_text(encoding="utf-8")
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertEqual(privacy_guard.protected_hits(text), 0)
                if f.suffix == ".html":
                    self.assertIsNone(form.search(text))


class Publishing(unittest.TestCase):
    def test_no_ai_credits_stock_phrases_or_em_dashes_on_any_page(self):
        for f in html_files():
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertEqual(privacy_guard.findings(f.read_text(encoding="utf-8")), [])

    def test_guard_detects_what_it_protects(self):
        self.assertGreater(len(privacy_guard.findings("Made with " + "ChatGPT \U0001F916, a seamless experience \u2014 yes")), 2)


class Danish(unittest.TestCase):
    def test_every_text_exists_in_danish(self):
        """Same keys and list lengths as English, and no English sentence left over."""
        same = []

        def compare(en, da, where):
            if isinstance(en, dict):
                self.assertEqual(set(en), set(da), where)
                for k in en:
                    compare(en[k], da[k], f"{where}/{k}")
            elif isinstance(en, (list, tuple)):
                self.assertEqual(len(en), len(da), where)
                for i, (x, y) in enumerate(zip(en, da)):
                    compare(x, y, f"{where}/{i}")
            elif isinstance(en, str):
                self.assertTrue(da.strip() or not en.strip(), where)
                if en == da and len(en.split()) > 3 and "href" not in en and ".csv" not in en:
                    same.append(where)
        for name in ("UI", "HOME", "HOME2", "HARDWARE", "CATALOGUE", "SOFTWARE", "COMPANY", "CONTACT", "IMPRINT", "PRIVACY"):
            table = getattr(site, name)
            compare(table["en"], table["da"], name)
        self.assertEqual(same, [])

    def test_danish_pages_stay_danish(self):
        """Links on Danish pages lead to Danish pages (except the language switch and the applications)."""
        foreign = {p for k in site.ROUTES for l, p in site.versions(k).items() if l != "da"} | set(site.REDIRECTS)
        for key in site.ROUTES:
            for a in parse(page_file(site.path(key, "da"))).all("a"):
                if not a.get("hreflang"):
                    self.assertNotIn((a.get("href") or "").split("#")[0].split("?")[0], foreign, (key, a))

    def test_links_keep_the_language_on_every_page(self):
        for lang in LANGS:
            foreign = {p for k in site.ROUTES for l, p in site.versions(k).items() if l != lang}
            for key in site.ROUTES:
                for a in parse(page_file(site.path(key, lang))).all("a"):
                    if not a.get("hreflang"):
                        self.assertNotIn((a.get("href") or "").split("#")[0].split("?")[0], foreign, (lang, key, a))

    def test_danish_preference_is_only_read_on_the_homepage(self):
        for f in CONTENT:
            self.assertEqual("/assets/js/language.js" in f.read_text(encoding="utf-8"), f == ROOT / "index.html", str(f))
        js = (ROOT / "assets/js/language.js").read_text(encoding="utf-8")
        for bad in ("localStorage", "cookie", "fetch(", "sendBeacon"):
            self.assertNotIn(bad, js)

    def test_consent_and_error_texts(self):
        js = (ROOT / "assets/js/consent.js").read_text(encoding="utf-8")
        self.assertIn("Tillad statistik", js)
        self.assertIn('privacy: "/da/privatlivspolitik/#statistik"', js)
        self.assertIn("Siden findes ikke.", (ROOT / "404.html").read_text(encoding="utf-8"))


class Copy(unittest.TestCase):
    def test_no_stale_positioning_or_old_assets(self):
        files = html_files() + [ROOT / "assets/js/site.js", ROOT / "assets/css/site.css", ROOT / "sitemap.xml"]
        for f in files:
            text = f.read_text(encoding="utf-8")
            for term in STALE:
                with self.subTest(file=str(f.relative_to(ROOT)), term=term):
                    self.assertNotIn(term, text)


    def test_no_hype_words_in_visible_text(self):
        for f in CONTENT:
            words = " ".join(parse(f).text).lower()
            for w in HYPE:
                with self.subTest(file=str(f.relative_to(ROOT)), word=w):
                    self.assertNotIn(w, words)

    def test_only_company_addresses(self):
        for f in html_files() + [ROOT / "assets/js/site.js"]:
            found = set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", f.read_text(encoding="utf-8")))
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertLessEqual(found, ALLOWED_EMAILS)

    def test_no_founder_marketing(self):
        terms = re.compile(r"founder|gründer|inhabergeführt|run by its founder|one-man", re.I)
        for f in CONTENT:
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertIsNone(terms.search(f.read_text(encoding="utf-8")))

    def test_registered_address_is_on_the_legal_pages(self):
        for lang in LANGS:
            for key in ("imprint", "privacy", "company"):
                with self.subTest(key=key, lang=lang):
                    self.assertIn(site.identity.address_line(lang), page_file(site.path(key, lang)).read_text(encoding="utf-8"))

    def test_no_secrets_or_tracking(self):
        pattern = re.compile(r"(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{8,}|googletagmanager|google-analytics|"
                             r"gtag\(|plausible|matomo|hotjar|facebook\.net|localStorage|sessionStorage|document\.cookie", re.I)
        for f in html_files() + [ROOT / "assets/js/site.js"]:
            with self.subTest(str(f.relative_to(ROOT))):
                self.assertIsNone(pattern.search(f.read_text(encoding="utf-8")))

    def test_no_env_files_published(self):
        bad = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and
               (p.name.startswith(".env") or p.suffix in (".pem", ".key"))]
        self.assertEqual(bad, [])


class Analytics(unittest.TestCase):
    """Opt-in reach measurement (Datenschutz 3a): pages load only the consent script; the tracker is never in the HTML,
    so nothing is requested before "Allow". Redirect stubs load nothing (no double counting)."""

    def test_pages_load_only_the_consent_script(self):
        for f in CONTENT:
            with self.subTest(page=str(f.relative_to(ROOT))):
                doc = parse(f)
                srcs = [a.get("src") for a in doc.all("script") if a.get("src")]
                self.assertIn("/assets/js/consent.js", srcs)
                self.assertNotIn(site.UMAMI_SCRIPT, srcs)
                self.assertNotIn("/assets/js/umami-campaign.js", srcs)
                c = next(a for a in doc.all("script") if a.get("src") == "/assets/js/consent.js")
                self.assertEqual(c.get("data-umami-src"), site.UMAMI_SCRIPT)
                self.assertEqual(c.get("data-website-id"), site.UMAMI_WEBSITE_ID)
                self.assertTrue([a for a in doc.all("button") if "data-privacy-settings" in a], "footer privacy settings")
        for f in REDIRECT_FILES:
            self.assertNotIn("consent.js", f.read_text(encoding="utf-8"))

    def test_consent_script_strips_and_gates(self):
        js = (ROOT / "assets/js/consent.js").read_text(encoding="utf-8")
        for needle in ('"exclude-search": "true"', '"exclude-hash": "true"', '"do-not-track": "true"',
                       '"before-send": "lkConsentBeforeSend"', "MAX_AGE_DAYS = 365"):
            self.assertIn(needle, js)
        self.assertNotIn("identify", js)

    def test_campaign_codes_are_plain_codes(self):
        for v in site.CAMPAIGN_CODES.values():
            for code in filter(None, (c.strip() for c in v.split(","))):
                self.assertRegex(code, r"^[a-z0-9][a-z0-9_-]{0,39}$")

    def test_events_carry_only_a_name(self):
        for f in CONTENT:
            for _, a in parse(f).tags:
                if "data-umami-event" in a:
                    self.assertRegex(a["data-umami-event"], r"^[a-z0-9_]{1,40}$")
                    self.assertFalse([k for k in a if k.startswith("data-umami-event-")], "no event properties")


class BusinessCustomerPages(unittest.TestCase):
    """How buying works, international buyers, catalogue access, sourcing requests, FAQ (staged 18 Dec 2026)."""
    KEYS = ("buying", "international", "access", "sourcing", "faq")

    def text(self, key, lang):
        return page_file(site.path(key, lang)).read_text(encoding="utf-8")

    def test_every_page_exists_in_every_language(self):
        for key in self.KEYS:
            for lang in LANGS:
                self.assertTrue(page_file(site.path(key, lang)).exists(), (key, lang))

    def test_faq_answers_all_nineteen_questions_in_every_language(self):
        for lang in LANGS:
            self.assertEqual(self.text("faq", lang).count('<details class="faq__item">'), 19, lang)

    def test_homepage_says_what_customers_can_expect_in_eight_points(self):
        for lang in LANGS:
            page = self.text("home", lang)
            sec = page.split('id="what-to-expect"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(sec.count("<li>"), 8, lang)
            self.assertIn(html_escape(site.b2b.B2B[lang]["launch"]["expect_h"], quote=False), sec)
            self.assertNotRegex(re.sub(r"<[^>]+>", "", sec), r"(?i)certif|zertifi|inspect|blancco|guarantee|garanti[ee]r", lang)

    def test_homepage_opens_with_the_owners_wording_and_both_buttons(self):
        en = re.sub(r"<[^>]+>", "", self.text("home", "en"))       # the brand name is wrapped in a no-translate span
        self.assertIn("Good equipment. Fair prices. Room for you to make a profit.", en)
        self.assertIn("That’s why we started Logical Knight.", en)
        self.assertIn("We’ll see what we can find.", en)
        for lang in LANGS:
            hero = self.text("home", lang).split('class="hero"', 1)[1].split("</section>", 1)[0]
            self.assertIn(site.b2b.PORTAL + "/login", hero, lang)
            self.assertIn(site.b2b.B2B[lang]["access_cta"], hero, lang)
            self.assertIn(f'href="{site.path("sourcing", lang)}"', hero, lang)          # "Tell us what you need"
            self.assertIn(html_escape(site.b2b.B2B[lang]["launch"]["cta2"], quote=False), hero, lang)

    def test_homepage_explains_why_we_started_and_five_buying_steps(self):
        for lang in LANGS:
            page = self.text("home", lang)
            self.assertIn('id="why-we-started"', page, lang)
            self.assertIn('id="what-we-sell"', page, lang)
            steps = page.split('id="how-buying-works"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(steps.count('class="steps__n"'), 5, lang)
            self.assertIn(site.b2b.PORTAL + "/login", steps, lang)
            order = [page.index(f'id="{k}"') for k in ("hero-title", "what-we-sell", "why-we-started", "what-to-expect", "how-buying-works", "contact-us")]
            self.assertEqual(order, sorted(order), lang)                    # who we are, what we sell, why, what we accept, how, contact

    def test_registration_goes_to_the_catalogue_site_only(self):
        for lang in LANGS:
            page = self.text("access", lang)
            self.assertIn(site.b2b.PORTAL + "/register", page)
            self.assertNotIn("<form", page, "the website itself collects no registration data")

    def test_no_stock_delivery_or_payment_promises(self):
        bad = re.compile(r"in stock now|ships? (today|within)|guaranteed delivery|delivery within \\d|\\d+[- ]day (warranty|returns?)|"
                         r"we accept (paypal|visa|mastercard|card)|always the cheapest|lowest prices?", re.I)
        for key in self.KEYS + ("home", "hardware"):
            for lang in LANGS:
                self.assertIsNone(bad.search(self.text(key, lang)), (key, lang))

    def test_homepage_is_hardware_first_and_software_is_only_a_note(self):
        for lang in LANGS:
            page = self.text("home", lang)
            self.assertNotIn('class="division', page, lang)                       # no software sales card on the homepage
            later = page.split('class="section section--flush later"', 1)[1].split("</section>", 1)[0]
            self.assertIn(html_escape(site.b2b.B2B[lang]["launch"]["later_h"], quote=False), later, lang)
            self.assertNotIn("btn", later, lang)
            self.assertLess(page.index('id="what-we-sell"'), page.index('class="section section--flush later"'), lang)
            self.assertIn(site.HELLO, page.split('id="contact-us"', 1)[1].split("</section>", 1)[0], lang)

    def test_prepared_photo_and_owner_slots_render_nothing_until_approved(self):
        self.assertEqual(site.PRODUCT_PHOTOS, [])
        self.assertIsNone(site.OWNER_SECTION)
        for lang in LANGS:
            page = self.text("home", lang)
            self.assertNotIn('class="photos"', page, lang)
            self.assertNotIn('id="owner"', page, lang)
            self.assertNotIn("owner__photo", page, lang)                   # the registered owner's name stays in the legal data only

    def test_home_offers_access_and_sign_in(self):
        for lang in LANGS:
            page = self.text("home", lang)
            self.assertIn(f'href="{site.path("access", lang)}"', page)
            self.assertIn(site.b2b.PORTAL + "/login", page)

    def test_condition_section_on_the_hardware_page(self):
        for lang in LANGS:
            page = self.text("hardware", lang)
            self.assertIn('id="condition"', page)
            sec = page[page.index('id="condition"'):]
            sec = sec[:sec.index("</section>")]
            self.assertEqual(sec.count("<strong>"), len(site.b2b.B2B[lang]["condition"]["items"]), lang)


if __name__ == "__main__":
    unittest.main(verbosity=1)
