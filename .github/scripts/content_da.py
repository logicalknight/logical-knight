"""Danish texts for the whole site. Same structure as the English dictionaries; test_site.py compares the two, so a
missing key or a list of a different length fails. Written as Danish, not word for word. Business readers: "I"/"jeres".
Same content rules as the other languages: no prices, stock, suppliers, warranties or delivery times.
"""

HELLO = "hello@logicalknight.com"
SUPPORT = "support@logicalknight.com"

# Technical data labels: English label -> Danish label (listings carry English and German labels)
TECH_LABELS = {
    "Storage": "Lagerplads", "Display": "Skærm", "SIM": "SIM", "Network": "Netværk", "Processor": "Processor",
    "Memory": "RAM", "Form factor": "Formfaktor", "Connectivity": "Forbindelse", "Size": "Størrelse",
    "Resolution": "Opløsning", "Panel": "Panel", "Inputs": "Indgange", "Connection": "Tilslutning",
    "Video outputs": "Videoudgange", "Layout": "Layout",
}
GRADES_NOTE = "Foreløbige definitioner, som kan ændres. Den stand, der gælder for jeres ordre, står altid i det skriftlige tilbud."
GRADES = {
    "A": ("Stand A", "Meget lette brugsspor, som ikke ses på en armslængdes afstand."),
    "B": ("Stand B", "Synlige brugsspor, for eksempel lette ridser."),
    "C": ("Stand C", "Tydelige brugsspor, for eksempel ridser eller små buler."),
}

UI = {
    "skip": "Gå til indhold", "home": "forside", "primary": "Hovedmenu", "menu": "Menu", "lang_label": "Sprog",
    "nav": [("hardware", "Hardware"), ("software", "Software"), ("company", "Virksomheden"), ("contact", "Kontakt")],
    "cta": "Få et tilbud", "tagline": "Istandsat hardware. Praktisk software.",
    "how": "Sådan arbejder vi", "catalogue": "Katalog", "services": "Softwareydelser",
    "f_company": "Virksomheden", "f_hardware": "Hardware", "f_software": "Software", "f_legal": "Juridisk", "privacy": "Privatlivspolitik",
    "imprint": "Juridiske oplysninger",
    "rights": "Alle rettigheder forbeholdes.", "privacy_settings": "Privatlivsindstillinger", "footer_label": "Sidefod",
}

SEAL_TEXT = "BYGGET MED OMHU • ENKEL SOFTWARE • RIGTIGE PROBLEMER • KLARE SYSTEMER •"


HOME2 = {
    "title": "Logical Knight: istandsat hardware og praktisk software til virksomheder",
    "desc": "Logical Knight leverer istandsat hardware til virksomheder og udvikler praktisk software: skræddersyet udvikling, automatisering, AI og dataanalyse.",
    "h1": "Istandsat hardware.<br>Praktisk software.",
    "lede": "Logical Knight udstyrer virksomheder med kontrolleret, istandsat hardware, der er inddelt efter stand, og udvikler software, der fjerner langsomt og besværligt arbejde.",
    "divisions_h": "To områder, samme omhu.",
    "hw_h": "Hardware", "hw": "Istandsatte iPhones, Samsung-smartphones, bærbare og stationære computere, tablets, skærme og IT-tilbehør til virksomheder. Alle forespørgsler besvares med et skriftligt tilbud.",
    "hw_cta1": "Se kataloget", "hw_cta2": "Om vores hardware",
    "sw_h": "Software", "sw": "Skræddersyet software, automatisering, AI-løsninger, dataanalyse, systemintegration og forretningssystemer til små og voksende virksomheder.",
    "sw_cta1": "Vores softwareydelser", "sw_cta2": "Fortæl os om projektet",
    "quote_h": "Fra forespørgsel til tilbud.",
    "quote_lede": "Ingen indkøbskurv og ingen skjulte priser på hjemmesiden. I fortæller, hvad I har brug for, og vi svarer med et skriftligt tilbud.",
}

