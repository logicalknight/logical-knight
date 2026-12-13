"""Builds every page of logicalknight.com from one source, so English, German and Danish always carry the same information and
the same layout. Edit the content here (company pages), in the content_*.py files (Danish: content_da.py) or the company
details in company_identity.py, then run:

    python .github/scripts/build_site.py

The output is plain static HTML for GitHub Pages; there is no build step at publish time, so the generated files are
committed. CI rebuilds and fails if the committed pages differ from this source. The privacy policy texts
are in .github/site/legal/. Not published (dot
directory). Standard library only.
"""

from __future__ import annotations

import math
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

import company_identity as identity
import content_da as da
from content_divisions import (CATALOGUE, CATEGORIES, DEMO_LISTINGS, ENQUIRY_ENDPOINT, GRADES, GRADES_NOTE,
                               GRADES_PROVISIONAL, HARDWARE, HOME2, PUBLISHED_LISTINGS, SOFTWARE)

ROOT = Path(__file__).resolve().parents[2]
LISTINGS = PUBLISHED_LISTINGS   # outputs() switches this and ENQUIRY_ENDPOINT for previews and tests
SITE = "https://logicalknight.com"
LANGS = {"en": "English", "de": "Deutsch", "da": "Dansk"}   # order of the language switch and of every (en, de, da) tuple
LOCALES = {"en": "en_GB", "de": "de_DE", "da": "da_DK"}
PRIVACY_VERSION = "2026-12-13.3"
LEGAL_SRC = ROOT / ".github" / "site" / "legal"

# The approved Logical Knight crest, byte-for-byte as supplied (138 x 134 px, transparent PNG). Never edited, resized
# or re-encoded: all presentation (lockup, persistent seal) is HTML/CSS/SVG around this file. Tests pin the SHA-256.
CREST = "/assets/img/logical-knight-logo.png"
CREST_W, CREST_H = 138, 134

HELLO = "hello@logicalknight.com"
SUPPORT = "support@logicalknight.com"

BRANDS = ("Logical Knight",)

# Opt-in reach measurement with Umami, run by us on the company server (Datenschutz section
# 3a). Pages load only assets/js/consent.js: it asks first and loads the tracker only after "Allow"; rejecting or
# ignoring the notice loads nothing. The website id is public by design. The query string and fragment are stripped
# before anything is sent; assets/js/umami-campaign.js then lets through only the campaign codes listed here
# (1-40 of a-z 0-9 - _). Empty = no campaign code is ever sent.
UMAMI_SCRIPT = "https://stats.logicalknight.com/script.js"
UMAMI_WEBSITE_ID = "45510b01-dd9d-4f28-a8f1-5f013c924c58"
CAMPAIGN_CODES = {"utm-source": "linkedin,youtube,facebook,instagram,tiktok,reddit", "utm-medium": "organic_social",
                  "utm-campaign": ""}


def analytics_tags() -> str:
    codes = "".join(f' data-{k}="{escape(v)}"' for k, v in CAMPAIGN_CODES.items() if v)
    return (f'\n  <script defer src="/assets/js/consent.js" data-umami-src="{UMAMI_SCRIPT}"'
            f' data-website-id="{UMAMI_WEBSITE_ID}" data-domains="logicalknight.com"{codes}></script>')

# Every page, in every language: key -> (English, German, Danish path). The language switch always leads to the same
# page in the other language.
ROUTES = {
    "home": ("/", "/de/", "/da/"),
    "hardware": ("/en/hardware/", "/de/hardware/", "/da/hardware/"),
    "catalogue": ("/en/hardware/catalogue/", "/de/hardware/katalog/", "/da/hardware/katalog/"),
    "software": ("/en/software/", "/de/software/", "/da/software/"),
    "company": ("/en/company/", "/de/unternehmen/", "/da/virksomheden/"),
    "contact": ("/en/contact/", "/de/kontakt/", "/da/kontakt/"),
    "imprint": ("/en/legal-notice/", "/impressum/", "/da/juridiske-oplysninger/"),
    "privacy": ("/en/privacy/", "/datenschutz/", "/da/privatlivspolitik/"),
}
# Older or shorter addresses that must keep working: path -> target.
REDIRECTS = {
    "/en/": "/",
    "/kontakt/": "/de/kontakt/",
    "/contact/": "/en/contact/",
}
HOW_ANCHOR = {"en": "how-we-build", "de": "so-arbeiten-wir", "da": "saadan-arbejder-vi"}


def pick(values, lang: str):
    """The entry for a language from an (en, de, da) tuple."""
    return values[list(LANGS).index(lang)]


def path(key: str, lang: str) -> str:
    return pick(ROUTES[key], lang)


def versions(key: str) -> dict[str, str]:
    return {l: path(key, l) for l in LANGS}


def b(html: str) -> str:
    """Trusted HTML with the brand names protected from page translation."""
    for name in BRANDS:
        html = html.replace(name, f'<span translate="no" class="notranslate">{name}</span>')
    return html


def e(text: str) -> str:
    """Plain text: escaped, brand names protected."""
    return b(escape(text, quote=False))


# --------------------------------------------------------------------------------------------------------------------
# Shared words
# --------------------------------------------------------------------------------------------------------------------

UI = {
    "en": {
        "skip": "Skip to content", "home": "home", "primary": "Main", "menu": "Menu", "lang_label": "Language",
        "nav": [("hardware", "Hardware"), ("software", "Software"), ("company", "Company"), ("contact", "Contact")],
        "cta": "Request a quotation", "tagline": "Refurbished hardware. Practical software.",
        "how": "How we build", "catalogue": "Catalogue", "services": "Software services",
        "f_company": "Company", "f_hardware": "Hardware", "f_software": "Software", "f_legal": "Legal", "privacy": "Privacy",
        "imprint": "Legal notice",
        "rights": "All rights reserved.", "privacy_settings": "Privacy settings", "footer_label": "Footer",
    },
    "de": {
        "skip": "Zum Inhalt", "home": "Startseite", "primary": "Hauptnavigation", "menu": "Menü", "lang_label": "Sprache",
        "nav": [("hardware", "Hardware"), ("software", "Software"), ("company", "Unternehmen"), ("contact", "Kontakt")],
        "cta": "Angebot anfordern", "tagline": "Generalüberholte Hardware. Praktische Software.",
        "how": "So arbeiten wir", "catalogue": "Katalog", "services": "Software-Leistungen",
        "f_company": "Unternehmen", "f_hardware": "Hardware", "f_software": "Software", "f_legal": "Rechtliches", "privacy": "Datenschutz",
        "imprint": "Impressum",
        "rights": "Alle Rechte vorbehalten.", "privacy_settings": "Datenschutz-Einstellungen", "footer_label": "Fußbereich",
    },
}


# --------------------------------------------------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------------------------------------------------

def head(lang: str, title: str, desc: str, canonical: str, alternates: dict[str, str] | None, body_class: str,
         robots: str | None = None, extra: str = "") -> str:
    alt = ""
    if alternates:
        alt = "".join(f'\n  <link rel="alternate" hreflang="{l}" href="{SITE}{p}">' for l, p in alternates.items())
        if "en" in alternates:
            alt += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{alternates["en"]}">'
    robots_meta = f'\n  <meta name="robots" content="{robots}">' if robots else ""
    canonical_link = "" if robots else f'\n  <link rel="canonical" href="{SITE}{canonical}">'
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(desc)}">{robots_meta}{canonical_link}{alt}
  <meta name="theme-color" content="#FFFFFF">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Logical Knight">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:url" content="{SITE}{canonical}">
  <meta property="og:image" content="{SITE}{CREST}">
  <meta property="og:locale" content="{LOCALES[lang]}">
  <meta name="twitter:card" content="summary">
  <link rel="icon" type="image/png" href="{CREST}">
  <link rel="apple-touch-icon" href="{CREST}">
  <link rel="stylesheet" href="/assets/css/tokens.css">
  <link rel="stylesheet" href="/assets/css/site.css">
  <script>document.documentElement.classList.add("js")</script>{extra}{analytics_tags()}
</head>
<body class="{body_class}">
<!--email_off-->
  <a class="skip-link" href="#main">{UI[lang]["skip"]}</a>
