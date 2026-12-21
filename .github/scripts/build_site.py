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

import re
from html import escape
from pathlib import Path
from urllib.parse import quote

import company_identity as identity
import content_b2b as b2b
import content_da as da
from content_divisions import (CATALOGUE, CATEGORIES, DEMO_LISTINGS, ENQUIRY_ENDPOINT, GRADES, GRADES_NOTE,
                               GRADES_PROVISIONAL, HARDWARE, HOME2, PUBLISHED_LISTINGS, SOFTWARE)

ROOT = Path(__file__).resolve().parents[2]
LISTINGS = PUBLISHED_LISTINGS   # outputs() switches this and ENQUIRY_ENDPOINT for previews and tests
SITE = "https://logicalknight.com"
LANGS = {"en": "English", "de": "Deutsch", "da": "Dansk"}   # order of the language switch and of every (en, de, da) tuple
LOCALES = {"en": "en_GB", "de": "de_DE", "da": "da_DK"}
PRIVACY_VERSION = "2026-12-14.2"
LEGAL_SRC = ROOT / ".github" / "site" / "legal"

# Approved logo, used exactly as supplied and only scaled by CSS; tests pin its SHA-256. The older crest file stays
# so existing links to it keep working, but no page uses it.
CREST = "/assets/img/logical-knight.webp"
CREST_W, CREST_H = 1584, 1446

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
    "buying": ("/en/how-buying-works/", "/de/so-kaufen-sie/", "/da/saadan-koeber-du/"),
    "international": ("/en/international-buyers/", "/de/internationale-kaeufer/", "/da/internationale-koebere/"),
    "access": ("/en/request-access/", "/de/zugang-anfragen/", "/da/anmod-om-adgang/"),
    "sourcing": ("/en/sourcing-requests/", "/de/beschaffungsanfragen/", "/da/indkoebsforespoergsler/"),
    "faq": ("/en/faq/", "/de/fragen/", "/da/spoergsmaal/"),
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
        "nav": [("hardware", "Hardware"), ("buying", "How buying works"), ("software", "Software"), ("company", "Company"), ("contact", "Contact")],
        "cta": "Request a quotation", "tagline": "Refurbished hardware for resellers.", "contact_q": "Ask a question",
        "how": "How we build", "catalogue": "Catalogue", "services": "Software services (coming later)",
        "f_company": "Company", "f_hardware": "Hardware", "f_software": "Software", "f_legal": "Legal", "privacy": "Privacy",
        "imprint": "Legal notice",
        "rights": "All rights reserved.", "privacy_settings": "Privacy settings", "footer_label": "Footer",
    },
    "de": {
        "skip": "Zum Inhalt", "home": "Startseite", "primary": "Hauptnavigation", "menu": "Menü", "lang_label": "Sprache",
        "nav": [("hardware", "Hardware"), ("buying", "So kaufen Sie"), ("software", "Software"), ("company", "Unternehmen"), ("contact", "Kontakt")],
        "cta": "Angebot anfordern", "tagline": "Generalüberholte Hardware für Wiederverkäufer.", "contact_q": "Frage stellen",
        "how": "So arbeiten wir", "catalogue": "Katalog", "services": "Software-Leistungen (kommt später)",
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
  <link rel="icon" type="image/webp" href="{CREST}">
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
    cta_label, cta_href = cta or (b2b.B2B[lang]["access_cta"], path("access", lang))
    return f'''  <header class="site-header">
    <div class="container site-header__inner">
      {brand(lang)}
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-toggle__bars" aria-hidden="true"></span><span class="nav-toggle__label">{u["menu"]}</span></button>
      <nav class="site-nav" id="site-nav" aria-label="{u["primary"]}">
        <ul class="site-nav__links">{"".join(links)}</ul>
        {lang_switch(lang, hrefs)}
        <a class="site-nav__login" href="{b2b.PORTAL}/login">{b2b.B2B[lang]["login"]}</a>
        <a class="btn btn--primary btn--sm site-nav__cta" href="{cta_href}">{b(cta_label)}</a>
      </nav>
    </div>
  </header>
'''


def footer(lang: str, hrefs: dict[str, str]) -> str:
    u = UI[lang]
    nav = dict(u["nav"])
    company = [(path("company", lang), nav["company"]), (nav_href("how", lang), u["how"]), (path("contact", lang), nav["contact"])]
    x = b2b.B2B[lang]
    hardware = ([(path("hardware", lang), nav["hardware"]), (path("buying", lang), x["nav_buying"])] + ([(path("catalogue", lang), u["catalogue"])] if LISTINGS else [])
                + [(path("international", lang), x["international"]), (path("sourcing", lang), x["sourcing"]), (path("faq", lang), x["faq"]),
                   (path("access", lang), x["access_cta"]), (path("catalogue", lang) + "#quote", u["cta"])])
    software = [(path("software", lang), u["services"])]
    legal = [(path("imprint", lang), u["imprint"]), (path("privacy", lang), u["privacy"])]

    def group(title: str, items: list[tuple[str, str]]) -> str:
        return f'<div><h2>{title}</h2><ul>' + "".join(f'<li><a href="{h}">{b(t)}</a></li>' for h, t in items) + "</ul></div>"

    return f'''  <footer class="site-footer">
    <div class="container">
      <div class="site-footer__grid">
        <div class="site-footer__brand">
          <p class="site-footer__name">{b("Logical Knight")}</p>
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


def page(lang: str, key: str, title: str, desc: str, main: str, current: str | None, cta=None) -> str:
    hrefs = versions(key)
    body_class = {"home": "page-home", "imprint": "page-inner page-legal", "privacy": "page-inner page-legal"}.get(key, "page-inner")
    extra = ""
    if key == "home" and lang == "en":      # "/": a visitor whose browser prefers Danish gets the Danish homepage
        extra += f'\n  <script src="/assets/js/language.js" data-da="{path("home", "da")}"></script>'
    if key in ("home", "company", "contact", "imprint"):
        extra += identity.structured_data(lang, SITE, CREST, HELLO, SUPPORT)
    return (head(lang, title, desc, path(key, lang), hrefs, body_class, extra=extra)
            + header(lang, current, hrefs, cta)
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
        "company_h": "Who’s behind Logical Knight?",
        "company": ["Logical Knight is a small business based in Sønderborg, Denmark. We want our customers to understand what they are buying, what is included and what they are paying for. If you have a question about a quotation or a software project, email us directly."],
        "company_cta": "More about the company",
    },
    "de": {
        "steps": [("Zuhören", "Wir beginnen bei den Menschen, die das Problem haben, und bei der Arbeit, wie sie heute läuft."),
                  ("Bauen", "Wir bauen die kleinste Version, die wirklich hilft. Nichts darüber hinaus."),
                  ("Testen", "Echte Nutzer probieren es mit echter Arbeit aus. Dabei lernen wir am meisten."),
                  ("Verbessern", "Wir beheben, was unklar ist, behalten, was funktioniert, und bauen darauf auf.")],
        "company_h": "Wer steckt hinter Logical Knight?",
        "company": ["Logical Knight ist ein kleines Unternehmen mit Sitz in Sønderborg, Dänemark. Unsere Kunden sollen wissen, was sie kaufen, was enthalten ist und wofür sie bezahlen. Bei Fragen zu einem Angebot oder einem Softwareprojekt schreiben Sie uns direkt."],
        "company_cta": "Mehr über das Unternehmen",
    },
}


def steps_list(steps: list[tuple[str, str]], cls: str = "steps") -> str:
    if cls == "steps" and len(steps) == 5:
        cls = "steps steps--five"            # one row of five on wide screens, not four and one
    elif cls == "steps" and len(steps) == 6:
        cls = "steps steps--six"             # two rows of three, not four and two
    return f'<ol class="{cls}">' + "".join(
        f'<li><span class="steps__n" aria-hidden="true">{i + 1:02d}</span><h3>{e(h)}</h3>{f"<p>{e(p)}</p>" if p else ""}</li>'
        for i, (h, p) in enumerate(steps)) + "</ol>"


# Prepared, empty until real material is supplied and approved by the owner (21 Dec 2026). Nothing renders while empty:
# no placeholder images, stock photos or invented people.
PRODUCT_PHOTOS: list[tuple[str, dict]] = []       # ("/assets/img/products/<file>.webp", {"en": alt, "de": alt, "da": alt}), own photos only
OWNER_SECTION: dict | None = None                 # {"photo": "/assets/img/<file>.webp", "w": .., "h": .., "en": {"h": .., "text": [..]}, "de": .., "da": ..}


def _photos(lang: str) -> str:
    if not PRODUCT_PHOTOS:
        return ""
    return '<div class="photos">' + "".join(f'<figure><img src="{src}" alt="{e(alt[lang])}" loading="lazy"></figure>' for src, alt in PRODUCT_PHOTOS) + "</div>"


def _owner(lang: str) -> str:
    o = OWNER_SECTION
    if not o or lang not in o:
        return ""
    return f'''
    <section class="section" id="owner" aria-labelledby="owner-title">
      <div class="container split" data-reveal>
        <img class="owner__photo" src="{o["photo"]}" width="{o["w"]}" height="{o["h"]}" alt="">
        <div class="split__body"><h2 id="owner-title" class="h-lg">{e(o[lang]["h"])}</h2><div class="prose">{"".join(f"<p>{e(x)}</p>" for x in o[lang]["text"])}</div></div>
      </div>
    </section>
'''


def home(lang: str) -> str:
    """Hardware first (owner, 21 Dec 2026): who we are, what we sell, why we exist, what we accept, how to buy, contact."""
    c, x = HOME2[lang], b2b.B2B[lang]
    L = x["launch"]
    mail = lambda s: e(s).replace(HELLO, f'<a href="mailto:{HELLO}">{HELLO}</a>')  # noqa: E731
    main = f'''  <main id="main">
    <section class="hero" aria-labelledby="hero-title">
      <div class="container hero__inner">
        <img class="lk-master" src="{CREST}" alt="" width="{CREST_W}" height="{CREST_H}">
        <p class="hero__word notranslate" translate="no">Logical Knight</p>
        <h1 id="hero-title">{e(L["h1"])}</h1>
        <div class="hero__text">{"".join(f'<p class="lede">{e(t)}</p>' for t in L["lede"])}</div>
        <p class="btn-row btn-row--center">
          <a class="btn btn--primary" href="{path("access", lang)}">{x["access_cta"]}</a>
          <a class="btn btn--secondary" href="{path("sourcing", lang)}">{e(L["cta2"])}</a>
        </p>
        <p class="hero__signin"><a href="{b2b.PORTAL}/login">{x["buying"]["signin"]}</a></p>
      </div>
    </section>

    <section class="section" id="what-we-sell" aria-labelledby="range-title">
      <div class="container split" data-reveal>
        <div><h2 id="range-title" class="h-lg">{e(L["range_h"])}</h2><p>{e(L["range_lede"])}</p></div>
        <div class="split__body">
          <ul class="range">{"".join(f"<li>{e(r)}</li>" for r in L["range"])}</ul>
          <p class="muted-note">{e(L["range_note"])} <a class="link-arrow" href="{path("catalogue", lang)}">{c["hw_cta1"] if LISTINGS else UI[lang]["cta"]}</a></p>
          {_photos(lang)}
        </div>
      </div>
    </section>

    <section class="section section--tint" id="why-we-started" aria-labelledby="started-title">
      <div class="container company-band__inner" data-reveal>
        <h2 id="started-title" class="h-xl">{e(L["started_h"])}</h2>
        <div class="prose prose--lg">{"".join(f"<p>{e(t)}</p>" for t in L["started"])}</div>
      </div>
    </section>

    <section class="section" id="what-to-expect" aria-labelledby="expect-title">
      <div class="container split" data-reveal>
        <div><h2 id="expect-title" class="h-lg">{e(L["expect_h"])}</h2></div>
        <ul class="split__body ticks">{"".join(f"<li>{e(t)}</li>" for t in L["expect"])}</ul>
      </div>
    </section>

    <section class="section section--tint" id="how-buying-works" aria-labelledby="quote-title">
      <div class="container">
        <div class="section-intro" data-reveal><h2 id="quote-title" class="h-xl">{e(L["steps_h"])}</h2></div>
        <div data-reveal>{steps_list(L["steps"])}</div>
        <p class="btn-row btn-row--center"><a class="btn btn--primary" href="{path("access", lang)}">{x["access_cta"]}</a> <a class="btn btn--secondary" href="{b2b.PORTAL}/login">{x["login"]}</a></p>
      </div>
    </section>

    <section class="section" id="ordering-more" aria-labelledby="volume-title">
      <div class="container company-band__inner" data-reveal>
        <h2 id="volume-title" class="h-xl">{e(L["volume_h"])}</h2>
        <div class="prose prose--lg">{"".join(f"<p>{e(t)}</p>" for t in L["volume"])}</div>
      </div>
    </section>
{_owner(lang)}
    <section class="section company-band" id="contact-us" aria-labelledby="company-title">
      <div class="container company-band__inner" data-reveal>
        <h2 id="company-title" class="h-xl">{b(L["company_h"])}</h2>
        <div class="prose prose--lg"><p>{b(mail(L["company"]))}</p></div>
        <p class="btn-row"><a class="btn btn--secondary" href="{path("contact", lang)}">{e(L["contact_cta"])}</a> <a class="link-arrow" href="{path("company", lang)}">{HOME[lang]["company_cta"]}</a></p>
      </div>
    </section>

    <section class="section section--flush later" aria-labelledby="later-title">
      <div class="container">
        <p><strong id="later-title">{e(L["later_h"])}:</strong> {e(L["later"])} <a href="{path("software", lang)}">{e(L["later_link"])}</a></p>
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

{condition_section(lang)}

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


# --------------------------------------------------------------------------------------------------------------------
# Business customer pages (content_b2b.py)
# --------------------------------------------------------------------------------------------------------------------

def condition_section(lang: str) -> str:
    c = b2b.B2B[lang]["condition"]
    items = "".join(f"<li><strong>{e(h)}</strong> {e(p)}</li>" for h, p in c["items"])
    return f'''    <section class="section" id="condition" aria-labelledby="condition-title">
      <div class="container split">
        <div><h2 id="condition-title" class="h-lg">{c["h"]}</h2><p class="lede">{e(c["lede"])}</p></div>
        <ul class="split__body facts">{items}</ul>
      </div>
    </section>'''


def _buttons(lang: str) -> str:
    x = b2b.B2B[lang]
    return (f'\n        <p class="btn-row"><a class="btn btn--primary" href="{path("access", lang)}">{x["access_cta"]}</a>'
            f' <a class="btn btn--secondary" href="{b2b.PORTAL}/login">{x["buying"]["signin"]}</a></p>')


def buying(lang: str) -> str:
    x = b2b.B2B[lang]
    c = x["buying"]
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], e(c["lede"]), _buttons(lang))}
    <section class="section section--flush" aria-label="{e(c["h1"])}">
      <div class="container">
        {steps_list(c["steps"], "steps steps--many")}
      </div>
    </section>

    <section class="section" aria-labelledby="source-title">
      <div class="container split">
        <h2 id="source-title" class="h-lg">{c["source_h"]}</h2>
        <div class="split__body prose">{"".join(f"<p>{e(p)}</p>" for p in c["source"])}</div>
      </div>
    </section>

