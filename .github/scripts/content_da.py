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
    "nav": [("hardware", "Hardware"), ("buying", "Sådan køber du"), ("software", "Software"), ("company", "Virksomheden"), ("contact", "Kontakt")],
    "cta": "Få et tilbud", "tagline": "Istandsat hardware til forhandlere.", "contact_q": "Stil et spørgsmål",
    "how": "Sådan arbejder vi", "catalogue": "Katalog", "services": "Softwareydelser (kommer senere)",
    "f_company": "Virksomheden", "f_hardware": "Hardware", "f_software": "Software", "f_legal": "Juridisk", "privacy": "Privatlivspolitik",
    "imprint": "Juridiske oplysninger",
    "rights": "Alle rettigheder forbeholdes.", "privacy_settings": "Privatlivsindstillinger", "footer_label": "Sidefod",
}



HOME2 = {
    "title": "Logical Knight | Brugt IT-udstyr til virksomheder og forhandlere",
    "desc": "Vi hjælper virksomheder og forhandlere med at finde istandsatte bærbare, computere, smartphones og tablets. Skriv, hvilke modeller og hvor mange I har brug for, så udarbejder vi et tilbud.",
    "h1": "Brugt IT-udstyr til virksomheder og forhandlere",
    "lede": "Når en virksomhed køber brugt udstyr, handler det om mere end en god pris. I skal også vide, hvilken stand enhederne er i, hvad der følger med, og om antallet passer til jeres behov. Se udvalgte produkter i vores katalog, eller send os en liste over det, I leder efter.",
    "divisions_h": "Hvad har I brug for?",
    "hw_h": "Hardware", "hw": "Vi finder istandsatte bærbare, computere, smartphones og tablets. Hvis en anden model kan opfylde jeres krav til en bedre pris, forklarer vi forskellene og viser den separat.",
    "hw_cta1": "Se kataloget", "hw_cta2": "Om vores hardware",
    "sw_h": "Software", "sw": "Vi udvikler også software til virksomheder, der vil bruge mindre tid på gentaget arbejde, for eksempel at klargøre produktdata, holde styr på udstyr eller samle oplysninger fra flere systemer. Hvis noget i jeres hverdag tager længere tid, end det burde, så fortæl os, hvordan I gør det i dag.",
    "sw_cta1": "Vores softwareydelser (kommer senere)", "sw_cta2": "Fortæl os om projektet",
    "quote_h": "Sådan får I et tilbud",
    "quote_lede": "Start med model og antal. Vi undersøger, hvad der er tilgængeligt, før I beslutter jer.",
}

# Only the parts of the former homepage that are still used (steps and the company band).
HOME = {
    "steps": [("Lyt", "Vi begynder hos de mennesker, der har problemet, og med den måde, arbejdet bliver gjort på i dag."),
              ("Byg", "Vi bygger den mindste version, der virkelig hjælper. Intet ekstra."),
              ("Test", "Rigtige brugere prøver den med rigtigt arbejde. Det er her, vi lærer mest."),
              ("Forbedr", "Vi retter det, der er uklart, beholder det, der virker, og bygger videre derfra.")],
    "company_h": "Hvem står bag Logical Knight?",
    "company": ["Logical Knight er en lille virksomhed i Sønderborg. Vores kunder skal vide, hvad de køber, hvad der følger med, og hvad de betaler for. Skriv direkte til os, hvis I har spørgsmål til et tilbud eller et softwareprojekt."],
    "company_cta": "Mere om virksomheden",
}