# Only the parts of the former homepage that are still used (steps and the company band).
HOME = {
    "steps": [("Lyt", "Vi begynder hos de mennesker, der har problemet, og med den måde, arbejdet bliver gjort på i dag."),
              ("Byg", "Vi bygger den mindste version, der virkelig hjælper. Intet ekstra."),
              ("Test", "Rigtige brugere prøver den med rigtigt arbejde. Det er her, vi lærer mest."),
              ("Forbedr", "Vi retter det, der er uklart, beholder det, der virker, og bygger videre derfra.")],
    "company_h": "Lille virksomhed. Stor omhu.",
    "company": ["Logical Knight er en lille, fokuseret virksomhed. Vi arbejder som et lille team, træffer beslutninger tæt på arbejdet og kommer hurtigt fra en god idé til en version, der virker.",
                "At arbejde hurtigt er ikke det samme som at skynde sig. Vi tester det, vi bygger, og går op i detaljerne.",
                "Vi bygger ikke software, fordi det lyder imponerende. Vi bygger den, fordi nogen har brug for den."],
    "company_cta": "Mere om virksomheden",
}

HARDWARE = {
    "title": "Istandsat hardware til virksomheder · Logical Knight",
    "desc": "Istandsatte iPhones, Samsung-smartphones, bærbare og stationære computere, tablets, skærme og IT-tilbehør til virksomheder. Bed om et tilbud på de modeller, den stand og de antal, I har brug for.",
    "eyebrow": "Hardware",
    "h1": "Istandsat hardware til virksomheder.",
    "lede": "iPhones, Samsung-smartphones, bærbare og stationære computere, tablets, skærme og IT-tilbehør, inddelt efter stand. Fortæl os, hvilke modeller og antal I har brug for, så sender vi et skriftligt tilbud.",
    "cta1": "Se kataloget", "cta2": "Få et tilbud",
    "how0_nolist": "Fortæl os, hvilke modeller I har brug for, eller beskriv, hvad udstyret skal bruges til.",
    "cats_h": "Det leverer vi",
    "grades_h": "Stand",
    "grades_lede": "Fortæl os, hvilken stand I foretrækker. Standen beskriver udseendet; den stand, der gælder, står i jeres tilbud.",
    "how_h": "Sådan får I et tilbud",
    "how": [("Vælg", "Vælg modeller i kataloget, eller beskriv, hvad I har brug for."),
            ("Spørg", "Send forespørgslen med antal og den stand, I foretrækker."),
            ("Tilbud", "Vi bekræfter, hvad vi kan levere, og sender et skriftligt tilbud med pris, stand og vilkår."),
            ("Bestil", "I bestemmer. Intet er bestilt, før I accepterer tilbuddet.")],
    "who_h": "Hvem vi leverer til",
    "who": ["Virksomheder, der udstyrer teams og kontorer.", "Skoler og organisationer.", "Forhandlere, der køber større mængder."],
    "note": "Priser, tilgængelighed og vilkår oplyses kun i det enkelte skriftlige tilbud. Hjemmesiden viser hverken priser eller lagerbeholdning.",
    "closing_h": "Ved I, hvad I har brug for?", "closing": "Send os modeller og antal. Vi svarer på e-mail.",
}

