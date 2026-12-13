"""Official company details, in one place. Footer, company page, contact page, legal notice, privacy policy and the
structured data for search engines all read them from here.

Only facts from the official registration may be entered. Nothing is guessed: an unknown optional detail (legal form,
VAT number, start date) is left None and then simply not shown. The registered address is required by law on the legal
notice and in the privacy policy; while it is None those pages carry the marker TODO-OWNER, and check_site.py refuses
to let the site be published.
"""

from __future__ import annotations

import json

OWNER_MARKER = "TODO-OWNER"

NAME = "Logical Knight"
CVR = "46989988"
CVR_URL = f"https://datacvr.virk.dk/enhed/virksomhed/{CVR}"
OWNER = "Cecilie Wraae King"
TITLE = {"en": "Owner & CEO", "de": "Inhaberin", "da": "Indehaver og direktør"}
COUNTRY = {"en": "Denmark", "de": "Dänemark", "da": "Danmark"}

# From the official registration certificate (Registreringsbevis, Skattestyrelsen, 13 December 2026). Do not fill in from memory or from older documents.
ADDRESS: dict | None = {"street": "c/o Cecilie Wraae King, Alsgade 10, 1. tv", "postal": "6400", "city": "Sønderborg"}
LEGAL_FORM: dict | None = {"en": "Sole proprietorship (Danish: enkeltmandsvirksomhed)", "de": "Einzelunternehmen (dänisch: enkeltmandsvirksomhed)",
                           "da": "Enkeltmandsvirksomhed"}
REGISTERED_SINCE: str | None = "2026-12-14"   # official start date of the company and of its VAT registration
VAT: str | None = "DK46989988"

LABELS = {
    "en": {"name": "Registered name", "cvr": "CVR number", "country": "Country of registration", "address": "Registered address",
           "form": "Legal form", "since": "Start date", "vat": "VAT number", "hello": "Enquiries", "support": "Support",
           "verify": "Look us up in the official Danish CVR register", "footer": "CVR no.", "register": "Danish company register (CVR)"},
    "de": {"name": "Eingetragener Name", "cvr": "CVR-Nummer", "country": "Land der Registrierung", "address": "Eingetragene Anschrift",
           "form": "Rechtsform", "since": "Startdatum", "vat": "USt-IdNr.", "hello": "Anfragen", "support": "Support",
           "verify": "Im offiziellen dänischen CVR-Register nachsehen", "footer": "CVR-Nr.", "register": "Dänisches Unternehmensregister (CVR)"},
    "da": {"name": "Registreret navn", "cvr": "CVR-nummer", "country": "Registreringsland", "address": "Registreret adresse",
           "form": "Virksomhedsform", "since": "Startdato", "vat": "Momsnummer", "hello": "Henvendelser", "support": "Support",
           "verify": "Slå os op i det officielle danske CVR-register", "footer": "CVR-nr.", "register": "Det Centrale Virksomhedsregister (CVR)"},
}


def address_line(lang: str) -> str:
    if not ADDRESS:
        return f"{OWNER_MARKER}, {COUNTRY[lang]}"
    return f'{ADDRESS["street"]}, {ADDRESS["postal"]} {ADDRESS["city"]}, {COUNTRY[lang]}'


def date(lang: str) -> str:
    y, m, d = REGISTERED_SINCE.split("-")
    months = {"en": "January February March April May June July August September October November December",
              "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
              "da": "januar februar marts april maj juni juli august september oktober november december"}[lang].split()
    return f'{int(d)}{"" if lang == "en" else "."} {months[int(m) - 1]} {y}'


def cvr_link(lang: str) -> str:
    return f'<a href="{CVR_URL}" rel="noopener">{LABELS[lang]["verify"]}</a>'


def rows(lang: str, hello: str, support: str) -> list[tuple[str, str]]:
    t = LABELS[lang]
    out = [(t["name"], f'<span translate="no" class="notranslate">{NAME}</span>'),
           (TITLE[lang].replace("&", "&amp;"), f'<span translate="no" class="notranslate">{OWNER}</span>'),
           (t["cvr"], f'<strong>{CVR}</strong><br>{cvr_link(lang)}')]
    if LEGAL_FORM:
        out.append((t["form"], LEGAL_FORM[lang]))
    out.append((t["address"], address_line(lang)))
    out.append((t["country"], COUNTRY[lang]))
    if REGISTERED_SINCE:
        out.append((t["since"], date(lang)))
    if VAT:
        out.append((t["vat"], VAT))
    return out + [(t["hello"], f'<a href="mailto:{hello}">{hello}</a>'), (t["support"], f'<a href="mailto:{support}">{support}</a>')]


def structured_data(lang: str, site: str, logo: str, hello: str, support: str) -> str:
    address = {"@type": "PostalAddress", "addressCountry": "DK"}
    if ADDRESS:
        address |= {"streetAddress": ADDRESS["street"], "postalCode": ADDRESS["postal"], "addressLocality": ADDRESS["city"]}
    data = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{site}/#organization", "name": NAME, "url": f"{site}/",
            "logo": site + logo, "email": hello,
            "identifier": {"@type": "PropertyValue", "propertyID": "CVR", "name": "CVR", "value": CVR, "url": CVR_URL},
            "address": address,
            "employee": {"@type": "Person", "name": OWNER, "jobTitle": TITLE[lang]},
            "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": hello, "availableLanguage": ["da", "en", "de"]},
                             {"@type": "ContactPoint", "contactType": "customer support", "email": support, "availableLanguage": ["da", "en", "de"]}]}
    if VAT:
        data["vatID"] = VAT
    return f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
