"""Content of the two divisions (Hardware, Software) and the demonstration catalogue. Not published (dot directory).

The published site shows PUBLISHED_LISTINGS only. While that is empty, the catalogue page presents the device
categories and a quotation request in free text.

DEMO_LISTINGS ARE DEMONSTRATION DATA, for tests and local previews (build_site.py --demo --out DIR). They are example
models, not stock, carry no price, no quantity and no warranty, and every page that shows them says so. Real listings come from ERPNext
(Items approved for the website, see erpnext_bridge.py). Nothing on this site shows prices, stock, suppliers,
warranties or delivery times; conditions are what the customer asks for, not a promise.
"""

from __future__ import annotations

# Categories in display order: key -> (English, German, Danish)
CATEGORIES = {
    "iphones": ("Apple iPhones", "Apple iPhones", "Apple iPhones"),
    "samsung_smartphones": ("Samsung smartphones", "Samsung-Smartphones", "Samsung-smartphones"),
    "laptops": ("Laptops and notebooks", "Laptops und Notebooks", "Bærbare computere"),
    "desktops": ("Desktops", "Desktop-PCs", "Stationære computere"),
    "tablets": ("Tablets", "Tablets", "Tablets"),
    "monitors": ("Monitors", "Monitore", "Skærme"),
    "accessories": ("IT accessories", "IT-Zubehör", "IT-tilbehør"),
}

# Condition grades the customer can ask for. Draft wording (appearance only); the owner confirms the final definitions
# before publication. Which grade is actually available is confirmed in the written quotation, never on the website.
# PROVISIONAL until the owner confirms the definitions against the grading standards of the suppliers actually used
# (Phase 5 checklist, section 8). While True, every grade list on the site carries GRADES_NOTE. Set to False only then.
GRADES_PROVISIONAL = True
GRADES_NOTE = {
    "en": "Provisional definitions, subject to change. The grade that applies to your order is always stated in the written quotation.",
    "de": "Vorläufige Definitionen, Änderungen vorbehalten. Die Klasse, die für Ihre Bestellung gilt, steht immer im schriftlichen Angebot.",
}

# Approved listings from ERPNext (erpnext_bridge.py). Empty until the owner approves real Items for the website.
PUBLISHED_LISTINGS: list[dict] = []

GRADES = {
    "A": ({"en": "Grade A", "de": "Klasse A"},
          {"en": "Very light signs of use, not visible at arm's length.",
           "de": "Sehr leichte Gebrauchsspuren, aus normalem Abstand nicht sichtbar."}),
    "B": ({"en": "Grade B", "de": "Klasse B"},
          {"en": "Visible signs of use such as light scratches.",
           "de": "Sichtbare Gebrauchsspuren wie leichte Kratzer."}),
    "C": ({"en": "Grade C", "de": "Klasse C"},
          {"en": "Clear signs of use such as scratches or small dents.",
           "de": "Deutliche Gebrauchsspuren wie Kratzer oder kleine Dellen."}),
}