CATALOGUE = {
    "title": "Hardwarekatalog · Logical Knight",
    "desc": "Søg i istandsatte iPhones, Samsung-smartphones, bærbare og stationære computere, tablets, skærme og tilbehør, og send en forespørgsel om et tilbud.",
    "eyebrow": "Hardwarekatalog",
    "h1": "Find de modeller, I har brug for.",
    "lede": "Søg og filtrér, føj modeller til jeres forespørgsel, og send den. I får et skriftligt tilbud.",
    "demo": "Forhåndsvisning med demonstrationsdata. Det er eksempelmodeller, ikke aktuelt lager og ikke et tilbud.",
    "search": "Søg", "search_ph": "Model, mærke, kode eller specifikation", "category": "Kategori", "brand": "Mærke",
    "all": "Alle", "reset": "Nulstil filtre", "count": "{n} af {total} modeller", "none": "Ingen modeller passer til filtrene.",
    "tech": "Tekniske data", "code": "Kode",
    "add": "Føj til forespørgsel", "added": "Tilføjet", "demo_tag": "Demo",
    "quote_h": "Jeres forespørgsel",
    "quote_empty": "Der er ikke tilføjet modeller endnu. I kan også beskrive jeres behov i beskeden.",
    "qty": "Antal", "want_grade": "Ønsket stand", "any_grade": "Alle", "remove": "Fjern",
    "company": "Virksomhed", "name": "Navn", "email": "E-mail", "phone": "Telefon", "country": "Leveringsland", "message": "Besked", "optional": "valgfrit",
    "message_hint": "For eksempel: ønsket leveringsdato, tastaturlayout eller modeller, der ikke står i kataloget.",
    "submit": "Åbn i mit e-mailprogram",
    "how": "Dit e-mailprogram åbner med forespørgslen udfyldt. Der sendes intet fra denne side; vi modtager den først, når du trykker send i e-mailprogrammet.",
    "sent": "Dit e-mailprogram burde åbne nu. Hvis det ikke sker, så skriv direkte til os på",
    "err_company": "Skriv venligst virksomhedens navn.", "err_items": "Tilføj en model, eller beskriv, hvad I har brug for.",
    "err_email": "Skriv venligst en gyldig e-mailadresse, så vi kan sende tilbuddet.",
    "submit_api": "Send forespørgsel", "sending": "Sender…",
    "how_api": "Forespørgslen går direkte til os og bliver ikke offentliggjort. Vi svarer med et skriftligt tilbud på e-mail. Der bliver ikke bestilt noget.",
    "ok": "Tak. Vi har modtaget jeres forespørgsel med referencen {ref}. Vi svarer på e-mail.",
    "err_send": "Forespørgslen kunne ikke sendes. Dit e-mailprogram åbner med forespørgslen i stedet.",
    "hp": "Lad dette felt være tomt",
    "subject": "Forespørgsel om tilbud", "subject_from": "fra",
    "labels": {"company": "Virksomhed", "name": "Navn", "email": "E-mail", "phone": "Telefon", "country": "Leveringsland", "items": "Ønskede varer", "message": "Besked"},
    "nojs": "Bed om et tilbud ved at skrive til os på",
    "grades_h": "Stand, I kan bede om",
    "nolist": {
        "title": "Få et tilbud på istandsat hardware · Logical Knight",
        "desc": "Bed om et tilbud på istandsatte iPhones, Samsung-smartphones, bærbare og stationære computere, tablets, skærme og IT-tilbehør. Oplys modeller, stand og antal.",
        "eyebrow": "Forespørgsel på hardware", "h1": "Fortæl os, hvilken hardware I har brug for.",
        "lede": "Vælg en kategori, eller beskriv jeres behov: modeller, antal og den stand, I foretrækker. Vi svarer med et skriftligt tilbud.",
        "cats_h": "Vælg en kategori", "message": "Hvad har I brug for?",
        "message_hint": "For eksempel: 20 bærbare computere med 14-tommer skærm, 16 GB RAM og dansk tastatur, stand A eller B.",
        "err_items": "Beskriv venligst kort, hvad I har brug for.",
    },
}

