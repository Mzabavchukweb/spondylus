"""Stałe serwisu: ścieżki, adres, identyfikatory pomiaru, placówki, menu, przekierowania."""
import dataclasses
import hashlib
import pathlib


ROOT = pathlib.Path(__file__).resolve().parent.parent


# Wersja zasobów w adresach (?v=): skrót treści CSS i JS, więc zmienia się tylko po zmianie plików.
WERSJA = hashlib.sha1(b"".join((ROOT / p).read_bytes() for p in ("assets/css/style.css", "assets/js/main.js"))).hexdigest()[:10]


SRC = ROOT / "src" / "pages"


BLOG = ROOT / "src" / "blog"


DIST = ROOT / "dist"
# Anonimowy pomiar treści: wspólny moduł firmy i klucz raportu (poza repozytorium); tylko build produkcyjny.
POMIAR_SKUTECZNOSCI = pathlib.Path.home() / "Desktop/2026/firma/system/skutecznosc"
KLUCZE_POMIARU = pathlib.Path.home() / "Desktop/2026/firma/.sekrety/skutecznosc.json"


SITE = "https://spondylus.pl"
OG_DOMYSLNY = "/assets/img/og-spondylus.jpg"  # obraz udostępniania dla stron bez własnego (1200x630)
# Strony klienta wdrażane osobno, poza tym repo (katalog na serwerze zostaje bez zmian): linki do nich są poprawne,
# a sitemap.xml ma ich adres bez daty zmiany (tej daty nie znamy).
STRONY_OSOBNE = ["/wozki-na-nfz/"]


@dataclasses.dataclass
class Ustawienia:
    """Ustawienia jednego przebiegu budowania (z linii poleceń)."""
    # Podgląd na GitHub Pages: adresy z prefiksem (np. /spondylus), cała kopia ukryta przed Google,
    # canonical dalej wskazuje spondylus.pl, żeby podgląd nie konkurował z prawdziwą stroną.
    podglad: str = ""
    # Kontrole w CI: build produkcyjny bez anonimowego pomiaru treści (jego pliki są poza repozytorium, w firma/system).
    pomiar_skutecznosci: bool = True


USTAWIENIA = Ustawienia()


# GA4 jak na starej stronie. main.js ładuje gtag.js dopiero po zgodzie na statystyki (nic w <head>, bez noscript);
# jedno wdrożenie GA = jeden page_view. Kontenera GTM ze starej strony nie ładujemy (README, „Pomiar”).
GA4 = "G-YJRR4EB0F8"
ZGODA_WERSJA = 3   # zmiana wymusza ponowne pytanie o zgodę (stare „spondylus-cookies” = brak zgody); 3: zgoda obejmuje też numer wizyty w pomiarze treści
ZGODA_DNI = 180    # ważność wyboru i cookies _ga, bez przedłużania przy kolejnych wizytach


WERYFIKACJA = "lbUk6mZ_tkEB4CB4ezk1PtR3wNAIBQ8iYaYgEqLZlIA"   # Google Search Console (meta ze starej strony)


TELEFON = "665 035 035"
TELEFON_MIEDZYNARODOWY = "+48665035035"
TELEFON_LINK = f"tel:{TELEFON_MIEDZYNARODOWY}"
EMAIL = "doktor@spondylus.pl"
TEMATY_FORMULARZA = ["Wizyta i rejestracja", "Zaopatrzenie medyczne i refundacja NFZ", "Inne"]
PROASSIST_FIRMA = "ps-c618-rtj24"  # konto rejestracji online ProAssist

# Kalendarze specjalistów w ProAssist (te same co na starej stronie). Przycisk data-person="<adres profilu>" otwiera kalendarz osoby;
# imię i placówkę bierzemy z metadanych profilu („osoba:”). Olga Veremiienko zapisuje przez Booksy (link na jej profilu).
KALENDARZE_OSOB = {
    "aleksandra-florkowska-podolog": "ps-u5933-bvjr7",
    "adam-kaminski": "ps-u11617-1h3bct",
    "dawid-pacek": "ps-u5938-v46wf",
    "dominika-izykowicz": "ps-u10401-96k23",
    "gabriela-majorczyk": "ps-u5089-1efoxc",
    "joanna-ligocka": "ps-u5949-sdkv4",
    "magdalena-salabon": "ps-u5923-1fz596",
    "marika-wachowiak-podolog": "ps-u8091-6j21y",
    "michal-pyrzowski": "ps-u9950-142py6",
    "piotr-salapa": "ps-u5944-qfwfs",
    "rafal-perkowski": "ps-u5950-1m0687",
    "rafal-przybylski": "ps-u5942-161tr4",
    "tomasz-dudzik": "ps-u5943-sncgk",
    "tomasz-gnus": "ps-u5924-17szlp",
    "tomasz-zdeb-fizjoterapeuta": "ps-u6029-icx7m",
}