'''


def lang_switch(lang: str, hrefs: dict[str, str]) -> str:
    def item(code: str, name: str) -> str:
        if code == lang:
            return f'<span class="lang__item" aria-current="true" lang="{code}" title="{name}">{code.upper()}</span>'
        return f'<a class="lang__item" href="{hrefs[code]}" hreflang="{code}" lang="{code}" aria-label="{name}">{code.upper()}</a>'
    return (f'<div class="lang" role="group" aria-label="{UI[lang]["lang_label"]}">'
            + "".join(item(code, name) for code, name in LANGS.items()) + "</div>")


def brand(lang: str) -> str:
    return (f'<a translate="no" class="brand notranslate" href="{path("home", lang)}" aria-label="Logical Knight, {UI[lang]["home"]}">'
            f'<img src="{CREST}" width="{CREST_W}" height="{CREST_H}" alt=""><span>Logical Knight</span></a>')


def nav_href(key: str, lang: str) -> str:
    if key == "how":
        return f'{path("company", lang)}#{HOW_ANCHOR[lang]}'
    return path(key, lang)


def header(lang: str, current: str | None, hrefs: dict[str, str], cta: tuple[str, str] | None = None) -> str:
    u = UI[lang]
    links = []
    for key, label in u["nav"]:
        cur = ' aria-current="page"' if key == current else ""
        links.append(f'<li><a href="{nav_href(key, lang)}"{cur}>{label}</a></li>')
    cta_label, cta_href = cta or (u["cta"], path("catalogue", lang) + "#quote")
    return f'''  <header class="site-header">
    <div class="container site-header__inner">
      {brand(lang)}
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-toggle__bars" aria-hidden="true"></span><span class="nav-toggle__label">{u["menu"]}</span></button>
      <nav class="site-nav" id="site-nav" aria-label="{u["primary"]}">
        <ul class="site-nav__links">{"".join(links)}</ul>
        {lang_switch(lang, hrefs)}
        <a class="btn btn--primary btn--sm site-nav__cta" href="{cta_href}">{b(cta_label)}</a>
      </nav>
    </div>
  </header>
'''


def footer(lang: str, hrefs: dict[str, str]) -> str:
    u = UI[lang]
    nav = dict(u["nav"])
    company = [(path("company", lang), nav["company"]), (nav_href("how", lang), u["how"]), (path("contact", lang), nav["contact"])]
    hardware = ([(path("hardware", lang), nav["hardware"])] + ([(path("catalogue", lang), u["catalogue"])] if LISTINGS else [])
                + [(path("catalogue", lang) + "#quote", u["cta"])])
    software = [(path("software", lang), u["services"])]
    legal = [(path("imprint", lang), u["imprint"]), (path("privacy", lang), u["privacy"])]

    def group(title: str, items: list[tuple[str, str]]) -> str:
        return f'<div><h2>{title}</h2><ul>' + "".join(f'<li><a href="{h}">{b(t)}</a></li>' for h, t in items) + "</ul></div>"

    return f'''  <footer class="site-footer">
    <div class="container">
      <div class="site-footer__grid">
        <div class="site-footer__brand">
          {brand(lang)}
          <p>{u["tagline"]}</p>
          <p><a href="mailto:{HELLO}">{HELLO}</a></p>
          <p class="site-footer__cvr">{b("Logical Knight")}, {identity.COUNTRY[lang]}<br><strong>{identity.LABELS[lang]["footer"]} {identity.CVR}</strong><br>{identity.cvr_link(lang)}</p>
        </div>
        <nav class="site-footer__nav" aria-label="{u["footer_label"]}">
          {group(u["f_company"], company)}
          {group(u["f_hardware"], hardware)}
          {group(u["f_software"], software)}
          {group(u["f_legal"], legal)}
        </nav>
      </div>
      <div class="site-footer__bottom">
        <p>© <span data-year>2026</span> {b("Logical Knight")}. {u["rights"]} <button type="button" class="linkish js-only" data-privacy-settings>{u["privacy_settings"]}</button></p>
        {lang_switch(lang, hrefs)}
      </div>
    </div>
  </footer>
  <script src="/assets/js/site.js" defer></script>
<!--/email_off-->
</body>
</html>
'''


# The persistent brand seal: one fixed layer in the middle of the viewport on every real page. The approved crest sits
# still in the centre; the inscription ring turns slowly clockwise and the outer geometry slower the other way (CSS).
# Decorative only: hidden from assistive technology, never focusable, never takes pointer events.
SEAL_TEXT = {
    "en": "WE BUILD WITH CARE \u2022 SIMPLE SOFTWARE \u2022 REAL PROBLEMS \u2022 CLEAR SYSTEMS \u2022",
    "de": "MIT SORGFALT GEBAUT \u2022 EINFACHE SOFTWARE \u2022 ECHTE PROBLEME \u2022 KLARE SYSTEME \u2022",
    "da": da.SEAL_TEXT,
}
# Classical Latin, used decoratively: care, clarity, work, trust.
SEAL_MICRO = "CURA \u2022 CLARITAS \u2022 OPUS \u2022 FIDES \u2022 CURA \u2022 CLARITAS \u2022 OPUS \u2022 FIDES \u2022"


def _seal_geometry() -> str:
    """Static SVG pieces in a 400 x 400 view box centred on (200, 200)."""
    def at(r: float, deg: float) -> tuple[float, float]:
        a = math.radians(deg - 90)
        return round(200 + r * math.cos(a), 2), round(200 + r * math.sin(a), 2)

    def ticks(r1: float, r2: float, step: float) -> str:
        return "".join(f'M{x1} {y1}L{x2} {y2}' for d in range(0, 360, int(step))
                       for (x1, y1), (x2, y2) in [(at(r1, d), at(r2, d))])

    def diamond(deg: float) -> str:
        (cx, cy), (ox, oy), (ix, iy) = at(186, deg), at(194, deg), at(178, deg)
        (lx, ly), (rx, ry) = at(186, deg - 1.9), at(186, deg + 1.9)
        return f'M{ox} {oy}L{rx} {ry}L{ix} {iy}L{lx} {ly}Z'

    outer = (f'<path class="seal__arc" d="M{at(197, 20)[0]} {at(197, 20)[1]}A197 197 0 0 1 {at(197, 70)[0]} {at(197, 70)[1]}'
             f'M{at(197, 200)[0]} {at(197, 200)[1]}A197 197 0 0 1 {at(197, 250)[0]} {at(197, 250)[1]}"/>'
             '<circle class="seal__dots" cx="200" cy="200" r="186" pathLength="360"/>'
             f'<path class="seal__fine" d="{ticks(176, 181, 10)}"/>'
             f'<path class="seal__mark" d="{"".join(diamond(d) for d in (0, 90, 180, 270))}"/>')
    inner = (f'<path class="seal__fine" d="{ticks(110, 117, 6)}"/>'
             f'<path class="seal__fine seal__fine--strong" d="{ticks(108, 118, 30)}"/>')
    return outer, inner


def seal(lang: str) -> str:
    outer, inner = _seal_geometry()
    return f'''  <div class="brand-seal" aria-hidden="true">
    <svg class="brand-seal__svg" viewBox="0 0 400 400" focusable="false">
      <defs>
        <path id="lk-seal-ring" d="M200 44a156 156 0 1 1 0 312a156 156 0 1 1 0-312"/>
        <path id="lk-seal-micro" d="M200 75a125 125 0 1 1 0 250a125 125 0 1 1 0-250"/>
      </defs>
      <path class="seal__guide" d="M200 8V392M8 200H392"/>
      <g class="seal__outer">{outer}</g>
      <g class="seal__ring">
        <circle class="seal__line" cx="200" cy="200" r="172"/>
        <circle class="seal__line" cx="200" cy="200" r="143"/>
        <text class="seal__text"><textPath href="#lk-seal-ring" textLength="975" lengthAdjust="spacing">{SEAL_TEXT[lang]}</textPath></text>
        <text class="seal__micro"><textPath href="#lk-seal-micro" textLength="780" lengthAdjust="spacing">{SEAL_MICRO}</textPath></text>
      </g>
      <circle class="seal__disc" cx="200" cy="200" r="104"/>
      <g class="seal__inner">{inner}</g>
    </svg>
    <img class="brand-seal__crest" src="{CREST}" width="{CREST_W}" height="{CREST_H}" alt="">
  </div>