{closing(x["access_cta"], x["home_resale"], (x["access_cta"], path("access", lang)), (c["signin"], b2b.PORTAL + "/login"))}
  </main>
'''
    return page(lang, "buying", c["title"], c["desc"], main, "buying")


def international(lang: str) -> str:
    x = b2b.B2B[lang]
    c = x["international_page"]
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], e(c["paras"][0]))}
    <section class="section section--flush" aria-label="{e(c["h1"])}">
      <div class="container prose prose--lg">{"".join(f"<p>{e(p)}</p>" for p in c["paras"][1:])}</div>
    </section>

    <section class="section" aria-labelledby="info-title">
      <div class="container split">
        <h2 id="info-title" class="h-lg">{c["info_h"]}</h2>
        <ul class="split__body ticks ticks--lg">{"".join(f"<li>{e(i)}</li>" for i in c["info"])}</ul>
      </div>
    </section>

{closing(x["access_cta"], x["home_resale"], (x["access_cta"], path("access", lang)), (UI[lang]["cta"], path("catalogue", lang) + "#quote"))}
  </main>
'''
    return page(lang, "international", c["title"], c["desc"], main, None)


def access(lang: str) -> str:
    x = b2b.B2B[lang]
    c = x["access"]
    who = "".join(f'<li><h3>{e(h)}</h3><p>{e(p)}</p></li>' for h, p in c["who"])
    extra = (f'\n        <p class="btn-row"><a class="btn btn--primary" href="{b2b.PORTAL}/register">{c["button"]}</a>'
             f' <a class="btn btn--secondary" href="{b2b.PORTAL}/login">{c["signin"]}</a></p>')
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], e(c["lede"]), extra)}
    <section class="section section--flush" aria-labelledby="what-title">
      <div class="container split">
        <h2 id="what-title" class="h-lg">{c["what_h"]}</h2>
        <div class="split__body"><ul class="ticks ticks--lg">{"".join(f"<li>{e(i)}</li>" for i in c["what"])}</ul><p class="note">{e(c["after"])}</p></div>
      </div>
    </section>

    <section class="section" aria-labelledby="whowe-title">
      <div class="container">
        <div class="section-intro"><h2 id="whowe-title" class="h-lg">{c["who_h"]}</h2></div>
        <ul class="cards-plain">{who}</ul>
      </div>
    </section>
  </main>