# Listing schema (the same shape erpnext_bridge.listings_from_erpnext() produces):
#   code, category, brand, model, specs {en, de}, tech [(label_en, label_de, value)], demo
DEMO_LISTINGS = [
    {"code": "DEMO-PHN-001", "category": "iphones", "brand": "Apple", "model": "iPhone 12",
     "specs": {"en": "64 GB / 128 GB, no SIM lock", "de": "64 GB / 128 GB, ohne SIM-Lock"}},
    {"code": "DEMO-PHN-002", "category": "samsung_smartphones", "brand": "Samsung", "model": "Galaxy S21",
     "specs": {"en": "128 GB, no SIM lock", "de": "128 GB, ohne SIM-Lock"}},
    {"code": "DEMO-PHN-003", "category": "iphones", "brand": "Apple", "model": "iPhone SE (2020)",
     "specs": {"en": "64 GB, no SIM lock", "de": "64 GB, ohne SIM-Lock"}},
    {"code": "DEMO-LAP-001", "category": "laptops", "brand": "Lenovo", "model": "ThinkPad T480",
     "specs": {"en": "14\", Intel Core i5 (8th gen.), 8 GB RAM, 256 GB SSD", "de": "14\", Intel Core i5 (8. Gen.), 8 GB RAM, 256 GB SSD"},},
    {"code": "DEMO-LAP-002", "category": "laptops", "brand": "Dell", "model": "Latitude 7490",
     "specs": {"en": "14\", Intel Core i5 (8th gen.), 16 GB RAM, 256 GB SSD", "de": "14\", Intel Core i5 (8. Gen.), 16 GB RAM, 256 GB SSD"},},
    {"code": "DEMO-LAP-003", "category": "laptops", "brand": "HP", "model": "EliteBook 840 G5",
     "specs": {"en": "14\", Intel Core i5 (8th gen.), 8 GB RAM, 256 GB SSD", "de": "14\", Intel Core i5 (8. Gen.), 8 GB RAM, 256 GB SSD"},},
    {"code": "DEMO-DSK-001", "category": "desktops", "brand": "Dell", "model": "OptiPlex 7070 Micro",
     "specs": {"en": "Intel Core i5 (9th gen.), 8 GB RAM, 256 GB SSD", "de": "Intel Core i5 (9. Gen.), 8 GB RAM, 256 GB SSD"},},
    {"code": "DEMO-DSK-002", "category": "desktops", "brand": "HP", "model": "ProDesk 600 G5 SFF",
     "specs": {"en": "Intel Core i5 (9th gen.), 16 GB RAM, 512 GB SSD", "de": "Intel Core i5 (9. Gen.), 16 GB RAM, 512 GB SSD"},},
    {"code": "DEMO-TAB-001", "category": "tablets", "brand": "Apple", "model": "iPad 10.2 (2021)",
     "specs": {"en": "10.2\", 64 GB, Wi-Fi", "de": "10,2\", 64 GB, WLAN"}},
    {"code": "DEMO-TAB-002", "category": "tablets", "brand": "Samsung", "model": "Galaxy Tab A8",
     "specs": {"en": "10.5\", 32 GB, Wi-Fi", "de": "10,5\", 32 GB, WLAN"}},
    {"code": "DEMO-MON-001", "category": "monitors", "brand": "Dell", "model": "P2419H",
     "specs": {"en": "24\", Full HD, IPS, height-adjustable stand", "de": "24\", Full HD, IPS, höhenverstellbarer Fuß"},},
    {"code": "DEMO-MON-002", "category": "monitors", "brand": "HP", "model": "E24 G4",
     "specs": {"en": "24\", Full HD, IPS", "de": "24\", Full HD, IPS"}},
    {"code": "DEMO-ACC-001", "category": "accessories", "brand": "Lenovo", "model": "ThinkPad USB-C Dock (Gen 2)",
     "specs": {"en": "USB-C docking station, with power supply", "de": "USB-C-Dockingstation, mit Netzteil"}},
    {"code": "DEMO-ACC-002", "category": "accessories", "brand": "Dell", "model": "KB216",
     "specs": {"en": "USB keyboard, German layout (QWERTZ)", "de": "USB-Tastatur, deutsches Layout (QWERTZ)"}},
]
# Technical data per listing: (English label, German label, value). Values are language-neutral model facts.
TECH = {'DEMO-PHN-001': [('Storage', 'Speicher', '64 GB / 128 GB'),
        ('Display', 'Display', '6.1" OLED'),
        ('SIM', 'SIM', 'Nano-SIM + eSIM')],
    'DEMO-PHN-002': [('Storage', 'Speicher', '128 GB'),
        ('Display', 'Display', '6.2" AMOLED'),
        ('Network', 'Netz', '5G')],
    'DEMO-PHN-003': [('Storage', 'Speicher', '64 GB'),
        ('Display', 'Display', '4.7" LCD'),
        ('SIM', 'SIM', 'Nano-SIM + eSIM')],
    'DEMO-LAP-001': [('Processor', 'Prozessor', 'Intel Core i5-8250U'),
        ('Memory', 'Arbeitsspeicher', '8 GB'),
        ('Storage', 'Speicher', '256 GB SSD'),
        ('Display', 'Display', '14" Full HD')],
    'DEMO-LAP-002': [('Processor', 'Prozessor', 'Intel Core i5-8350U'),
        ('Memory', 'Arbeitsspeicher', '16 GB'),
        ('Storage', 'Speicher', '256 GB SSD'),
        ('Display', 'Display', '14" Full HD')],
    'DEMO-LAP-003': [('Processor', 'Prozessor', 'Intel Core i5-8250U'),
        ('Memory', 'Arbeitsspeicher', '8 GB'),
        ('Storage', 'Speicher', '256 GB SSD'),
        ('Display', 'Display', '14" Full HD')],
    'DEMO-DSK-001': [('Processor', 'Prozessor', 'Intel Core i5-9500T'),
        ('Memory', 'Arbeitsspeicher', '8 GB'),
        ('Storage', 'Speicher', '256 GB SSD'),
        ('Form factor', 'Bauform', 'Micro')],
    'DEMO-DSK-002': [('Processor', 'Prozessor', 'Intel Core i5-9500'),
        ('Memory', 'Arbeitsspeicher', '16 GB'),
        ('Storage', 'Speicher', '512 GB SSD'),
        ('Form factor', 'Bauform', 'SFF')],
    'DEMO-TAB-001': [('Storage', 'Speicher', '64 GB'),
        ('Display', 'Display', '10.2" Retina'),
        ('Connectivity', 'Verbindung', 'Wi-Fi')],
    'DEMO-TAB-002': [('Storage', 'Speicher', '32 GB'),
        ('Display', 'Display', '10.5"'),
        ('Connectivity', 'Verbindung', 'Wi-Fi')],
    'DEMO-MON-001': [('Size', 'Größe', '24"'),
        ('Resolution', 'Auflösung', '1920 × 1080'),
        ('Panel', 'Panel', 'IPS'),
        ('Inputs', 'Eingänge', 'HDMI, DisplayPort, VGA')],
    'DEMO-MON-002': [('Size', 'Größe', '24"'),
        ('Resolution', 'Auflösung', '1920 × 1080'),
        ('Panel', 'Panel', 'IPS'),
        ('Inputs', 'Eingänge', 'HDMI, DisplayPort, VGA')],
    'DEMO-ACC-001': [('Connection', 'Anschluss', 'USB-C'),
        ('Video outputs', 'Videoausgänge', '2 × DisplayPort, HDMI')],
    'DEMO-ACC-002': [('Connection', 'Anschluss', 'USB'),
        ('Layout', 'Layout', 'QWERTZ (DE)')]}