'''


def page(lang: str, key: str, title: str, desc: str, main: str, current: str | None, cta=None) -> str:
    hrefs = versions(key)
    body_class = {"home": "page-home", "imprint": "page-inner page-legal", "privacy": "page-inner page-legal"}.get(key, "page-inner")
    extra = ""
    if key == "home" and lang == "en":      # "/": a visitor whose browser prefers Danish gets the Danish homepage
        extra += f'\n  <script src="/assets/js/language.js" data-da="{path("home", "da")}"></script>'
    if key in ("home", "company", "contact", "imprint"):
        extra += identity.structured_data(lang, SITE, CREST, HELLO, SUPPORT)
    return (head(lang, title, desc, path(key, lang), hrefs, body_class, extra=extra)
            + header(lang, current, hrefs, cta) + seal(lang)
            + main + footer(lang, hrefs))


def page_head(eyebrow: str, h1: str, lede: str, extra: str = "") -> str:
    return f'''    <section class="page-head">
      <div class="container">
        <p class="eyebrow">{eyebrow}</p>
        <h1>{h1}</h1>
        <p class="lede">{lede}</p>{extra}
      </div>
    </section>
'''


# --------------------------------------------------------------------------------------------------------------------
# Homepage
# --------------------------------------------------------------------------------------------------------------------

HOME = {
    "en": {
        "steps": [("Listen", "We start with the people who have the problem, and how the work is done today."),
                  ("Build", "We build the smallest version that really helps. Nothing extra."),
                  ("Test", "Real users try it with real work. That is where we learn the most."),
                  ("Improve", "We fix what is confusing, keep what works, and grow from there.")],
        "company_h": "Small company. Big care.",
        "company": ["Logical Knight is a small, focused software company. We work as a compact team, keep decisions close to the work and move quickly from a useful idea to a working version.",
                    "Moving quickly does not mean rushing. We test what we build and pay attention to the details.",
                    "We do not build software just because it sounds impressive. We build it because someone needs it."],
        "company_cta": "More about the company",
    },
    "de": {
        "steps": [("Zuhören", "Wir beginnen bei den Menschen, die das Problem haben, und bei der Arbeit, wie sie heute läuft."),
                  ("Bauen", "Wir bauen die kleinste Version, die wirklich hilft. Nichts darüber hinaus."),
                  ("Testen", "Echte Nutzer probieren es mit echter Arbeit aus. Dabei lernen wir am meisten."),
                  ("Verbessern", "Wir beheben, was unklar ist, behalten, was funktioniert, und bauen darauf auf.")],
        "company_h": "Kleines Unternehmen. Große Sorgfalt.",
        "company": ["Logical Knight ist ein kleines, fokussiertes Softwareunternehmen. Wir arbeiten als kompaktes Team, halten Entscheidungen nah an der Arbeit und machen aus einer guten Idee schnell eine funktionierende Version.",
                    "Schnell zu arbeiten heißt für uns nicht, nachlässig zu arbeiten. Wir testen, was wir bauen, und achten auf die Details.",
                    "Wir bauen keine Software, nur weil sie beeindruckend klingt. Wir bauen sie, weil jemand sie braucht."],
        "company_cta": "Mehr über das Unternehmen",
    },
}


def steps_list(steps: list[tuple[str, str]], cls: str = "steps") -> str:
    return f'<ol class="{cls}">' + "".join(
        f'<li><span class="steps__n" aria-hidden="true">{i + 1:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>'
        for i, (h, p) in enumerate(steps)) + "</ol>"


def home(lang: str) -> str:
    """The division chooser: Hardware and Software."""
    c, h = HOME2[lang], HOME[lang]
    paras = lambda items: "".join(f"<p>{b(x)}</p>" for x in items)  # noqa: E731

    def division(key: str, title: str, text: str, primary: tuple[str, str], secondary: tuple[str, str], items: list[str]) -> str:
        return f'''        <article class="division division--{key}" data-reveal>
          <h3 class="division__title"><a href="{path(key, lang)}">{title}</a></h3>
          <p class="division__text">{e(text)}</p>
          <ul class="division__tags">{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>
          <p class="btn-row"><a class="btn btn--primary" href="{primary[1]}">{primary[0]}</a> <a class="btn btn--secondary" href="{secondary[1]}">{secondary[0]}</a></p>
        </article>'''
    hw = division("hardware", c["hw_h"], c["hw"], (c["hw_cta1"], path("catalogue", lang)) if LISTINGS else (UI[lang]["cta"], path("catalogue", lang)), (c["hw_cta2"], path("hardware", lang)),
                  [pick(CATEGORIES[k], lang) for k in CATEGORIES])
    sw = division("software", c["sw_h"], c["sw"], (c["sw_cta1"], path("software", lang)), (c["sw_cta2"], path("contact", lang)),
                  [t for t, _ in SOFTWARE[lang]["services"]])
    main = f'''  <main id="main">
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero__bg" aria-hidden="true"></div>
      <div class="container hero__inner">
        <p class="hero__word notranslate" translate="no">Logical Knight</p>
        <h1 id="hero-title">{c["h1"]}</h1>
        <p class="lede">{b(c["lede"])}</p>
        <p class="btn-row btn-row--center">
          <a class="btn btn--primary" href="{path("hardware", lang)}">{c["hw_h"]}</a>
          <a class="btn btn--primary" href="{path("software", lang)}">{c["sw_h"]}</a>
        </p>
      </div>
    </section>

    <section class="section" aria-labelledby="divisions-title">
      <div class="container">
        <div class="section-intro" data-reveal><h2 id="divisions-title" class="h-xl">{c["divisions_h"]}</h2></div>
        <div class="divisions">
{hw}
{sw}
        </div>
      </div>
    </section>

    <section class="section section--tint" aria-labelledby="quote-title">
      <div class="container">
        <div class="section-intro" data-reveal>
          <h2 id="quote-title" class="h-xl">{c["quote_h"]}</h2>
          <p class="lede">{c["quote_lede"]}</p>
        </div>
        <div data-reveal>{steps_list(quote_steps(lang))}</div>
      </div>
    </section>

    <section class="section company-band" aria-labelledby="company-title">
      <div class="container company-band__inner" data-reveal>
        <h2 id="company-title" class="h-xl">{h["company_h"]}</h2>
        <div class="prose prose--lg">{paras(h["company"][1:])}</div>
        <p><a class="link-arrow" href="{path("company", lang)}">{h["company_cta"]}</a></p>
      </div>
    </section>
  </main>
'''
    return page(lang, "home", c["title"], c["desc"], main, None)


# --------------------------------------------------------------------------------------------------------------------
# Hardware division
# --------------------------------------------------------------------------------------------------------------------

def grade_list(lang: str) -> str:
    note = f'<p class="note note--provisional" role="note">{GRADES_NOTE[lang]}</p>' if GRADES_PROVISIONAL else ""
    return '<dl class="grades">' + "".join(
        f'<div><dt><span class="grade grade--{g}">{g}</span> {label[lang]}</dt><dd>{text[lang]}</dd></div>'
        for g, (label, text) in GRADES.items()) + "</dl>" + note


def quote_steps(lang: str) -> list[tuple[str, str]]:
    how = HARDWARE[lang]["how"]
    return how if LISTINGS else [(how[0][0], HARDWARE[lang]["how0_nolist"])] + how[1:]


def hardware(lang: str) -> str:
    c = HARDWARE[lang]
    cat = path("catalogue", lang)
    cats = '<ul class="cats">' + "".join(
        f'<li><a href="{cat}?category={k}">{pick(names, lang)}</a></li>' for k, names in CATEGORIES.items()) + "</ul>"
    extra = (f'\n        <p class="btn-row"><a class="btn btn--primary" href="{cat}">{c["cta1"]}</a>'
             f' <a class="btn btn--secondary" href="{cat}#quote">{c["cta2"]}</a></p>') if LISTINGS else (
             f'\n        <p class="btn-row"><a class="btn btn--primary" href="{cat}">{c["cta2"]}</a></p>')
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], c["lede"], extra)}
    <section class="section section--flush" aria-labelledby="cats-title">
      <div class="container split">
        <h2 id="cats-title" class="h-lg">{c["cats_h"]}</h2>
        <div class="split__body">{cats}</div>
      </div>
    </section>

    <section class="section" id="grades" aria-labelledby="grades-title">
      <div class="container split">
        <div><h2 id="grades-title" class="h-lg">{c["grades_h"]}</h2><p class="lede">{c["grades_lede"]}</p></div>
        <div class="split__body">{grade_list(lang)}</div>
      </div>
    </section>

    <section class="section" aria-labelledby="how-title">
      <div class="container">
        <div class="section-intro"><h2 id="how-title" class="h-lg">{c["how_h"]}</h2></div>
        {steps_list(quote_steps(lang))}
        <p class="note">{c["note"]}</p>
      </div>
    </section>

    <section class="section" aria-labelledby="who-title">
      <div class="container split">
        <h2 id="who-title" class="h-lg">{c["who_h"]}</h2>
        <ul class="split__body ticks ticks--lg">{"".join(f"<li>{x}</li>" for x in c["who"])}</ul>
      </div>
    </section>

{closing(c["closing_h"], c["closing"], (c["cta2"], cat + "#quote"), (c["cta1"], cat) if LISTINGS else None)}
  </main>
'''
    return page(lang, "hardware", c["title"], c["desc"], main, "hardware")


def listing_card(item: dict, lang: str) -> str:
    """One catalogue entry: model facts only. No price, stock, grade availability, warranty or delivery promise."""
    c = CATALOGUE[lang]
    cat_name = pick(CATEGORIES[item["category"]], lang)
    specs = item["specs"].get(lang) or item["specs"]["en"]
    demo = f' <span class="tag tag--demo">{c["demo_tag"]}</span>' if item.get("demo") else ""
    num = (lambda v: re.sub(r"(\d)\.(\d)", r"\1,\2", v)) if lang != "en" else (lambda v: v)  # noqa: E731
    label = lambda row: da.TECH_LABELS.get(row[0], row[0]) if lang == "da" else row[0 if lang == "en" else 1]  # noqa: E731
    tech = [(label(row), num(row[-1])) for row in item.get("tech", [])]
    haystack = " ".join([item["code"], item["brand"], item["model"], specs, cat_name] + [v for _, v in tech]).lower()
    facts = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in tech)
    return f'''          <li class="listing" data-code="{escape(item["code"])}" data-category="{item["category"]}" data-brand="{escape(item["brand"])}" data-search="{escape(haystack)}" data-name="{escape(item["brand"] + " " + item["model"])}">
            <p class="listing__cat">{cat_name}{demo}</p>
            <h3 class="listing__name">{escape(item["brand"])} {escape(item["model"])}</h3>
            <p class="listing__specs">{escape(specs)}</p>
            <dl class="listing__facts" aria-label="{c["tech"]}">
              {facts}
              <div><dt>{c["code"]}</dt><dd><code>{escape(item["code"])}</code></dd></div>
            </dl>
            <p><button class="btn btn--secondary btn--sm js-only" type="button" data-add data-added-label="{c["added"]}">{c["add"]}<span class="sr-only">: {escape(item["brand"])} {escape(item["model"])}</span></button></p>
          </li>'''