'''
    return page(lang, "access", c["title"], c["desc"], main, None, (c["button"], b2b.PORTAL + "/register"))


def sourcing(lang: str) -> str:
    x = b2b.B2B[lang]
    c = x["sourcing_page"]
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], e(c["paras"][0]))}
    <section class="section section--flush" aria-labelledby="fields-title">
      <div class="container split">
        <div><p class="lede">{e(c["paras"][1])}</p><h2 id="fields-title" class="h-lg">{c["fields_h"]}</h2></div>
        <ul class="split__body ticks ticks--lg">{"".join(f"<li>{e(i)}</li>" for i in c["fields"])}</ul>
      </div>
    </section>

    <section class="section" aria-label="{e(c["h1"])}">
      <div class="container prose">
        <p>{e(c["customers"])}</p>
        <p class="btn-row"><a class="btn btn--primary" href="{b2b.PORTAL}/sourcing">{c["cta_portal"]}</a></p>
        <p>{e(c["others"])}</p>
        <p class="btn-row"><a class="btn btn--secondary" href="{path("catalogue", lang)}#quote">{c["cta_form"]}</a> <a class="btn btn--secondary" href="{path("access", lang)}">{x["access_cta"]}</a></p>
      </div>
    </section>
  </main>
'''
    return page(lang, "sourcing", c["title"], c["desc"], main, None)