for _l in DEMO_LISTINGS:
    _l["tech"] = TECH[_l["code"]]
    _l["demo"] = True

HARDWARE = {
    "en": {
        "title": "Refurbished business hardware · Logical Knight",
        "desc": "Refurbished iPhones, Samsung smartphones, laptops, desktops, tablets, monitors and IT accessories for businesses. Request a quotation with the models, condition and quantities you need.",
        "eyebrow": "Hardware",
        "h1": "Refurbished hardware for businesses.",
        "lede": "iPhones, Samsung smartphones, laptops, desktops, tablets, monitors and IT accessories, graded by condition. Tell us the models and quantities you need and we send you a written quotation.",
        "cta1": "Browse the catalogue", "cta2": "Request a quotation",
        "how0_nolist": "Tell us the models you need, or describe the job they have to do.",
        "cats_h": "What we supply",
        "grades_h": "Condition grades",
        "grades_lede": "Tell us which condition you prefer. Grades describe appearance; the grade that applies is stated in your quotation.",
        "how_h": "How a quotation works",
        "how": [("Choose", "Pick models from the catalogue, or describe what you need."),
                ("Request", "Send the request with the quantities and the condition you prefer."),
                ("Quotation", "We confirm availability and send a written quotation with price, grade and terms."),
                ("Order", "You decide. Nothing is ordered until you accept the quotation.")],
        "who_h": "Who we supply",
        "who": ["Businesses equipping teams and offices.", "Schools and organisations.", "Resellers buying in volume."],
        "note": "We supply businesses and organisations, not private customers. Prices, availability and terms are given only in each written quotation. The website shows no prices and no stock.",
        "closing_h": "Know what you need?", "closing": "Send us the models and quantities. We reply by e-mail.",
    },
    "de": {
        "title": "Generalüberholte Hardware für Unternehmen · Logical Knight",
        "desc": "Generalüberholte iPhones, Samsung-Smartphones, Laptops, Desktop-PCs, Tablets, Monitore und IT-Zubehör für Unternehmen. Fordern Sie ein Angebot mit Modellen, Zustand und Stückzahlen an.",
        "eyebrow": "Hardware",
        "h1": "Generalüberholte Hardware für Unternehmen.",
        "lede": "iPhones, Samsung-Smartphones, Laptops, Desktop-PCs, Tablets, Monitore und IT-Zubehör, nach Zustand eingestuft. Nennen Sie uns Modelle und Stückzahlen, und Sie erhalten ein schriftliches Angebot.",
        "cta1": "Katalog ansehen", "cta2": "Angebot anfordern",
        "how0_nolist": "Nennen Sie uns die Modelle, oder beschreiben Sie, wofür Sie die Geräte brauchen.",
        "cats_h": "Was wir liefern",
        "grades_h": "Zustandsklassen",
        "grades_lede": "Nennen Sie uns den gewünschten Zustand. Die Klassen beschreiben das Aussehen; die geltende Klasse steht in Ihrem Angebot.",
        "how_h": "So entsteht ein Angebot",
        "how": [("Auswählen", "Wählen Sie Modelle aus dem Katalog oder beschreiben Sie, was Sie brauchen."),
                ("Anfragen", "Senden Sie die Anfrage mit Stückzahlen und dem gewünschten Zustand."),
                ("Angebot", "Wir prüfen die Verfügbarkeit und senden ein schriftliches Angebot mit Preis, Klasse und Bedingungen."),
                ("Bestellen", "Sie entscheiden. Bestellt ist erst, wenn Sie das Angebot annehmen.")],
        "who_h": "Für wen wir liefern",
        "who": ["Unternehmen, die Teams und Büros ausstatten.", "Schulen und Organisationen.", "Wiederverkäufer, die in Mengen einkaufen."],
        "note": "Wir beliefern Unternehmen und Organisationen, keine Privatkunden. Preise, Verfügbarkeit und Bedingungen stehen nur im jeweiligen schriftlichen Angebot. Die Website zeigt keine Preise und keinen Bestand.",
        "closing_h": "Sie wissen, was Sie brauchen?", "closing": "Senden Sie uns Modelle und Stückzahlen. Wir antworten per E-Mail.",
    },
}