def catalogue(lang: str, listings: list[dict] | None = None) -> str:
    c = CATALOGUE[lang]
    items = LISTINGS if listings is None else listings
    if not items:                        # no approved listings yet: categories and a free-text request
        c = {**c, **c["nolist"]}
    opt = lambda v, t: f'<option value="{escape(v)}">{escape(t)}</option>'  # noqa: E731
    cat_opts = opt("", c["all"]) + "".join(opt(k, pick(n, lang)) for k, n in CATEGORIES.items())
    brand_opts = opt("", c["all"]) + "".join(opt(x, x) for x in sorted({i["brand"] for i in items}))
    demo_note = f'<p class="note note--demo" role="note">{c["demo"]}</p>' if any(i.get("demo") for i in items) else ""
    req = f' <span class="field__opt">({c["optional"]})</span>'
    data = (f'data-to="{HELLO}" data-subject="{escape(c["subject"])}" data-subject-from="{escape(c["subject_from"])}" '
            f'data-count="{escape(c["count"])}" data-qty="{escape(c["qty"])}" data-grade="{escape(c["want_grade"])}" '
            f'data-any-grade="{escape(c["any_grade"])}" data-remove="{escape(c["remove"])}" '
            f'data-err-company="{escape(c["err_company"])}" data-err-items="{escape(c["err_items"])}" '
            f'data-err-email="{escape(c["err_email"])}" data-err-send="{escape(c["err_send"])}" data-ok="{escape(c["ok"])}" '
            f'data-sending="{escape(c["sending"])}" data-lang="{lang}" data-grades="{" ".join(GRADES)}" '
            + " ".join(f'data-label-{k}="{escape(v)}"' for k, v in c["labels"].items()))
    cats = "".join(f'<li><a href="?category={k}#quote" data-category-name="{escape(pick(n, lang))}">{pick(n, lang)}</a></li>' for k, n in CATEGORIES.items())
    body = f'''        <h2 class="h-lg section-title">{c["cats_h"]}</h2>
        <ul class="cats">{cats}</ul>''' if not items else f'''        <form class="filters js-only" role="search" aria-label="{c["search"]}">
          <div class="field"><label for="q">{c["search"]}</label><input id="q" name="q" type="search" placeholder="{c["search_ph"]}" autocomplete="off"></div>
          <div class="field"><label for="f-category">{c["category"]}</label><select id="f-category" name="category">{cat_opts}</select></div>
          <div class="field"><label for="f-brand">{c["brand"]}</label><select id="f-brand" name="brand">{brand_opts}</select></div>
          <p class="filters__meta"><span class="filters__count" role="status" aria-live="polite"></span> <button class="linkish" type="reset">{c["reset"]}</button></p>
        </form>
        <ul class="listings">
{chr(10).join(listing_card(i, lang) for i in items)}
        </ul>
        <p class="listings__none" hidden>{c["none"]}</p>'''
    chosen = f'<div class="quote__items" aria-live="polite"><p class="quote__empty">{c["quote_empty"]}</p><ul></ul></div>' if items else ""
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], c["lede"], demo_note)}
    <section class="section section--flush" aria-label="{c["eyebrow"]}">
      <div class="container catalogue" {data}>
{body}
      </div>
    </section>

    <section class="section" id="quote" aria-labelledby="quote-title">
      <div class="container contact">
        <div class="contact__form">
          <h2 id="quote-title" class="h-md">{c["quote_h"]}</h2>
          <p class="nojs-only">{c["nojs"]} <a href="mailto:{HELLO}">{HELLO}</a>.</p>
          <form class="quote js-only" data-endpoint="{escape(ENQUIRY_ENDPOINT)}" novalidate>
            {chosen}
            <div class="field"><label for="r-company">{c["company"]}</label><input id="r-company" name="company" type="text" autocomplete="organization" maxlength="160" required></div>
            <div class="field"><label for="r-name">{c["name"]}{req}</label><input id="r-name" name="name" type="text" autocomplete="name" maxlength="120"></div>
            <div class="field"><label for="r-email">{c["email"]}{"" if ENQUIRY_ENDPOINT else req}</label><input id="r-email" name="email" type="email" autocomplete="email" maxlength="254"{" required" if ENQUIRY_ENDPOINT else ""}></div>
            <div class="field"><label for="r-phone">{c["phone"]}{req}</label><input id="r-phone" name="phone" type="tel" autocomplete="tel" maxlength="40"></div>
            <div class="field field--hp" aria-hidden="true"><label for="r-website">{c["hp"]}</label><input id="r-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
            <div class="field"><label for="r-country">{c["country"]}{req}</label><input id="r-country" name="country" type="text" autocomplete="country-name" maxlength="80"></div>
            <div class="field"><label for="r-message">{c["message"]}{req if items else ""}</label><textarea id="r-message" name="message" rows="{4 if items else 6}" maxlength="1500"{"" if items else " required"} aria-describedby="r-message-hint"></textarea><p class="field__hint" id="r-message-hint">{c["message_hint"]}</p></div>
            <p class="field__error" role="alert" hidden></p>
            <p><button class="btn btn--primary" type="submit" data-umami-event="quote_compose_click">{c["submit_api"] if ENQUIRY_ENDPOINT else c["submit"]}</button></p>
            <p class="field__hint">{c["how_api"] if ENQUIRY_ENDPOINT else c["how"]}</p>
            <p class="compose__sent" role="status" hidden>{c["sent"]} <a href="mailto:{HELLO}">{HELLO}</a>.</p>
          </form>
        </div>
        <div class="contact__side">
          <h2 class="h-sm">{c["grades_h"]}</h2>
          {grade_list(lang)}
          <p class="fineprint">{HARDWARE[lang]["note"]}</p>
        </div>
      </div>
    </section>
    <script src="/assets/js/catalogue.js" defer></script>
  </main>
