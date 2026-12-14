# logicalknight.com: company site rules

Internal. Kept under `.github/` so GitHub Pages does not publish it.

## Positioning

Logical Knight is a **B2B supplier of refurbished hardware** and a **custom software company**. There are two divisions
and nothing else: Hardware (iPhones, Samsung smartphones, laptops, desktops, tablets, monitors, IT accessories; quotation
only) and Software (custom development, business applications, process automation, data analytics, AI solutions, system
integration, business management systems; built to the customer's requirements).

- Name: **Logical Knight**, singular, always. Protected from page translation (`translate="no"`).
- The former standalone products were retired on 13 December 2026. Never mention, link or market them. Their pages,
  documents and pictures are deleted (old addresses give 404); source and agreements are kept in the private repositories.
  The applications keep running for existing users, whose privacy information is section 5 of the privacy policy.
- No invented size, team, offices, clients, partners, numbers, testimonials, awards or founding year. The founding
  year is not recorded anywhere; add it only after the owner confirms it.
- No founder-centred marketing: never "founder-led", "run by its founder", "inhabergeführt" or "gründergeführt",
  and nothing that reads as a one-person business ("we review every request personally"). Say "small, focused
  software company", "compact team", "Kleines Team. Kurze Wege." `test_site.py` checks this. The owner's name and
  title on the company page and in the legal texts are company information, not marketing.
- Company details (CVR number, owner, address, legal form, VAT) come only from `company_identity.py` and only from the official
  registration. An unknown address shows `TODO-OWNER`, and `check_site.py` then refuses publication.

## Voice

Short sentences, normal words, concrete examples. Warm and direct; understandable at B1/B2. No hype words (leverage,
empower, transformative, cutting-edge, ecosystem, seamless, innovative, unlock, world-class...); `test_site.py` checks
for them. German is written, not translated: natural, simple, "Sie", few English words.

## Information architecture

| Page | English | German | Danish |
|---|---|---|---|
| Home | `/` | `/de/` | `/da/` |
| Hardware division | `/en/hardware/` | `/de/hardware/` | `/da/hardware/` |
| Catalogue and quotation request | `/en/hardware/catalogue/` | `/de/hardware/katalog/` | `/da/hardware/katalog/` |
| Software division | `/en/software/` | `/de/software/` | `/da/software/` |
| Company | `/en/company/` | `/de/unternehmen/` | `/da/virksomheden/` |
| Contact | `/en/contact/` | `/de/kontakt/` | `/da/kontakt/` |
| Legal notice | `/en/legal-notice/` | `/impressum/` | `/da/juridiske-oplysninger/` |
| Privacy policy | `/en/privacy/` | `/datenschutz/` | `/da/privatlivspolitik/` |

Redirects: `/en/` → `/`, `/kontakt/` → `/de/kontakt/`, `/contact/` →
`/en/contact/`. The site does not link to the applications.

Navigation: Hardware · Software · Company · Contact, EN/DE/DA switch, one primary button ("Request a quotation").
Nothing internal in public navigation. Footer: brand, hello@ and CVR number, Company / Hardware / Software / Legal, language.

## Languages

Every page exists in English, German and Danish with the same content (`ROUTES` in `build_site.py`; Danish texts in
`content_da.py`). The homepage `/` sends browsers that prefer Danish to `/da/` when they arrive from outside
(`assets/js/language.js`, nothing stored). The switch leads to the
same page in the other language; `hreflang` and the sitemap list all three.

## Crest

Only the approved crest, `assets/img/logical-knight-logo.png` (138 x 134, SHA-256
`eecf11b45128edef585e8aeeae73c20e3b85112d66a6991f0aafa7e03c839fde`). Never edit,
resize, recolour, trace or regenerate it; tests pin the hash and refuse any other PNG logo. All presentation is CSS:

- **Lockup** in header and footer: crest in a 40 px box + "Logical Knight".
- **Persistent seal** (`seal()` in `build_site.py`): part of Logical Knight's identity. Exactly one per real page
  (all content pages, legal pages, 404; not redirect stubs), inserted by the shared page builders, so every future
  page gets it too. A fixed layer centred in the viewport (`position: fixed; left: 50%; top: 50%; translate(-50%,
  -50%)`); it does not scroll with the content. Behind the content (`z-index: 0`; `main` and the footer at 1, the
  header and its mobile menu at 50), `pointer-events: none`, `aria-hidden="true"`, never focusable, hidden in print.
  Full-width bands use translucent tints so it shows through; cards, forms and screenshots stay opaque.
- Structure (inline SVG, 400 x 400 view box): faint partial outer arcs, a dotted ring, four small diamond cardinal
  marks and outer ticks; the main inscription between two fine circles; a Latin micro-inscription; fine inner radial
  ticks; a near-white central disc; faint compass guide lines; the exact crest (`<img>`) in the centre.
- Inscriptions (SVG `textPath`, Georgia/Times serif, regular weight, spaced capitals, low opacity):
  English "WE BUILD WITH CARE • SIMPLE SOFTWARE • REAL PROBLEMS • CLEAR SYSTEMS •",
  German "MIT SORGFALT GEBAUT • EINFACHE SOFTWARE • ECHTE PROBLEME • KLARE SYSTEME •",
  micro ring "CURA • CLARITAS • OPUS • FIDES •" (care, clarity, work, trust). Only real words.
- Motion: **the crest never moves**. The inscription ring turns clockwise once every 44 s; the outer geometry turns
  the other way once every 64 s. CSS only, linear, no scroll or pointer effects. Under `prefers-reduced-motion:
  reduce` all rotation stops and the whole seal stays visible.
- Size: 400 px on desktop, 330 px below 1100 px, 250 px below 600 px. Crest at 34 % of the seal (136 px on desktop,
  below its own 138 px). Opacity is set per layer: crest 0.32 (0.28 on phones), inscription 0.4, micro inscription
  0.24, fine geometry 0.1 to 0.34. Never one opacity on the whole seal.
- The homepage hero has no separate crest; it opens with "LOGICAL KNIGHT" and the core line. There is no separate
  watermark any more.
- Favicon, touch icon and social preview image use the same file.

## Visual system

`assets/css/tokens.css` holds the values; `site.css` only lays pages out. White and
near-white canvas, ink type, cyan for atmosphere and links, violet only for the primary action. System fonts, no
downloads. Lists and hairline-ruled grids instead of card grids. No dark theme, gradients-as-decoration, robots,
stock photos or AI-looking illustration.

## Catalogue, quotation requests and contact

- Never on the site: prices, stock, supplier names or links, purchase costs, margins, warranty or delivery promises.
- `PUBLISHED_LISTINGS` (`content_divisions.py`) holds approved ERPNext listings. While it is empty, the catalogue page
  shows the categories and a free-text request. Demonstration listings exist only in preview builds (`--demo`).
- `ENQUIRY_ENDPOINT` empty: both forms prepare an e-mail in the visitor's mail app and send nothing themselves. Set to
  the relay (`https://enquiry.logicalknight.com/v1/enquiry`): both forms post there (Hardware quotation, Software
  contact), fall back to e-mail if that fails, and section 4b appears in the privacy policy. Set it only after the relay
  is deployed and the owner approved both; give the privacy policy a new version date in the same change.
- Without JavaScript both pages show the address. General: hello@, existing customers: support@logicalknight.com.

## Build and checks

```
python .github/scripts/build_site.py     # writes every published page from the source
python .github/scripts/test_site.py      # routes, parity, links, crest, seal, metadata, copy rules, no demo listings
python .github/scripts/check_site.py     # translation protection, retired names, owner markers (--live: app links)
python .github/scripts/preview.py        # local preview at http://127.0.0.1:8766/ (--root DIR: a preview copy)
# browser test (Edge, Node 22+): three previews, then the test
python .github/scripts/build_site.py --demo --endpoint "" --out DEMO     # no endpoint: tests never reach the live service
python .github/scripts/build_site.py --endpoint http://127.0.0.1:8095/v1/enquiry --out EP
python .github/scripts/preview.py --port 8766 --root DEMO
python .github/scripts/build_site.py --endpoint "" --out MAIL; python .github/scripts/preview.py --port 8767 --root MAIL
python .github/scripts/preview.py --port 8768 --root EP
node .github/scripts/browser_test.mjs SCREENSHOT_DIR
```

CI rebuilds and fails if the committed pages differ from the source. Legal texts live verbatim in
`.github/site/legal/`; change them there only with owner-approved wording.