CATALOGUE = {
    "en": {
        "title": "Hardware catalogue · Logical Knight",
        "desc": "Catalogue of refurbished business hardware: search by model, filter by category and brand, compare technical data and request a quotation.",
        "eyebrow": "Hardware catalogue",
        "h1": "Find the hardware you need.",
        "lede": "Search and filter the catalogue, add models to your request with the quantity you need, and send it. We reply with a written quotation.",
        "demo": "Preview with demonstration listings. These are example models, not current stock, and not an offer.",
        "search": "Search", "search_ph": "Model, brand, code or spec", "category": "Category", "brand": "Brand",
        "all": "All", "reset": "Reset filters", "count": "{n} of {total} listings", "none": "No listing matches these filters.",
        "tech": "Technical data", "code": "Code",
        "add": "Add to request", "added": "Added", "demo_tag": "Demo",
        "quote_h": "Your quotation request",
        "quote_empty": "No models added yet. You can also describe what you need in the message.",
        "qty": "Quantity", "want_grade": "Preferred condition", "any_grade": "Any", "remove": "Remove",
        "company": "Company", "name": "Your name", "email": "E-mail", "phone": "Phone", "country": "Delivery country", "message": "Message", "optional": "optional",
        "message_hint": "For example: delivery date, keyboard layout, or models not in the catalogue.",
        "submit": "Open in my e-mail app",
        "how": "This opens your e-mail app with your request filled in. Nothing is sent from this page; it reaches us only when you press send there.",
        "sent": "Your e-mail app should open now. If it does not, write to us directly at",
        "err_company": "Please enter your company.", "err_items": "Please add a model or describe what you need.",
        "err_email": "Please enter a valid e-mail address so we can send the quotation.",
        "submit_api": "Send request", "sending": "Sending…",
        "how_api": "Your request goes to our team, not to a public list. We reply with a written quotation by e-mail. Nothing is ordered.",
        "ok": "Thank you. Your request has been received under reference {ref}. We reply by e-mail.",
        "err_send": "Your request could not be sent. Your e-mail app will open with the request instead.",
        "hp": "Leave this field empty",
        "subject": "Quotation request", "subject_from": "from",
        "labels": {"company": "Company", "name": "Name", "email": "E-mail", "phone": "Phone", "country": "Delivery country", "items": "Requested items", "message": "Message"},
        "nojs": "To request a quotation, write to us at",
        "grades_h": "Condition grades you can ask for",
        # while no approved listings are published
        "nolist": {
            "title": "Request refurbished hardware · Logical Knight",
            "desc": "Request a quotation for refurbished iPhones, Samsung smartphones, laptops, desktops, tablets, monitors and IT accessories. Tell us models, condition and quantities.",
            "eyebrow": "Hardware request", "h1": "Tell us the hardware you need.",
            "lede": "Choose a category or describe what you need: models, quantities and the condition you prefer. We reply with a written quotation.",
            "cats_h": "Choose a category", "message": "What do you need?",
            "message_hint": "For example: 20 laptops with 14-inch display, 16 GB memory and German keyboard, grade A or B.",
            "err_items": "Please describe briefly what you need.",
        },
    },
    "de": {
        "title": "Hardware-Katalog · Logical Knight",
        "desc": "Katalog generalüberholter Hardware für Unternehmen: nach Modell suchen, nach Kategorie und Marke filtern, technische Daten vergleichen und ein Angebot anfordern.",
        "eyebrow": "Hardware-Katalog",
        "h1": "Finden Sie die Hardware, die Sie brauchen.",
        "lede": "Durchsuchen und filtern Sie den Katalog, legen Sie Modelle mit der gewünschten Stückzahl in Ihre Anfrage und senden Sie sie ab. Sie erhalten ein schriftliches Angebot.",
        "demo": "Vorschau mit Beispieleinträgen. Das sind Beispielmodelle, kein aktueller Bestand und kein Angebot.",
        "search": "Suche", "search_ph": "Modell, Marke, Code oder Merkmal", "category": "Kategorie", "brand": "Marke",
        "all": "Alle", "reset": "Filter zurücksetzen", "count": "{n} von {total} Einträgen", "none": "Kein Eintrag passt zu diesen Filtern.",
        "tech": "Technische Daten", "code": "Code",
        "add": "Zur Anfrage", "added": "Hinzugefügt", "demo_tag": "Beispiel",
        "quote_h": "Ihre Angebotsanfrage",
        "quote_empty": "Noch keine Modelle hinzugefügt. Sie können auch in der Nachricht beschreiben, was Sie brauchen.",
        "qty": "Stückzahl", "want_grade": "Gewünschter Zustand", "any_grade": "Egal", "remove": "Entfernen",
        "company": "Unternehmen", "name": "Ihr Name", "email": "E-Mail", "phone": "Telefon", "country": "Lieferland", "message": "Nachricht", "optional": "optional",
        "message_hint": "Zum Beispiel: Liefertermin, Tastaturlayout oder Modelle, die nicht im Katalog stehen.",
        "submit": "In meinem E-Mail-Programm öffnen",
        "how": "Damit öffnet sich Ihr E-Mail-Programm mit Ihrer Anfrage. Von dieser Seite wird nichts gesendet; die Anfrage erreicht uns erst, wenn Sie dort auf Senden klicken.",
        "sent": "Ihr E-Mail-Programm sollte sich jetzt öffnen. Falls nicht, schreiben Sie uns direkt an",
        "err_company": "Bitte geben Sie Ihr Unternehmen an.", "err_items": "Bitte fügen Sie ein Modell hinzu oder beschreiben Sie, was Sie brauchen.",
        "err_email": "Bitte geben Sie eine gültige E-Mail-Adresse an, damit wir das Angebot senden können.",
        "submit_api": "Anfrage senden", "sending": "Wird gesendet …",
        "how_api": "Ihre Anfrage geht an unser Team, nicht an eine öffentliche Liste. Sie erhalten ein schriftliches Angebot per E-Mail. Bestellt wird nichts.",
        "ok": "Vielen Dank. Ihre Anfrage ist unter der Nummer {ref} eingegangen. Wir antworten per E-Mail.",
        "err_send": "Ihre Anfrage konnte nicht gesendet werden. Stattdessen öffnet sich Ihr E-Mail-Programm mit der Anfrage.",
        "hp": "Dieses Feld bitte leer lassen",
        "subject": "Angebotsanfrage", "subject_from": "von",
        "labels": {"company": "Unternehmen", "name": "Name", "email": "E-Mail", "phone": "Telefon", "country": "Lieferland", "items": "Angefragte Positionen", "message": "Nachricht"},
        "nojs": "Für ein Angebot schreiben Sie uns an",
        "grades_h": "Zustandsklassen zur Auswahl",
        "nolist": {
            "title": "Generalüberholte Hardware anfragen · Logical Knight",
            "desc": "Angebot für generalüberholte iPhones, Samsung-Smartphones, Laptops, Desktop-PCs, Tablets, Monitore und IT-Zubehör anfordern. Nennen Sie Modelle, Zustand und Stückzahlen.",
            "eyebrow": "Hardware-Anfrage", "h1": "Sagen Sie uns, welche Hardware Sie brauchen.",
            "lede": "Wählen Sie eine Kategorie oder beschreiben Sie Ihren Bedarf: Modelle, Stückzahlen und gewünschter Zustand. Sie erhalten ein schriftliches Angebot.",
            "cats_h": "Kategorie wählen", "message": "Was brauchen Sie?",
            "message_hint": "Zum Beispiel: 20 Laptops mit 14-Zoll-Display, 16 GB Arbeitsspeicher und deutscher Tastatur, Klasse A oder B.",
            "err_items": "Bitte beschreiben Sie kurz, was Sie brauchen.",
        },
    },
}