'''
    return page(lang, "catalogue", c["title"], c["desc"], main, "hardware")


# --------------------------------------------------------------------------------------------------------------------
# Software division
# --------------------------------------------------------------------------------------------------------------------

def software(lang: str) -> str:
    c = SOFTWARE[lang]
    services = '<ul class="ruled">' + "".join(f"<li><h3>{e(h)}</h3><p>{e(p)}</p></li>" for h, p in c["services"]) + "</ul>"
    extra = (f'\n        <p class="btn-row"><a class="btn btn--primary" href="{path("contact", lang)}">{c["cta1"]}</a>'
             f' <a class="btn btn--secondary" href="#how">{c["cta2"]}</a></p>')
    main = f'''  <main id="main">
{page_head(c["eyebrow"], e(c["h1"]), b(c["lede"]), extra)}
    <section class="section section--flush" aria-labelledby="services-title">
      <div class="container">
        <h2 id="services-title" class="h-lg section-title">{c["services_h"]}</h2>
        {services}
      </div>
    </section>

    <section class="section" id="how" aria-labelledby="how-title">
      <div class="container">
        <div class="section-intro"><h2 id="how-title" class="h-lg">{c["how_h"]}</h2><p class="lede">{c["how_lede"]}</p></div>
        {steps_list(HOME[lang]["steps"])}
      </div>
    </section>

{closing(c["closing_h"], c["closing"], (c["cta1"], path("contact", lang)))}
  </main>
'''
    return page(lang, "software", c["title"], c["desc"], main, "software")


# --------------------------------------------------------------------------------------------------------------------
# Company
# --------------------------------------------------------------------------------------------------------------------

COMPANY = {
    "en": {
        "title": "Company · Logical Knight",
        "desc": "Who Logical Knight is, why the company exists and how it builds focused software for real business problems.",
        "eyebrow": "Company",
        "h1": "A small company for real work.",
        "lede": "Logical Knight supplies refurbished business hardware and builds practical software for small and growing businesses. We look for real problems and solve them carefully.",
        "why_h": "Why we exist",
        "why": ["A lot of important work still runs on spreadsheets, e-mail and memory. Large software is often too broad, too expensive or too hard to change for one specific job. So people end up working around their tools instead of with them.",
                "We think there is room for software that does one job well, explains itself, and is honest about what it does and does not do."],
        "care_h": "Problems we care about",
        "care": ["Work that is done by hand, again and again.", "Information spread over files, inboxes and binders.",
                 "Records that must be right, and must be easy to show.", "Data that nobody fully trusts yet."],
        "team_h": "Small team. Short paths.",
        "team": ["We work as a small, focused team. The people working on a project stay close to the problem and to the work, so decisions are quick and requirements become working software without layers of delay.",
                 "We move quickly, but not carelessly. We keep the scope clear, test what we build and improve what matters."],
        "principles_h": "What good software should do",
        "principles": [("Useful before impressive", "A tool should save time or prevent mistakes from the first week. Features that only look good in a demo can wait."),
                       ("Clear over complicated", "Plain words, clear screens, no surprises. If something needs a manual to understand, we have more work to do."),
                       ("Human control where it matters", "Software can check, sort and point things out. Important decisions stay with people, and changes stay visible."),
                       ("Build, test, learn", "Early versions go to real users. We listen, and the solution grows from real use, not from guesses.")],
        "how_h": "How we build",
        "how_lede": "Projects start small, go to real users early, and get better from what we learn.",
        "details_h": "Company details",
        "cta_h": "Have a problem worth solving?",
        "cta_text": "Tell us what is not working. We read every message and reply by e-mail.",
        "cta": "Describe your project", "cta2": "Request a hardware quotation",
    },
    "de": {
        "title": "Unternehmen · Logical Knight",
        "desc": "Wer Logical Knight ist, warum es das Unternehmen gibt und wie daraus gezielte Software für echte Probleme im Arbeitsalltag entsteht.",
        "eyebrow": "Unternehmen",
        "h1": "Ein kleines Unternehmen für echte Arbeit.",
        "lede": "Logical Knight liefert generalüberholte Hardware für Unternehmen und entwickelt praktische Software für kleine und wachsende Unternehmen. Wir suchen echte Probleme und lösen sie mit Sorgfalt.",
        "why_h": "Warum es uns gibt",
        "why": ["Viel wichtige Arbeit läuft noch über Tabellen, E-Mails und das Gedächtnis einzelner Menschen. Große Software ist für eine bestimmte Aufgabe oft zu breit, zu teuer oder zu schwer anzupassen. Also arbeiten viele um ihre Werkzeuge herum statt mit ihnen.",
                "Wir glauben: Es gibt Platz für Software, die eine Aufgabe gut erledigt, sich selbst erklärt und ehrlich sagt, was sie kann und was nicht."],
        "care_h": "Probleme, die uns interessieren",
        "care": ["Arbeit, die immer wieder von Hand erledigt wird.", "Informationen, verteilt auf Dateien, Postfächer und Ordner.",
                 "Nachweise, die stimmen müssen und sich leicht vorzeigen lassen sollen.", "Daten, denen noch niemand ganz traut."],
        "team_h": "Kleines Team. Kurze Wege.",
        "team": ["Wir arbeiten als kleines, fokussiertes Team. Die Menschen, die an einem Projekt arbeiten, bleiben nah am Problem und an der täglichen Arbeit. So können wir schnell entscheiden und aus guten Ideen ohne lange Wege funktionierende Software machen.",
                 "Wir arbeiten schnell, aber nicht nachlässig. Wir halten den Umfang klar, testen, was wir bauen, und verbessern, was wirklich zählt."],
        "principles_h": "Was gute Software leisten sollte",
        "principles": [("Nützlich vor beeindruckend", "Ein Werkzeug soll ab der ersten Woche Zeit sparen oder Fehler verhindern. Was nur in einer Vorführung gut aussieht, kann warten."),
                       ("Klar statt kompliziert", "Einfache Worte, klare Bildschirme, keine Überraschungen. Braucht etwas ein Handbuch, haben wir noch Arbeit vor uns."),
                       ("Der Mensch entscheidet, wo es darauf ankommt", "Software kann prüfen, sortieren und auf etwas hinweisen. Wichtige Entscheidungen bleiben bei Menschen, und Änderungen bleiben sichtbar."),
                       ("Bauen, testen, lernen", "Frühe Versionen gehen an echte Nutzer. Wir hören zu, und die Lösung wächst aus echter Nutzung, nicht aus Vermutungen.")],
        "how_h": "So arbeiten wir",
        "how_lede": "Projekte fangen klein an, kommen früh zu echten Nutzern und werden mit dem besser, was wir dabei lernen.",
        "details_h": "Angaben zum Unternehmen",
        "cta_h": "Haben Sie ein Problem, das sich zu lösen lohnt?",
        "cta_text": "Schildern Sie uns, was nicht funktioniert. Wir lesen jede Nachricht und antworten per E-Mail.",
        "cta": "Projekt beschreiben", "cta2": "Hardware-Angebot anfordern",
    },
}


def company_details(lang: str) -> str:
    """The official details (company_identity.py) as a list, used on the company page and the legal notice."""
    return '<dl class="contact__list company-details">' + "".join(
        f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in identity.rows(lang, HELLO, SUPPORT)) + "</dl>"


def company(lang: str) -> str:
    c = COMPANY[lang]
    paras = lambda items: "".join(f"<p>{b(x)}</p>" for x in items)  # noqa: E731
    principles = '<ul class="ruled">' + "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in c["principles"]) + "</ul>"
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], b(c["lede"]))}
    <section class="section section--flush" aria-labelledby="why-title">
      <div class="container split">
        <h2 id="why-title" class="h-lg">{c["why_h"]}</h2>
        <div class="split__body prose prose--lg">{paras(c["why"])}</div>
      </div>
    </section>

    <section class="section" aria-labelledby="care-title">
      <div class="container split">
        <h2 id="care-title" class="h-lg">{c["care_h"]}</h2>
        <ul class="split__body ticks ticks--lg">{"".join(f"<li>{x}</li>" for x in c["care"])}</ul>
      </div>
    </section>

    <section class="section" aria-labelledby="team-title">
      <div class="container split">
        <h2 id="team-title" class="h-lg">{c["team_h"]}</h2>
        <div class="split__body prose prose--lg">{paras(c["team"])}</div>
      </div>
    </section>

    <section class="section" aria-labelledby="principles-title">
      <div class="container">
        <h2 id="principles-title" class="h-lg section-title">{c["principles_h"]}</h2>
        {principles}
      </div>
    </section>

    <section class="section" id="{HOW_ANCHOR[lang]}" aria-labelledby="how-title">
      <div class="container">
        <div class="section-intro">
          <h2 id="how-title" class="h-lg">{c["how_h"]}</h2>
          <p class="lede">{c["how_lede"]}</p>
        </div>
        {steps_list(HOME[lang]["steps"])}
      </div>
    </section>

    <section class="section" id="company-details" aria-labelledby="details-title">
      <div class="container split">
        <h2 id="details-title" class="h-lg">{c["details_h"]}</h2>
        <div class="split__body">{company_details(lang)}</div>
      </div>
    </section>

{closing(c["cta_h"], c["cta_text"], (c["cta"], path("contact", lang)), (c["cta2"], path("catalogue", lang) + "#quote"))}
  </main>
'''
    return page(lang, "company", c["title"], c["desc"], main, "company")


