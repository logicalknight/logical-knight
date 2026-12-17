# Project instructions

## Identity
- Logical Knight is a Danish sole proprietorship, CVR 46989988, registered to Cecilie Wraae King. The registered facts
  live only in `.github/scripts/company_identity.py` and come from the official registration; never guess or change
  them without the owner's confirmation.
- No former or incorrect owner names, residential addresses, private e-mail addresses or phone numbers in anything
  published. `privacy_guard.py` holds the protected phrases as hashes only; never write them out in plain text here.
- The company logo is `assets/img/logical-knight.webp`, byte-for-byte as supplied (SHA-256 pinned in tests). Never
  redraw, crop, tint, rotate, add transparency, rings or overlays; CSS may only scale it (contain, auto height).

## Attribution
- Do not add optional AI-authorship credits, AI-tool promotional badges or AI co-author footers to project files, UI,
  documentation, commits or PR descriptions. Preserve required legal notices, third-party attribution, real human
  contributors and functional provider references.

## Writing
- Plain business language in English, German and Danish: say what we supply, to whom, how to ask for a quote, how
  conditions are described and what software we build. No stock marketing phrases, slogans, em dashes or invented
  history, customers, certifications, stock levels or experience. Supplier names, purchase prices and margins never
  appear on the website.

## Before any publish
- `python .github/scripts/build_site.py && git diff --exit-code`, then `test_site.py` and `check_site.py` (identity,
  privacy guard, AI credits, stock phrases, logo hash). Publishing to `main` deploys logicalknight.com through GitHub
  Pages and needs the owner's approval.