SOFTWARE = {
    "en": {
        "title": "Software development, automation, AI and data analytics · Logical Knight",
        "desc": "Logical Knight builds custom business software, automates repetitive work, adds AI where it helps, connects systems and turns scattered data into clear reports.",
        "eyebrow": "Software",
        "h1": "Software for the work that slows you down.",
        "lede": "We build software to your requirements: custom applications, automation of repetitive work, AI where it actually helps, and data you can rely on.",
        "cta1": "Describe your project", "cta2": "How we work",
        "services_h": "What we do",
        "services": [
            ("Custom software development", "Web applications and internal tools built to your requirements, from the first small version to everyday use."),
            ("Business applications", "Focused applications for one job, such as quotations, service, planning or approvals."),
            ("Business process automation", "Repetitive steps between e-mail, spreadsheets and business systems done automatically, with a clear record of what happened."),
            ("Data analytics", "Scattered files and exports brought together, checked and turned into reports and dashboards people can understand."),
            ("AI solutions", "Reading documents, sorting requests and drafting answers, with a person checking the result wherever a decision matters."),
            ("System integration", "Shop, accounting, CRM and spreadsheets connected so data is entered once and arrives where it is needed."),
            ("Custom business management systems", "Orders, stock, customers and service in one system, set up on proven business software and adapted to how you work."),
        ],
        "how_h": "How we work",
        "how_lede": "Projects start small, go to real users early, and get better from what we learn.",
        "closing_h": "Have a problem that software should solve?",
        "closing": "Describe your project, your requirements and the result you want. We will tell you honestly whether we can help.",
    },
    "de": {
        "title": "Softwareentwicklung, Automatisierung, KI und Datenanalyse · Logical Knight",
        "desc": "Logical Knight entwickelt individuelle Unternehmenssoftware, automatisiert wiederkehrende Arbeit, setzt KI dort ein, wo sie hilft, und macht aus verstreuten Daten klare Auswertungen.",
        "eyebrow": "Software",
        "h1": "Software für die Arbeit, die Sie aufhält.",
        "lede": "Wir entwickeln Software nach Ihren Anforderungen: individuelle Anwendungen, Automatisierung wiederkehrender Arbeit, KI dort, wo sie wirklich hilft, und Daten, auf die Sie sich verlassen können.",
        "cta1": "Projekt beschreiben", "cta2": "So arbeiten wir",
        "services_h": "Was wir machen",
        "services": [
            ("Individuelle Softwareentwicklung", "Webanwendungen und interne Werkzeuge nach Ihren Anforderungen, von der ersten kleinen Version bis zum täglichen Einsatz."),
            ("Geschäftsanwendungen", "Gezielte Anwendungen für eine Aufgabe, zum Beispiel Angebote, Service, Planung oder Freigaben."),
            ("Automatisierung von Geschäftsprozessen", "Wiederkehrende Schritte zwischen E-Mail, Tabellen und Geschäftssystemen laufen automatisch, mit nachvollziehbarem Protokoll."),
            ("Datenanalyse", "Verstreute Dateien und Exporte zusammenführen, prüfen und zu Auswertungen und Dashboards machen, die man versteht."),
            ("KI-Lösungen", "Dokumente auslesen, Anfragen sortieren und Antworten vorbereiten, wobei eine Person das Ergebnis prüft, wo eine Entscheidung zählt."),
            ("Systemintegration", "Shop, Buchhaltung, CRM und Tabellen verbinden, damit Daten einmal erfasst werden und dort ankommen, wo sie gebraucht werden."),
            ("Individuelle Unternehmenssysteme", "Aufträge, Lager, Kunden und Service in einem System, eingerichtet auf bewährter Unternehmenssoftware und an Ihre Arbeitsweise angepasst."),
        ],
        "how_h": "So arbeiten wir",
        "how_lede": "Projekte fangen klein an, kommen früh zu echten Nutzern und werden mit dem besser, was wir dabei lernen.",
        "closing_h": "Haben Sie ein Problem, das Software lösen sollte?",
        "closing": "Beschreiben Sie Ihr Projekt, Ihre Anforderungen und das gewünschte Ergebnis. Wir sagen Ihnen ehrlich, ob wir helfen können.",
    },
}