def closing(h: str, text: str, primary: tuple[str, str], secondary: tuple[str, str] | None = None) -> str:
    sec = f' <a class="btn btn--secondary" href="{secondary[1]}">{b(secondary[0])}</a>' if secondary else ""
    return f'''    <section class="section closing" aria-labelledby="closing-title">
      <div class="container closing__inner">
        <h2 id="closing-title" class="h-lg">{h}</h2>
        <p class="lede">{b(text)}</p>
        <p class="btn-row btn-row--center"><a class="btn btn--primary" href="{primary[1]}">{b(primary[0])}</a>{sec}</p>
      </div>
    </section>'''


# --------------------------------------------------------------------------------------------------------------------
# Contact
# --------------------------------------------------------------------------------------------------------------------

CONTACT = {
    "en": {
        "title": "Tell us about your project · Logical Knight",
        "desc": "Describe your software project to Logical Knight: what you need, your requirements and the result you want. Or write to hello@logicalknight.com.",
        "eyebrow": "Contact",
        "h1": "Tell us about your project.",
        "lede": "We build software to your requirements. Describe the project, what the software has to do and what should be better afterwards. A few sentences are enough to start.",
        "form_h": "Describe your project",
        "name": "Your name", "company": "Company", "optional": "optional",
        "problem": "Your project and requirements",
        "problem_hint": "For example: every week we copy delivery notes into three spreadsheets. We need one application for five people, connected to our accounting.",
        "outcome": "What result do you want?",
        "submit": "Open in my e-mail app",
        "how": "This opens your e-mail app with your message filled in. Nothing is sent from this page; it reaches us only when you press send there. We reply to the address you send from.",
        "how_api": "Your message goes directly to our team. We reply by e-mail.",
        "ok": "Thank you. Your message has been received under reference {ref}. We reply by e-mail.",
        "sent": "Your e-mail app should open now. If it does not, write to us directly at",
        "subject": "Software project", "subject_from": "from",
        "labels": {"name": "Name", "company": "Company", "problem": "Project and requirements", "outcome": "Desired result"},
        "err_problem": "Please describe your project briefly.",
        "nojs": "Write to us at",
        "next_h": "What happens next",
        "next": ["We read your message and reply by e-mail.",
                 "If we have questions about the requirements, we ask them first.",
                 "If we can help, you receive a written offer. If we cannot, we say so."],
        "also_h": "Also welcome",
        "also": "Specialist knowledge, consultants and possible partners. Write to the same address.",
        "direct_h": "Write to us directly",
        "direct": [("General enquiries", f'<a href="mailto:{HELLO}">{HELLO}</a>'),
                   ("Support for existing customers", f'<a href="mailto:{SUPPORT}">{SUPPORT}</a>'),
                   ("Hardware quotations", '<a href="/en/hardware/catalogue/#quote">Request a quotation</a>')],
        "privacy": "How we handle e-mail is described in the <a href=\"/en/privacy/#contact\">privacy policy</a>.",
    },
    "de": {
        "title": "Beschreiben Sie Ihr Projekt · Logical Knight",
        "desc": "Beschreiben Sie Logical Knight Ihr Softwareprojekt: was Sie brauchen, Ihre Anforderungen und das gewünschte Ergebnis. Oder schreiben Sie an hello@logicalknight.com.",
        "eyebrow": "Kontakt",
        "h1": "Beschreiben Sie Ihr Projekt.",
        "lede": "Wir entwickeln Software nach Ihren Anforderungen. Beschreiben Sie das Projekt, was die Software können muss und was danach besser sein soll. Für den Anfang genügen ein paar Sätze.",
        "form_h": "Projekt beschreiben",
        "name": "Ihr Name", "company": "Unternehmen", "optional": "optional",
        "problem": "Ihr Projekt und Ihre Anforderungen",
        "problem_hint": "Zum Beispiel: Jede Woche tippen wir Lieferscheine in drei Tabellen ab. Wir brauchen eine Anwendung für fünf Personen, verbunden mit unserer Buchhaltung.",
        "outcome": "Welches Ergebnis wünschen Sie sich?",
        "submit": "In meinem E-Mail-Programm öffnen",
        "how": "Damit öffnet sich Ihr E-Mail-Programm mit Ihrer Nachricht. Von dieser Seite wird nichts gesendet; die Nachricht erreicht uns erst, wenn Sie dort auf Senden klicken. Wir antworten an die Adresse, von der Sie schreiben.",
        "how_api": "Ihre Nachricht geht direkt an unser Team. Wir antworten per E-Mail.",
        "ok": "Vielen Dank. Ihre Nachricht ist unter der Nummer {ref} eingegangen. Wir antworten per E-Mail.",
        "sent": "Ihr E-Mail-Programm sollte sich jetzt öffnen. Falls nicht, schreiben Sie uns direkt an",
        "subject": "Softwareprojekt", "subject_from": "von",
        "labels": {"name": "Name", "company": "Unternehmen", "problem": "Projekt und Anforderungen", "outcome": "Gewünschtes Ergebnis"},
        "err_problem": "Bitte beschreiben Sie kurz Ihr Projekt.",
        "nojs": "Schreiben Sie uns an",
        "next_h": "Wie es weitergeht",
        "next": ["Wir lesen Ihre Nachricht und antworten per E-Mail.",
                 "Haben wir Fragen zu den Anforderungen, stellen wir sie zuerst.",
                 "Wenn wir helfen können, erhalten Sie ein schriftliches Angebot. Wenn nicht, sagen wir es Ihnen."],
        "also_h": "Ebenfalls willkommen",
        "also": "Fachwissen, Beraterinnen und Berater und mögliche Partner. Schreiben Sie an dieselbe Adresse.",
        "direct_h": "Direkt schreiben",
        "direct": [("Allgemeine Anfragen", f'<a href="mailto:{HELLO}">{HELLO}</a>'),
                   ("Support für bestehende Kunden", f'<a href="mailto:{SUPPORT}">{SUPPORT}</a>'),
                   ("Hardware-Angebote", '<a href="/de/hardware/katalog/#quote">Angebot anfordern</a>')],
        "privacy": "Wie wir mit E-Mails umgehen, steht in der <a href=\"/datenschutz/#kontakt\">Datenschutzerklärung</a>.",
    },
}