SOFTWARE = {
    "title": "Softwareudvikling, automatisering, AI og dataanalyse · Logical Knight",
    "desc": "Logical Knight udvikler skræddersyet software til virksomheder, automatiserer gentaget arbejde, bruger AI, hvor det hjælper, forbinder systemer og gør spredte data til klare rapporter.",
    "eyebrow": "Software",
    "h1": "Software til det arbejde, der sinker jer.",
    "lede": "Vi udvikler software efter jeres krav: skræddersyede programmer, automatisering af gentaget arbejde, AI, hvor det faktisk hjælper, og data, I kan stole på.",
    "cta1": "Fortæl os om projektet", "cta2": "Sådan arbejder vi",
    "services_h": "Det gør vi",
    "services": [
        ("Skræddersyet softwareudvikling", "Webapplikationer og interne værktøjer efter jeres krav, fra den første lille version til daglig brug."),
        ("Forretningsprogrammer", "Fokuserede programmer til én opgave, for eksempel tilbud, service, planlægning eller godkendelser."),
        ("Automatisering af forretningsprocesser", "Gentagne trin mellem e-mail, regneark og forretningssystemer sker automatisk, og det er tydeligt, hvad der er sket."),
        ("Dataanalyse", "Spredte filer og udtræk bliver samlet, kontrolleret og gjort til rapporter og overblik, som folk kan forstå."),
        ("AI-løsninger", "Læsning af dokumenter, sortering af henvendelser og udkast til svar, hvor en person kontrollerer resultatet, når en beslutning betyder noget."),
        ("Systemintegration", "Webshop, regnskab, CRM og regneark bliver forbundet, så data kun tastes ind én gang og når frem, hvor de skal bruges."),
        ("Skræddersyede virksomhedssystemer", "Ordrer, lager, kunder og service i ét system, sat op på gennemprøvet forretningssoftware og tilpasset jeres måde at arbejde på."),
    ],
    "how_h": "Sådan arbejder vi",
    "how_lede": "Projekter starter i det små, kommer tidligt ud til rigtige brugere og bliver bedre af det, vi lærer.",
    "closing_h": "Har I et problem, som software burde løse?",
    "closing": "Beskriv jeres projekt, jeres krav og det resultat, I ønsker. Vi siger ærligt, om vi kan hjælpe.",
}

COMPANY = {
    "title": "Virksomheden · Logical Knight",
    "desc": "Hvem Logical Knight er, hvorfor virksomheden findes, og hvordan den udvikler fokuseret software til virkelige problemer i virksomheder.",
    "eyebrow": "Virksomheden",
    "h1": "En lille virksomhed til rigtigt arbejde.",
    "lede": "Logical Knight leverer istandsat hardware til virksomheder og udvikler praktisk software til små og voksende virksomheder. Vi finder virkelige problemer og løser dem med omhu.",
    "why_h": "Derfor findes vi",
    "why": ["Meget vigtigt arbejde foregår stadig i regneark, e-mails og folks hukommelse. Stor software er ofte for bred, for dyr eller for svær at tilpasse til én bestemt opgave. Så ender folk med at arbejde uden om deres værktøjer i stedet for med dem.",
            "Vi mener, der er plads til software, der gør én ting godt, forklarer sig selv og er ærlig om, hvad den kan og ikke kan."],
    "care_h": "Problemer, der interesserer os",
    "care": ["Arbejde, der bliver gjort i hånden igen og igen.", "Oplysninger spredt over filer, indbakker og ringbind.",
             "Dokumentation, der skal være rigtig og nem at vise frem.", "Data, som ingen helt stoler på endnu."],
    "team_h": "Lille team. Korte veje.",
    "team": ["Vi arbejder som et lille, fokuseret team. De, der arbejder på et projekt, er tæt på problemet og arbejdet. Derfor kan beslutninger træffes hurtigt, og krav bliver til fungerende software uden lange omveje.",
             "Vi arbejder hurtigt, men ikke skødesløst. Vi holder opgaven klar, tester det, vi bygger, og forbedrer det, der betyder noget."],
    "principles_h": "Hvad god software skal kunne",
    "principles": [("Nyttig før imponerende", "Et værktøj skal spare tid eller forhindre fejl fra den første uge. Funktioner, der kun ser godt ud i en demonstration, kan vente."),
                   ("Klar frem for kompliceret", "Almindelige ord, tydelige skærmbilleder, ingen overraskelser. Hvis noget kræver en manual, har vi mere arbejde foran os."),
                   ("Mennesker bestemmer, hvor det betyder noget", "Software kan kontrollere, sortere og gøre opmærksom på ting. Vigtige beslutninger bliver hos mennesker, og ændringer er altid synlige."),
                   ("Byg, test, lær", "Tidlige versioner kommer ud til rigtige brugere. Vi lytter, og løsningen vokser ud fra virkelig brug, ikke gæt.")],
    "how_h": "Sådan arbejder vi",
    "how_lede": "Projekter starter i det små, kommer tidligt ud til rigtige brugere og bliver bedre af det, vi lærer.",
    "details_h": "Virksomhedsoplysninger",
    "cta_h": "Har I et problem, der er værd at løse?",
    "cta_text": "Fortæl os, hvad der ikke fungerer. Vi læser alle beskeder og svarer på e-mail.",
    "cta": "Fortæl os om projektet", "cta2": "Få et tilbud på hardware",
}