# Optional enquiry endpoint: the relay in front of ERPNext (logicalknight-erp/relay, POST /v1/enquiry). Both forms
# (hardware quotation, software contact) use it. Empty = the request opens the visitor's e-mail app. Setting it also adds
# section 4b to the privacy policy. Set only after the relay is live and the owner approved both.
ENQUIRY_ENDPOINT = "https://enquiry.logicalknight.com/v1/enquiry"

HOME2 = {
    "en": {
        "title": "Logical Knight: refurbished business hardware and practical software",
        "desc": "Logical Knight supplies refurbished business hardware and builds practical software: custom development, automation, AI and data analytics.",
        "h1": "Refurbished hardware.<br>Practical software.",
        "lede": "Logical Knight equips businesses with checked, graded refurbished hardware and builds software that takes slow, messy work off their hands.",
        "divisions_h": "Two divisions, one standard of care.",
        "hw_h": "Hardware", "hw": "Refurbished iPhones, Samsung smartphones, laptops, desktops, tablets, monitors and IT accessories for businesses, with a written quotation for every request.",
        "hw_cta1": "Browse the catalogue", "hw_cta2": "About our hardware",
        "sw_h": "Software", "sw": "Software built to your requirements: custom applications, process automation, data analytics, AI solutions, system integration and business management systems.",
        "sw_cta1": "Our software services", "sw_cta2": "Describe your project",
        "quote_h": "From request to quotation.",
        "quote_lede": "No checkout and no hidden prices on the website. You tell us what you need; we answer with a written quotation.",
    },
    "de": {
        "title": "Logical Knight: generalüberholte Hardware und praktische Software für Unternehmen",
        "desc": "Logical Knight liefert generalüberholte Hardware für Unternehmen und entwickelt praktische Software: individuelle Entwicklung, Automatisierung, KI und Datenanalyse.",
        "h1": "Generalüberholte Hardware.<br>Praktische Software.",
        "lede": "Logical Knight stattet Unternehmen mit geprüfter, nach Zustand eingestufter Hardware aus und entwickelt Software, die langsame, mühsame Arbeit abnimmt.",
        "divisions_h": "Zwei Bereiche, ein Anspruch an Sorgfalt.",
        "hw_h": "Hardware", "hw": "Generalüberholte iPhones, Samsung-Smartphones, Laptops, Desktop-PCs, Tablets, Monitore und IT-Zubehör für Unternehmen, mit schriftlichem Angebot zu jeder Anfrage.",
        "hw_cta1": "Katalog ansehen", "hw_cta2": "Mehr zur Hardware",
        "sw_h": "Software", "sw": "Software nach Ihren Anforderungen: individuelle Anwendungen, Automatisierung von Geschäftsprozessen, Datenanalyse, KI-Lösungen, Systemintegration und Unternehmenssysteme.",
        "sw_cta1": "Unsere Software-Leistungen", "sw_cta2": "Projekt beschreiben",
        "quote_h": "Von der Anfrage zum Angebot.",
        "quote_lede": "Kein Warenkorb und keine versteckten Preise auf der Website. Sie sagen uns, was Sie brauchen; wir antworten mit einem schriftlichen Angebot.",
    },
}