def faq(lang: str) -> str:
    x = b2b.B2B[lang]
    c = x["faq_page"]
    items = "".join(f'<details class="faq__item"><summary>{e(q)}</summary><p>{b(e(a))}</p></details>' for q, a in c["qa"])
    main = f'''  <main id="main">
{page_head(c["eyebrow"], c["h1"], e(c["lede"]))}
    <section class="section section--flush" aria-label="{e(c["h1"])}">
      <div class="container faq">{items}</div>
    </section>

{closing(x["access_cta"], x["home_resale"], (x["access_cta"], path("access", lang)), (UI[lang]["nav"][-1][1], path("contact", lang)))}
  </main>
'''
    return page(lang, "faq", c["title"], c["desc"], main, None)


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
    extra = f'\n        <p class="notice"><strong>{c["coming"]}.</strong> {e(c["coming_text"])}</p>'   # no sales call until it opens
    main = f'''  <main id="main">
{page_head(c["eyebrow"] + " · " + c["coming"], e(c["h1"]), b(c["lede"]), extra)}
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

  </main>
'''
    return page(lang, "software", c["title"], c["desc"], main, "software")


# --------------------------------------------------------------------------------------------------------------------
# Company
# --------------------------------------------------------------------------------------------------------------------

COMPANY = {
    "en": {
        "title": "Company · Logical Knight",
        "desc": "Logical Knight is a small business in Sønderborg, Denmark. We source used and refurbished business hardware for resellers and companies, in Africa and elsewhere.",
        "eyebrow": "Company",
        "h1": "About Logical Knight",
        "lede": "Logical Knight is a small business in Sønderborg, Denmark. We source used and refurbished laptops, smartphones, desktops and tablets for resellers and companies, in Africa and elsewhere. Sometimes the latest model makes sense; often a slightly older one does the job just as well for much less.",
        "why_h": "Why we exist",
        "why": ["Good used equipment is not hard to find in Europe. Finding it at a price that still works after transport, import charges and local costs is harder.",
                "We compare offers, check what comes with each device and tell you plainly what you are buying, so you can work out whether it makes sense for your market before you commit."],
        "care_h": "What we care about",
        "care": ["Descriptions that match the device you receive.", "Prices that leave room for the business reselling them.",
                 "Terms agreed in writing before anyone pays.", "A straight answer when something isn’t available."],
        "team_h": "Small business, direct contact",
        "team": ["You deal with us directly. The person who answers your e-mail is the one who prepares your quotation.",
                 "We would rather tell you that we can’t get something than promise what we can’t deliver."],
        "principles_h": "Software, later: what it should do",
        "principles": [("Useful before impressive", "A tool should save time or prevent mistakes from the first week. Features that only look good in a demo can wait."),
                       ("Clear over complicated", "Plain words, clear screens, no surprises. If something needs a manual to understand, we have more work to do."),
                       ("Human control where it matters", "Software can check, sort and point things out. Important decisions stay with people, and changes stay visible."),
                       ("Build, test, learn", "Early versions go to real users. We listen, and the solution grows from real use, not from guesses.")],
        "how_h": "How we build",
        "how_lede": "Our software services are not open yet. When they are, projects will start small, go to real users early and improve from what we learn.",
        "details_h": "Company details",
        "cta_h": "Looking for hardware?",
        "cta_text": "Send us the models and quantities you need. We reply by e-mail.",
        "cta": "Describe your project", "cta2": "Request a hardware quotation",
    },
    "de": {
        "title": "Unternehmen · Logical Knight",
        "desc": "Logical Knight ist ein kleines Unternehmen in Sønderborg, Dänemark. Wir beschaffen gebrauchte und generalüberholte Hardware für Wiederverkäufer und Unternehmen, in Afrika und anderswo.",
        "eyebrow": "Unternehmen",
        "h1": "Über Logical Knight",
        "lede": "Logical Knight ist ein kleines Unternehmen in Sønderborg, Dänemark. Wir beschaffen gebrauchte und generalüberholte Laptops, Smartphones, Desktop-PCs und Tablets für Wiederverkäufer und Unternehmen, in Afrika und anderswo. Manchmal ist das neueste Modell sinnvoll; oft erfüllt ein etwas älteres die Aufgabe genauso gut und kostet deutlich weniger.",
        "why_h": "Warum es uns gibt",
        "why": ["Gute gebrauchte Geräte sind in Europa nicht schwer zu finden. Schwieriger ist ein Preis, der nach Transport, Einfuhrabgaben und den Kosten vor Ort noch passt.",
                "Wir vergleichen Angebote, prüfen, was zu jedem Gerät gehört, und sagen Ihnen klar, was Sie kaufen. So können Sie rechnen, ob es sich für Ihren Markt lohnt, bevor Sie sich festlegen."],
        "care_h": "Was uns wichtig ist",
        "care": ["Beschreibungen, die zum gelieferten Gerät passen.", "Preise, die dem Wiederverkäufer Spielraum lassen.",
                 "Bedingungen, die schriftlich vereinbart sind, bevor jemand zahlt.", "Eine klare Antwort, wenn etwas nicht verfügbar ist."],
        "team_h": "Kleines Unternehmen, direkter Kontakt",
        "team": ["Sie haben direkt mit uns zu tun. Wer Ihre E-Mail beantwortet, erstellt auch Ihr Angebot.",
                 "Wir sagen Ihnen lieber, dass wir etwas nicht bekommen, als etwas zu versprechen, das wir nicht liefern können."],
        "principles_h": "Software, später: was sie leisten sollte",
        "principles": [("Nützlich vor beeindruckend", "Ein Werkzeug soll ab der ersten Woche Zeit sparen oder Fehler verhindern. Was nur in einer Vorführung gut aussieht, kann warten."),
                       ("Klar statt kompliziert", "Einfache Worte, klare Bildschirme, keine Überraschungen. Braucht etwas ein Handbuch, haben wir noch Arbeit vor uns."),
                       ("Der Mensch entscheidet, wo es darauf ankommt", "Software kann prüfen, sortieren und auf etwas hinweisen. Wichtige Entscheidungen bleiben bei Menschen, und Änderungen bleiben sichtbar."),
                       ("Bauen, testen, lernen", "Frühe Versionen gehen an echte Nutzer. Wir hören zu, und die Lösung wächst aus echter Nutzung, nicht aus Vermutungen.")],
        "how_h": "So arbeiten wir",
        "how_lede": "Unsere Software-Leistungen sind noch nicht geöffnet. Wenn es so weit ist, fangen Projekte klein an, kommen früh zu echten Nutzern und werden mit dem besser, was wir dabei lernen.",
        "details_h": "Angaben zum Unternehmen",
        "cta_h": "Sie suchen Hardware?",
        "cta_text": "Senden Sie uns Modelle und Stückzahlen. Wir antworten per E-Mail.",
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
{page_head(c["eyebrow"], b(c["h1"]), b(c["lede"]))}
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

{closing(c["cta_h"], c["cta_text"], (c["cta2"], path("catalogue", lang) + "#quote"), (UI[lang]["contact_q"], path("contact", lang)))}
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
        "title": "Contact · Logical Knight",
        "desc": "Ask about a product, a quantity, a quotation or your account. We reply by e-mail.",
        "eyebrow": "Contact",
        "h1": "Write to us",
        "lede": "Ask about a product, a quantity, a quotation or your account. We read every message and reply by e-mail. Please leave out personal details about your own customers.",
        "form_h": "Your message",
        "name": "Your name", "company": "Company", "optional": "optional",
        "problem": "Your message",
        "problem_hint": "For example: we’re looking for 30 iPhone 13, grade A or B. Can you get them, and roughly what would they cost?",
        "outcome": "Anything else we should know?",
        "submit": "Open in my e-mail app",
        "how": "This opens your e-mail app with your message filled in. Nothing is sent from this page; it reaches us only when you press send there. We reply to the address you send from.",
        "how_api": "Your message comes straight to us. We reply by e-mail.",
        "ok": "Thank you. Your message has been received under reference {ref}. We reply by e-mail.",
        "sent": "Your e-mail app should open now. If it does not, write to us directly at",
        "subject": "Enquiry", "subject_from": "from",
        "labels": {"name": "Name", "company": "Company", "problem": "Message", "outcome": "Other information"},
        "err_problem": "Please write a short message.",
        "nojs": "Write to us at",
        "next_h": "What happens next",
        "next": ["We read your message and reply by e-mail.",
                 "If something is unclear, we ask before we answer.",
                 "If we can help, you get a written offer. If we can’t, we say so."],
        "also_h": "Also welcome",
        "also": "Wholesalers and refurbishers who would like to work with us. Write to the same address.",
        "direct_h": "Write to us directly",
        "direct": [("General enquiries", f'<a href="mailto:{HELLO}">{HELLO}</a>'),
                   ("Support for existing customers", f'<a href="mailto:{SUPPORT}">{SUPPORT}</a>'),
                   ("Hardware quotations", '<a href="/en/hardware/catalogue/#quote">Request a quotation</a>')],
        "privacy": "How we handle e-mail is described in the <a href=\"/en/privacy/#contact\">privacy policy</a>.",
    },
    "de": {
        "title": "Kontakt · Logical Knight",
        "desc": "Fragen zu einem Produkt, einer Stückzahl, einem Angebot oder Ihrem Konto. Wir antworten per E-Mail.",
        "eyebrow": "Kontakt",
        "h1": "Schreiben Sie uns",
        "lede": "Fragen Sie uns zu einem Produkt, einer Stückzahl, einem Angebot oder Ihrem Konto. Wir lesen jede Nachricht und antworten per E-Mail. Bitte lassen Sie persönliche Daten Ihrer eigenen Kunden weg.",
        "form_h": "Ihre Nachricht",
        "name": "Ihr Name", "company": "Unternehmen", "optional": "optional",
        "problem": "Ihre Nachricht",
        "problem_hint": "Zum Beispiel: Wir suchen 30 iPhone 13 in Klasse A oder B. Können Sie die beschaffen, und was würden sie ungefähr kosten?",
        "outcome": "Was sollten wir sonst noch wissen?",
        "submit": "In meinem E-Mail-Programm öffnen",
        "how": "Damit öffnet sich Ihr E-Mail-Programm mit Ihrer Nachricht. Von dieser Seite wird nichts gesendet; die Nachricht erreicht uns erst, wenn Sie dort auf Senden klicken. Wir antworten an die Adresse, von der Sie schreiben.",
        "how_api": "Ihre Nachricht kommt direkt bei uns an. Wir antworten per E-Mail.",
        "ok": "Vielen Dank. Ihre Nachricht ist unter der Nummer {ref} eingegangen. Wir antworten per E-Mail.",
        "sent": "Ihr E-Mail-Programm sollte sich jetzt öffnen. Falls nicht, schreiben Sie uns direkt an",
        "subject": "Anfrage", "subject_from": "von",
        "labels": {"name": "Name", "company": "Unternehmen", "problem": "Nachricht", "outcome": "Weitere Angaben"},
        "err_problem": "Bitte schreiben Sie eine kurze Nachricht.",
        "nojs": "Schreiben Sie uns an",
        "next_h": "Wie es weitergeht",
        "next": ["Wir lesen Ihre Nachricht und antworten per E-Mail.",
                 "Ist etwas unklar, fragen wir nach, bevor wir antworten.",
                 "Wenn wir helfen können, erhalten Sie ein schriftliches Angebot. Wenn nicht, sagen wir es Ihnen."],
        "also_h": "Ebenfalls willkommen",
        "also": "Großhändler und Aufbereiter, die mit uns zusammenarbeiten möchten. Schreiben Sie an dieselbe Adresse.",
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
                 robots="noindex") + header("en", None, versions("home")) + main + footer("en", versions("home")))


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
                 "imprint": imprint, "privacy": privacy, "buying": buying, "international": international, "access": access,
                 "sourcing": sourcing, "faq": faq}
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