def contact(lang: str) -> str:
    c = CONTACT[lang]
    opt = f' <span class="field__opt">({c["optional"]})</span>'
    data = (f'data-to="{HELLO}" data-subject="{escape(c["subject"])}" data-subject-from="{escape(c["subject_from"])}" '
            f'data-err-problem="{escape(c["err_problem"])}" '
            + " ".join(f'data-label-{k}="{escape(v)}"' for k, v in c["labels"].items()))
    api = ""
    if ENQUIRY_ENDPOINT:                 # wording of the send button and messages is shared with the quotation form
        q = CATALOGUE[lang]
        data += (f' data-endpoint="{escape(ENQUIRY_ENDPOINT)}" data-lang="{lang}" data-err-company="{escape(q["err_company"])}"'
                 f' data-err-email="{escape(q["err_email"])}" data-err-send="{escape(q["err_send"])}"'
                 f' data-ok="{escape(c["ok"])}" data-sending="{escape(q["sending"])}"')
        api = f'''
            <div class="field"><label for="f-email">{q["email"]}</label><input id="f-email" name="email" type="email" autocomplete="email" maxlength="254" required></div>
            <div class="field field--hp" aria-hidden="true"><label for="f-website">{q["hp"]}</label><input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>'''
    direct = "".join(f"<div><dt>{b(k)}</dt><dd>{v}</dd></div>" for k, v in c["direct"])
    t = identity.LABELS[lang]
    direct += (f'<div><dt>{COMPANY[lang]["details_h"]}</dt><dd>{b("Logical Knight")}, {identity.COUNTRY[lang]}<br>{t["cvr"]} <strong>{identity.CVR}</strong><br>'
               f'{identity.cvr_link(lang)}</dd></div>')
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], b(c["lede"]))}
    <section class="section section--flush" aria-labelledby="form-title">
      <div class="container contact">
        <div class="contact__form">
          <h2 id="form-title" class="h-md">{c["form_h"]}</h2>
          <p class="nojs-only">{c["nojs"]} <a href="mailto:{HELLO}">{HELLO}</a>.</p>
          <form class="compose js-only" {data} novalidate>
            <div class="field">
              <label for="f-name">{c["name"]}{opt}</label>
              <input id="f-name" name="name" type="text" autocomplete="name" maxlength="120">
            </div>
            <div class="field">
              <label for="f-company">{c["company"]}{"" if ENQUIRY_ENDPOINT else opt}</label>
              <input id="f-company" name="company" type="text" autocomplete="organization" maxlength="160"{" required" if ENQUIRY_ENDPOINT else ""}>
            </div>{api}
            <div class="field">
              <label for="f-problem">{c["problem"]}</label>
              <textarea id="f-problem" name="problem" rows="6" required maxlength="1350" aria-describedby="f-problem-hint"></textarea>
              <p class="field__hint" id="f-problem-hint">{c["problem_hint"]}</p>
            </div>
            <div class="field">
              <label for="f-outcome">{c["outcome"]}{opt}</label>
              <textarea id="f-outcome" name="outcome" rows="3" maxlength="450"></textarea>
            </div>
            <p class="field__error" role="alert" hidden></p>
            <p><button class="btn btn--primary" type="submit" data-umami-event="contact_compose_click">{CATALOGUE[lang]["submit_api"] if ENQUIRY_ENDPOINT else c["submit"]}</button></p>
            <p class="field__hint">{c["how_api"] if ENQUIRY_ENDPOINT else c["how"]}</p>
            <p class="compose__sent" role="status" hidden>{c["sent"]} <a href="mailto:{HELLO}">{HELLO}</a>.</p>
          </form>
        </div>
        <div class="contact__side">
          <h2 class="h-sm">{c["next_h"]}</h2>
          <ul class="ticks">{"".join(f"<li>{x}</li>" for x in c["next"])}</ul>
          <h2 class="h-sm">{c["also_h"]}</h2>
          <p>{c["also"]}</p>
          <h2 class="h-sm">{c["direct_h"]}</h2>
          <dl class="contact__list">{direct}</dl>
          <p class="fineprint">{c["privacy"]}</p>
        </div>
      </div>
    </section>
  </main>
'''
    return page(lang, "contact", c["title"], c["desc"], main, "contact")


# --------------------------------------------------------------------------------------------------------------------
# Legal pages, one per language. Company details come from company_identity.py, the privacy texts from .github/site/legal.
# --------------------------------------------------------------------------------------------------------------------

IMPRINT = {
    "en": {"title": "Legal notice · Logical Knight", "desc": "Legal notice of Logical Knight: registered company details, CVR number, management and contact.",
           "h1": "Legal notice", "lede": "Provider of this website and of the services offered under logicalknight.com.", "details_h": "Company details",
           "verify_h": "Check our registration", "verify": "Every Danish company is listed in the public company register (CVR), run by the Danish Business Authority (Erhvervsstyrelsen). Search for our CVR number there to check our details.",
           "other": "In other languages"},
    "de": {"title": "Impressum · Logical Knight", "desc": "Impressum von Logical Knight: eingetragene Unternehmensdaten, CVR-Nummer, Leitung und Kontakt.",
           "h1": "Impressum", "lede": "Anbieter dieser Website und der unter logicalknight.com angebotenen Leistungen.", "details_h": "Angaben zum Unternehmen",
           "verify_h": "Registrierung prüfen", "verify": "Jedes dänische Unternehmen steht im öffentlichen Unternehmensregister (CVR), das die dänische Behörde Erhvervsstyrelsen führt. Suchen Sie dort nach unserer CVR-Nummer, um unsere Angaben zu prüfen.",
           "other": "In anderen Sprachen"},
    "da": {"title": "Juridiske oplysninger · Logical Knight", "desc": "Juridiske oplysninger om Logical Knight: registrerede virksomhedsoplysninger, CVR-nummer, ledelse og kontakt.",
           "h1": "Juridiske oplysninger", "lede": "Udbyder af denne hjemmeside og af de ydelser, der tilbydes på logicalknight.com.", "details_h": "Virksomhedsoplysninger",
           "verify_h": "Kontrollér vores registrering", "verify": "Alle danske virksomheder står i Det Centrale Virksomhedsregister (CVR), som Erhvervsstyrelsen driver. Søg på vores CVR-nummer for at kontrollere oplysningerne.",
           "other": "På andre sprog"},
}
PRIVACY = {
    "en": {"title": "Privacy policy · Logical Knight", "desc": "How Logical Knight processes personal data: website, analytics, e-mail, enquiries and applications.",
           "controller": "{name}, owned by {owner}, CVR number {cvr}, {address}, e-mail {hello}.", "note": "Nothing is sent from the page itself. "},
    "de": {"title": "Datenschutzerklärung · Logical Knight", "desc": "Wie Logical Knight personenbezogene Daten verarbeitet: Website, Reichweitenmessung, E-Mail, Anfragen und Anwendungen.",
           "controller": "{name}, Inhaberin {owner}, CVR-Nummer {cvr}, {address}, E-Mail {hello}.", "note": "Die Seite selbst sendet nichts. "},
    "da": {"title": "Privatlivspolitik · Logical Knight", "desc": "Sådan behandler Logical Knight personoplysninger: hjemmeside, statistik, e-mail, forespørgsler og programmer.",
           "controller": "{name}, ejet af {owner}, CVR-nummer {cvr}, {address}, e-mail {hello}.", "note": "Selve siden sender intet. "},
}
# Sections that older links (the applications, former bilingual pages) point to on the German addresses.
OLD_ANCHORS = {"imprint": ("legal-notice",), "privacy": ("privacy-policy", "reach", "contact", "questions", "applications")}


def legal_page(key: str, lang: str, title: str, desc: str, body: str) -> str:
    links = " · ".join(f'<a href="{path(key, l)}" hreflang="{l}" lang="{l}">{name}</a>' for l, name in LANGS.items() if l != lang)
    old = "".join(f'<span id="{a}"></span>' for a in OLD_ANCHORS[key]) if lang == "de" else ""
    main = f'''  <main id="main">
    <section class="section legal">
      <div class="container narrow legal__body">
{body}
<p class="fineprint">{old}{IMPRINT[lang]["other"]}: {links}</p>
      </div>
    </section>
  </main>