HARDWARE = {
    "title": "Istandsat hardware til virksomheder · Logical Knight",
    "desc": "Er en bestemt model vigtigst, eller har I en fast pris pr. enhed i tankerne? Skriv, hvor mange I skal bruge, og hvilke brugsspor I kan acceptere.",
    "eyebrow": "Hardware",
    "h1": "Brugt IT til virksomheder",
    "lede": "Er en bestemt model vigtigst, eller har I en fast pris pr. enhed i tankerne? Skriv, hvor mange I skal bruge, og hvilke brugsspor I kan acceptere.",
    "cta1": "Se kataloget", "cta2": "Få et tilbud",
    "how0_nolist": "Fortæl os, hvilke modeller I har brug for, eller beskriv, hvad udstyret skal bruges til.",
    "cats_h": "Det leverer vi",
    "grades_h": "Stand",
    "grades_lede": "Istandsat udstyr kan se forskelligt ud. Standen beskriver udseendet; kendte fejl, udskiftede dele og manglende tilbehør oplyser vi særskilt, og den stand, der gælder, står i jeres tilbud. Skriv gerne, hvis I har krav til batteritilstand, tastaturlayout, SIM-type eller dokumentation for datasletning.",
    "how_h": "Sådan foregår et køb",
    "how": [("Fortæl os, hvad I har brug for", "Send os de modeller, specifikationer og antal, I søger. Er I i tvivl om modellen, så skriv, hvad udstyret skal bruges til."),
            ("Vi undersøger tilgængeligheden", "Vi gennemgår det tilgængelige udstyr, stand, specifikationer og handelsvilkår."),
            ("I modtager et tilbud", "Vi udarbejder et skriftligt tilbud med produkter, priser, medfølgende tilbehør og gældende vilkår."),
            ("Bekræft ordren", "Gennemgå tilbuddet, og sig til, hvis noget skal ændres. Vi bekræfter den endelige tilgængelighed og ordredetaljerne, før vi går videre."),
            ("Levering og hjælp bagefter", "Når de aftalte betingelser er opfyldt, sørger vi for de næste skridt i jeres ordre og hjælper gerne med spørgsmål om udstyret.")],
    "who_h": "Hvem vi leverer til",
    "who": ["Virksomheder, der udstyrer teams og kontorer.", "Skoler og organisationer.", "Forhandlere i Europa og på internationale markeder, også i Afrika. Køber I til videresalg, så send os modeller, antal, budget og destinationsland; passer en anden model bedre til jeres marked, viser vi den separat."],
    "note": "Internationale ordrer vurderes enkeltvis: tilgængelighed, betalingsvilkår, levering og gældende omkostninger bekræftes, før en ordre accepteres. Priser og vilkår oplyses kun i det enkelte skriftlige tilbud. Hjemmesiden viser hverken priser eller lagerbeholdning.",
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
        "desc": "Skriv for eksempel, at I søger ti HP EliteBook 840 G8 med 16 GB RAM og opladere. Fortæl os gerne, om andre modeller også kan bruges.",
        "eyebrow": "Forespørgsel på hardware", "h1": "Få et tilbud på udstyr",
        "lede": "I behøver ikke en detaljeret specifikation. Model, antal og et omtrentligt budget er nok, for eksempel: 10 HP EliteBook med 16 GB RAM og 256 GB SSD, stand B eller bedre, med oplader.",
        "cats_h": "Vælg en kategori", "message": "Hvad har I brug for?",
        "message_hint": "For eksempel: 20 bærbare computere med 14-tommer skærm, 16 GB RAM og dansk tastatur, stand A eller B.",
        "err_items": "Beskriv venligst kort, hvad I har brug for.",
    },
}

SOFTWARE = {
    "title": "Softwareudvikling, automatisering, AI og dataanalyse · Logical Knight",
    "desc": "Forestil jer, at I scanner et serienummer én gang, og det så står på både reparationssedlen og pakkelisten. Det er den slags opgaver, vi udvikler software til.",
    "eyebrow": "Software",
    "h1": "Software til jeres arbejdsgange",
    "lede": "Forestil jer, at I scanner et serienummer én gang, og det så står på både reparationssedlen og pakkelisten. Det er den slags opgaver, vi udvikler software til.",
    "cta1": "Fortæl os om projektet", "cta2": "Sådan arbejder vi", "coming": "Kommer senere", "coming_text": "Vores softwareydelser er endnu ikke åbne for nye projekter. Siden beskriver, hvad vi planlægger at tilbyde. Indtil videre koncentrerer vi os om hardware til forhandlere.",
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
    "desc": "Logical Knight er en lille virksomhed i Sønderborg. Vi hjælper virksomheder og forhandlere med at finde brugt IT-udstyr, der passer, og vi udvikler software til det daglige arbejde.",
    "eyebrow": "Virksomheden",
    "h1": "Om Logical Knight",
    "lede": "Logical Knight er en lille virksomhed i Sønderborg. Vi hjælper virksomheder og forhandlere med at finde brugt IT-udstyr, der passer, og vi udvikler software til det daglige arbejde. Nogle gange giver den nyeste model mening; andre gange klarer en lidt ældre model opgaven lige så godt til en langt lavere pris.",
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
    "cta_h": "Leder du efter hardware?",
    "cta_text": "Send os de modeller og antal, du har brug for. Vi svarer på e-mail.",
    "cta": "Fortæl os om projektet", "cta2": "Få et tilbud på hardware",
}


CONTACT = {
    "title": "Fortæl os om jeres projekt · Logical Knight",
    "desc": "Beskriv en opgave fra hverdagen. Hvad gør I manuelt, og hvor opstår fejlene? Undlad personlige kundeoplysninger.",
    "eyebrow": "Kontakt",
    "h1": "Hvad vil I gerne ændre?",
    "lede": "Beskriv en opgave fra hverdagen. Hvad gør I manuelt, og hvor opstår fejlene? Undlad personlige kundeoplysninger.",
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