# Jedno źródło danych placówek: nagłówek, stopka, okno rejestracji, dane strukturalne, llms.txt i main.js (JSON w stopce).
PLACOWKI = {
    "szczecin-jp": {"krotko": "Szczecin, al. Jana Pawła II 36", "etykieta": "Szczecin, centrum", "strona": "/placowka-szczecin-centrum/", "proassist": "ps-v1212-y3d5s",
                    "nazwa": "Spondylus Szczecin, centrum", "ulica": "al. Jana Pawła II 36", "kod": "70-453",
                    "miasto": "Szczecin", "wew": "1", "od": "09:00", "do": "18:00", "geo": (53.43460, 14.54550), "wizytowka": "Spondylus - Fizjoterapia | Rehabilitacja | Podologia",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=al.+Jana+Paw%C5%82a+II+36+Szczecin"},
    "szczecin-ul": {"krotko": "Szczecin Pogodno, ul. Unii Lubelskiej 2B", "etykieta": "Szczecin, Pogodno", "strona": "/placowka-szczecin-pogodno/", "proassist": "ps-v2043-5gi56",
                    "nazwa": "Spondylus Szczecin Pogodno", "ulica": "ul. Unii Lubelskiej 2B", "kod": "71-252",
                    "miasto": "Szczecin", "wew": "2", "od": "08:00", "do": "19:00", "geo": (53.45115, 14.51100), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Przychodnia Specjalistyczna",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Unii+Lubelskiej+2B+Szczecin"},
    "koszalin": {"krotko": "Koszalin, ul. Jana Pawła II 21", "etykieta": "Koszalin", "strona": "/placowka-koszalin/", "proassist": "ps-v1322-4ojyp",
                    "nazwa": "Spondylus Koszalin", "ulica": "ul. Jana Pawła II 21", "kod": "75-452",
                 "miasto": "Koszalin", "wew": "4", "od": "09:00", "do": "18:00", "geo": (54.20543, 16.18616), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Gabinety Specjalistów",
                 "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Jana+Paw%C5%82a+II+21+Koszalin"},
}




# Menu: dwie wyróżnione zakładki z listą kategorii. Pozycja: adres, ikona (ikony.py),
# nazwa, opis (teksty klienta), obraz (piktogram z assets/img/ilu albo zdjęcie produktu z assets/img/produkty).
MENU_OFERTA = [
    ("/rehabilitacja-2/", "spine", "Rehabilitacja i fizjoterapia", "Terapia bólu, rehabilitacja po urazach i operacjach", "ilu/kolo-rehabilitacja"),
    ("/konsultacje-lekarskie/", "stethoscope", "Konsultacje lekarskie", "Ortopeda, neurolog i neurochirurg", "ilu/kolo-lekarze"),
    ("/zakres-uslug-diagnostycznych/", "scan", "Diagnostyka postawy i stóp", "Badanie postawy, stóp i chodu", "ilu/kolo-diagnostyka"),
    ("/medycyna-sportowa/", "run", "Medycyna sportowa", "Badania i powrót do treningu", "ilu/kolo-sport"),
    ("/dietetyka/", "leaf", "Dietetyka", "Żywienie dopasowane do zdrowia i aktywności", "ilu/kolo-dietetyka"),
    ("/medycyna-estetyczna/", "sparkle", "Medycyna estetyczna", "Zabiegi pod opieką zespołu medycznego", "ilu/kolo-estetyka"),
    ("/podologia/", "foot", "Podologia", "Pielęgnacja stóp, odciski, wrastające paznokcie", "ilu/kolo-podologia"),
    ("/oferta/", "grid", "Wszystkie usługi", "Pełna oferta i programy", None),
]
MENU_WYROBY = [
    ("/wkladki-i-obuwie/", "foot", "Wkładki i obuwie", "Wkładki indywidualne i seryjne, obuwie zdrowotne", "produkty/wkladki"),
    ("/ortezy-i-stabilizatory/", "shield", "Ortezy i stabilizatory", "Dobór do wskazań i codziennej aktywności", "produkty/ortezy"),
    ("/wyroby-uciskowe/", "layers", "Wyroby uciskowe", "Podkolanówki, pończochy i kompresja", "produkty/uciskowe"),
    ("/wozki-inwalidzkie/", "wozek", "Wózki, balkoniki i kule", "Sprzęt do poruszania się w domu i poza nim", "produkty/wozki"),
    ("/lozka-rehabilitacyjne/", "bed", "Łóżka i sprzęt do domu", "Łóżka, poduszki, sprzęt do codziennej opieki", "produkty/lozka"),
    ("/produkty-chlonne/", "drop", "Produkty chłonne i stomijne", "Zaopatrzenie stomijne, higiena i pielęgnacja", "produkty/chlonne"),
    ("/dobierz-sprzet/", "search", "Dobierz sprzęt do problemu", "Zacznij od potrzeby, pomożemy wybrać", "ilu/diagnoza"),
    ("/zaopatrzenie-medyczne/", "grid", "Wszystkie wyroby", "Pełna lista wyrobów medycznych", None),
]
# Pozostałe pozycje menu (drugi rząd na komputerze); „Dla pacjenta” stoi przed ostatnią.
MENU_LINKI = [
    ("/refundacja/", "Refundacja NFZ i dofinansowania"),
    ("/kadra/", "Nasza kadra"),
    ("/kontakt/", "Placówki i kontakt"),
    ("/cennik/", "Cennik"),
    ("/o-nas/", "O nas"),
    ("/#opinie", "Opinie pacjentów"),
]
# Kolejność usług w stopce (nazwy z MENU_OFERTA)
STOPKA_OFERTA = ["/rehabilitacja-2/", "/zakres-uslug-diagnostycznych/", "/medycyna-sportowa/", "/konsultacje-lekarskie/",
                 "/dietetyka/", "/medycyna-estetyczna/", "/podologia/"]
MENU_PACJENT = [
    ("/pierwsza-wizyta/", "Pierwsza wizyta"),
    ("/#programy", "Programy i wsparcie"),
    ("/blog/", "Poradniki"),
    ("/pierwsza-wizyta/#pytania", "Najczęstsze pytania"),
]


PROGRAMY = [
    ("/zdrowa-nozka-i-kregoslup/", "Zdrowa Nóżka i Kręgosłup"),
    ("/aktywny-senior/", "Aktywny Senior"),
    ("/mobilny-podolog/", "Mobilny Podolog"),
    ("/oferta/", "Pełna oferta"),
]


PRZEKIEROWANIA = [
    # puste podstrony z noindex i martwe linki starej strony (7.12.2026)
    ("podologia/diagnostyka/badanie-abi", "/podologia/diagnostyka/"),
    ("podologia/leczenie-zmian-skornych", "/podologia/pielegnacja-i-leczenie/"),
    ("dofinansowanie-do-wozka-elektrycznego", "/refundacja/"),
    # profile usunięte przez klienta (4.12.2026)
    ("agnieszka-popkowska-dietetyk", "/kadra/"),
    ("kinga-mackowiak", "/kadra/"),
    ("marta-rojewska-podolog", "/kadra/"),
    ("weronika-kujawska", "/kadra/"),
    # trzy kopie rejestracji i podstrony rejestracji placówek → jedna strona
    ("rejestracja", "/rejestracja-online/"),
    ("rejestracja-wizyty", "/rejestracja-online/"),
    ("rejestracja-szczecin-spec", "/rejestracja-online/"),
    ("rejestracja-szczecin-uslugi", "/rejestracja-online/"),
    ("rejestracja-szczecin-unii-lubelskiej-specjalisci", "/rejestracja-online/"),
    ("rejestracja-szczecin-unii-lubelskiej-uslugi", "/rejestracja-online/"),
    ("rejestracja-koszalin-spec", "/rejestracja-online/"),
    ("rejestracja-koszalin-uslugi", "/rejestracja-online/"),
    # stare podstrony usług (noindex w WP) → strona usługi
    ("rehabilitacja", "/rehabilitacja-2/"),
    ("masaze-terapeutyczne", "/rehabilitacja-2/"),
    ("drenaz-limfatyczny", "/rehabilitacja-2/"),
    ("drenaz-pneumatyczny", "/rehabilitacja-2/"),
    ("diagnostyka-komputerowa-stop", "/zakres-uslug-diagnostycznych/"),
    ("analiza-skladu-ciala", "/dietetyka/"),
    ("centrum-medyczne-koszalin", "/placowka-koszalin/"),
    ("korekta-wrastajacych-paznokci", "/podologia/korekta-wrastajacych-paznokci/"),
    ("pedicure-medyczny", "/podologia/pielegnacja-i-leczenie/pedicure-medyczny/"),
    ("usuwanie-odciskow", "/podologia/pielegnacja-i-leczenie/usuwanie-odciskow/"),
    ("category/blog", "/blog/"),
    # strona starej witryny (2017), Google wciąż ją sprawdza; niemowlęta 0-1 są na stronie rehabilitacji (14.12.2026)
    ("diagnostyka/diagnoza-neurologiczna-dzieci-0-1-r", "/rehabilitacja-2/"),
    # mapy strony Yoast zgłoszone w Search Console → jedna mapa
    ("sitemap_index\\.xml", "/sitemap.xml"),
    ("page-sitemap\\.xml", "/sitemap.xml"),
    ("post-sitemap\\.xml", "/sitemap.xml"),
]


USUNIETE = ["koszyk", "produkty", "zamowienie", "login", "kion", "membership-account(/.*)?", "wp-admin(/.*)?",
            "wp-json(/.*)?", "author/.*", "tag/.*",
            # stary WordPress został na serwerze: jego pliki PHP nie mogą się uruchamiać (index.php i wp-cron.php startowały cały WordPress)
            "index\\.php(/.*)?", "wp-[a-z-]+\\.php", "xmlrpc\\.php", "wp-(?:includes|content)/.*\\.php", "readme\\.html", "license\\.txt",
            # strony spamowe dopisane do starego WordPressa (kasyna, zakłady), Search Console 14.12.2026: 410 zamiast 404, szybsze usunięcie z Google
            ".*(?:casino|kasyn|bez-depozytu|zaklady-|les-paris-).*"]