CONTACT = {
    "title": "Fortæl os om jeres projekt · Logical Knight",
    "desc": "Beskriv jeres softwareprojekt for Logical Knight: hvad I har brug for, jeres krav og det resultat, I ønsker. Eller skriv til hello@logicalknight.com.",
    "eyebrow": "Kontakt",
    "h1": "Fortæl os om jeres projekt.",
    "lede": "Vi udvikler software efter jeres krav. Beskriv projektet, hvad softwaren skal kunne, og hvad der skal være bedre bagefter. Nogle få sætninger er nok til at begynde med.",
    "form_h": "Beskriv projektet",
    "name": "Navn", "company": "Virksomhed", "optional": "valgfrit",
    "problem": "Jeres projekt og krav",
    "problem_hint": "For eksempel: Hver uge kopierer vi følgesedler ind i tre regneark. Vi har brug for ét program til fem personer, forbundet med vores regnskab.",
    "outcome": "Hvilket resultat ønsker I?",
    "submit": "Åbn i mit e-mailprogram",
    "how": "Dit e-mailprogram åbner med beskeden udfyldt. Der sendes intet fra denne side; vi modtager den først, når du trykker send i e-mailprogrammet. Vi svarer til den adresse, du skriver fra.",
    "how_api": "Beskeden går direkte til os. Vi svarer på e-mail.",
    "ok": "Tak. Vi har modtaget din besked med referencen {ref}. Vi svarer på e-mail.",
    "sent": "Dit e-mailprogram burde åbne nu. Hvis det ikke sker, så skriv direkte til os på",
    "err_problem": "Beskriv venligst kort jeres projekt.",
    "subject": "Softwareprojekt", "subject_from": "fra",
    "labels": {"name": "Navn", "company": "Virksomhed", "problem": "Projekt og krav", "outcome": "Ønsket resultat"},
    "nojs": "Skriv til os på",
    "next_h": "Hvad sker der så?",
    "next": ["Vi læser beskeden og svarer på e-mail.",
             "Har vi spørgsmål til kravene, stiller vi dem først.",
             "Hvis vi kan hjælpe, får I et skriftligt tilbud. Hvis vi ikke kan, siger vi det."],
    "also_h": "Også velkommen",
    "also": "Faglig viden, konsulenter og mulige partnere. Skriv til samme adresse.",
    "direct_h": "Skriv direkte til os",
    "direct": [("Generelle henvendelser", f'<a href="mailto:{HELLO}">{HELLO}</a>'),
               ("Support til nuværende kunder", f'<a href="mailto:{SUPPORT}">{SUPPORT}</a>'),
               ("Tilbud på hardware", '<a href="/da/hardware/katalog/#quote">Få et tilbud</a>')],
    "privacy": "Hvordan vi behandler e-mails, står i <a href=\"/da/privatlivspolitik/#kontakt\">privatlivspolitikken</a>.",
}