'''
    return page(lang, key, title, desc, main, None)


def imprint(lang: str) -> str:
    c = IMPRINT[lang]
    return legal_page("imprint", lang, c["title"], c["desc"], f'''<h1>{c["h1"]}</h1>
<p>{c["lede"]}</p>
<h2>{c["details_h"]}</h2>
{company_details(lang)}
<h2>{c["verify_h"]}</h2>
<p>{c["verify"]} {identity.cvr_link(lang)}.</p>''')


def privacy(lang: str) -> str:
    c = PRIVACY[lang]
    body = (LEGAL_SRC / f"privacy-{lang}.html").read_text(encoding="utf-8")
    protect = lambda s: f'<span translate="no" class="notranslate">{s}</span>'  # noqa: E731
    controller = c["controller"].format(name=protect(identity.NAME), owner=protect(identity.OWNER), cvr=identity.CVR, address=identity.address_line(lang),
                                        hello=f'<a href="mailto:{HELLO}">{HELLO}</a>')
    if ENQUIRY_ENDPOINT:         # section 4b applies only when the forms send to our server
        form, body = (LEGAL_SRC / f"privacy-form-{lang}.html").read_text(encoding="utf-8"), re.sub(r"(<h2 id=\"(?:contact|kontakt)\">[^\n]*\n<p>)[^{]*\{\{FORM_NOTE\}\}", r"\1", body)
    else:
        form = ""
    for mark, value in (("{{CONTROLLER}}", controller), ("{{VERSION}}", PRIVACY_VERSION), ("{{FORM_NOTE}}", c["note"]), ("{{FORM}}", form)):
        if body.count(mark) != (0 if ENQUIRY_ENDPOINT and mark == "{{FORM_NOTE}}" else 1):
            raise ValueError(f"privacy policy {lang}: {mark}")
        body = body.replace(mark, value)
    return legal_page("privacy", lang, c["title"], c["desc"], body.rstrip())


# --------------------------------------------------------------------------------------------------------------------
# 404 and redirects
# --------------------------------------------------------------------------------------------------------------------

def not_found() -> str:
    main = f'''  <main id="main">
    <section class="section notfound">
      <div class="container narrow notfound__inner">
        <h1 class="h-lg">This page does not exist.</h1>
        <p class="lede">It may have moved or been retired. Try the <a href="/">homepage</a>, our <a href="/en/hardware/">hardware</a> or our <a href="/en/software/">software services</a>.</p>
        <h2 class="h-md" lang="de">Diese Seite gibt es nicht.</h2>
        <p class="lede" lang="de">Vielleicht ist sie umgezogen oder wurde eingestellt. Zur <a href="/de/">Startseite</a>, zu unserer <a href="/de/hardware/">Hardware</a> oder zu unseren <a href="/de/software/">Software-Leistungen</a>.</p>
        <h2 class="h-md" lang="da">Siden findes ikke.</h2>
        <p class="lede" lang="da">Måske er den flyttet eller nedlagt. Gå til <a href="/da/">forsiden</a>, vores <a href="/da/hardware/">hardware</a> eller vores <a href="/da/software/">softwareydelser</a>.</p>
      </div>
    </section>
  </main>
'''
    return (head("en", "Page not found · Logical Knight", "This page does not exist.", "/404.html", None, "page-inner",
                 robots="noindex") + header("en", None, versions("home")) + seal("en") + main + footer("en", versions("home")))


def redirect(target: str) -> str:
    # Campaign links to an old or short address keep their approved codes (and nothing else): umami-campaign.js filters
    # with the same list as the analytics tag, redirect.js then replaces the address. The meta refresh is the fallback.
    codes = "".join(f' data-{k}="{escape(v)}"' for k, v in CAMPAIGN_CODES.items() if v)
    return f'''<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Logical Knight</title><meta name="robots" content="noindex">
<script src="/assets/js/umami-campaign.js"{codes}></script>
<script src="/assets/js/redirect.js" data-target="{target}"></script>
<link rel="canonical" href="{SITE}{target}"><meta http-equiv="refresh" content="0; url={target}"></head>
<body><p><a href="{target}"><span translate="no" class="notranslate">Logical Knight</span></a></p></body>
</html>
'''


def sitemap() -> str:
    urls = []
    for key in ROUTES:
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}"/>' for l, p in versions(key).items())
        alt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{path(key, "en")}"/>'
        urls += [f"  <url><loc>{SITE}{p}</loc>{alt}</url>" for p in versions(key).values()]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


# --------------------------------------------------------------------------------------------------------------------

for _name, _texts in {"UI": UI, "HOME": HOME, "HOME2": HOME2, "HARDWARE": HARDWARE, "CATALOGUE": CATALOGUE, "SOFTWARE": SOFTWARE,
                      "COMPANY": COMPANY, "CONTACT": CONTACT, "GRADES_NOTE": GRADES_NOTE}.items():
    _texts["da"] = getattr(da, _name)
for _g, (_label, _text) in da.GRADES.items():
    GRADES[_g][0]["da"], GRADES[_g][1]["da"] = _label, _text


def outputs(listings: list[dict] | None = None, endpoint: str | None = None) -> dict[str, str]:
    """Every generated file: path relative to the site root -> content. listings: catalogue entries from
    erpnext_bridge.py (default: PUBLISHED_LISTINGS); endpoint: enquiry relay (default: ENQUIRY_ENDPOINT)."""
    global LISTINGS, ENQUIRY_ENDPOINT
    saved = LISTINGS, ENQUIRY_ENDPOINT
    LISTINGS = LISTINGS if listings is None else listings
    ENQUIRY_ENDPOINT = ENQUIRY_ENDPOINT if endpoint is None else endpoint
    try:
        return _outputs()
    finally:
        LISTINGS, ENQUIRY_ENDPOINT = saved


def _outputs() -> dict[str, str]:
    out: dict[str, str] = {}

    def at(p: str, html: str) -> None:
        out[(p.strip("/") + "/index.html").lstrip("/")] = html

    builders = {"home": home, "hardware": hardware, "catalogue": catalogue, "software": software, "company": company, "contact": contact,
                 "imprint": imprint, "privacy": privacy}
    for key, build in builders.items():
        for lang in LANGS:
            at(path(key, lang), build(lang))
    for p, target in REDIRECTS.items():
        at(p, redirect(target))
    out["404.html"] = not_found()
    out["sitemap.xml"] = sitemap()
    return {k: re.sub(r"[ \t]+\n", "\n", v) for k, v in out.items()}


def main() -> None:
    import argparse
    import json
    a = argparse.ArgumentParser(description="Builds the site. Without options: the published pages, in place.")
    a.add_argument("--listings", type=Path, help="approved ERPNext listings (JSON), see erpnext_bridge.py")
    a.add_argument("--demo", action="store_true", help="demonstration listings (preview only, needs --out)")
    a.add_argument("--endpoint", help="enquiry relay URL (preview only, needs --out)")
    a.add_argument("--out", type=Path, help="write a complete preview copy of the site to this new directory")
    o = a.parse_args()
    if (o.demo or o.endpoint) and not o.out:
        a.error("--demo and --endpoint are for previews: add --out DIR")
    target = ROOT
    if o.out:
        import shutil
        if o.out.exists():
            a.error(f"{o.out} exists already")
        shutil.copytree(ROOT, o.out, ignore=shutil.ignore_patterns(".git", ".github"))
        target = o.out
    listings = DEMO_LISTINGS if o.demo else json.loads(o.listings.read_text(encoding="utf-8")) if o.listings else None
    for rel, text in outputs(listings, o.endpoint).items():
        p = target / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", rel)


if __name__ == "__main__":
    main()
