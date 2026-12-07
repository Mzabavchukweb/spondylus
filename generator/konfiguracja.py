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


SITE = "https://spondylus.pl"
OG_DOMYSLNY = "/assets/img/og-spondylus.jpg"  # obraz udostępniania dla stron bez własnego (1200x630)


@dataclasses.dataclass
class Ustawienia:
    """Ustawienia jednego przebiegu budowania (z linii poleceń)."""
    # Podgląd na GitHub Pages: adresy z prefiksem (np. /spondylus), cała kopia ukryta przed Google,
    # canonical dalej wskazuje spondylus.pl, żeby podgląd nie konkurował z prawdziwą stroną.
    podglad: str = ""


USTAWIENIA = Ustawienia()


GA4, GTM = "G-YJRR4EB0F8", "GTM-PB32PJXN"                 # te same identyfikatory co na starej stronie


WERYFIKACJA = "lbUk6mZ_tkEB4CB4ezk1PtR3wNAIBQ8iYaYgEqLZlIA"   # Google Search Console (meta ze starej strony)


TELEFON = "665 035 035"
TELEFON_LINK = "tel:+48665035035"
EMAIL = "doktor@spondylus.pl"
PROASSIST_FIRMA = "ps-c618-rtj24"  # konto rejestracji online ProAssist

# Jedno źródło danych placówek: nagłówek, stopka, okno rejestracji, dane strukturalne, llms.txt i main.js (JSON w stopce).
PLACOWKI = {
    "szczecin-jp": {"krotko": "Szczecin, al. Jana Pawła II 36", "etykieta": "Szczecin, centrum", "strona": "/placowka-szczecin-centrum/", "proassist": "ps-v1212-y3d5s",
                    "nazwa": "Spondylus Szczecin, centrum", "ulica": "al. Jana Pawła II 36", "kod": "70-453",
                    "miasto": "Szczecin", "wew": "1", "od": "09:00", "do": "18:00", "geo": (53.43460, 14.54550), "wizytowka": "Spondylus - Fizjoterapia | Rehabilitacja | Podologia",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=al.+Jana+Pawła+II+36+Szczecin"},
    "szczecin-ul": {"krotko": "Szczecin Pogodno, ul. Unii Lubelskiej 2B", "etykieta": "Szczecin, Pogodno", "strona": "/placowka-szczecin-pogodno/", "proassist": "ps-v2043-5gi56",
                    "nazwa": "Spondylus Szczecin Pogodno", "ulica": "ul. Unii Lubelskiej 2B", "kod": "71-252",
                    "miasto": "Szczecin", "wew": "2", "od": "08:00", "do": "19:00", "geo": (53.45115, 14.51100), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Przychodnia Specjalistyczna",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Unii+Lubelskiej+2B+Szczecin"},
    "koszalin": {"krotko": "Koszalin, ul. Jana Pawła II 21", "etykieta": "Koszalin", "strona": "/placowka-koszalin/", "proassist": "ps-v1322-4ojyp",
                    "nazwa": "Spondylus Koszalin", "ulica": "ul. Jana Pawła II 21", "kod": "75-452",
                 "miasto": "Koszalin", "wew": "4", "od": "09:00", "do": "18:00", "geo": (54.20543, 16.18616), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Gabinety Specjalistów",
                 "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Jana+Pawła+II+21+Koszalin"},
}


IKONA_OBSZARU = {"foot": "podologia", "spine": "rehabilitacja", "scan": "diagnostyka", "run": "sport", "stethoscope": "lekarze", "leaf": "dietetyka", "sparkle": "estetyka", "crutch": "zaopatrzenie"}


OBSZARY = [
    ("/rehabilitacja-2/", "spine", "Rehabilitacja i fizjoterapia", "Ortopedyczna, pooperacyjna i neurologiczna"),
    ("/konsultacje-lekarskie/", "stethoscope", "Konsultacje lekarskie", "Ortopeda, neurolog, neurochirurg"),
    ("/zakres-uslug-diagnostycznych/", "scan", "Diagnostyka postawy i stóp", "Postawa, stopy i diagnostyka sportowa"),
    ("/medycyna-sportowa/", "run", "Medycyna sportowa", "Kontuzje i powrót do treningu"),
    ("/dietetyka/", "leaf", "Dietetyka", "Kliniczna i sportowa, wsparcie terapii"),
    ("/medycyna-estetyczna/", "sparkle", "Medycyna estetyczna", "Zabiegi pod opieką zespołu medycznego"),
    ("/podologia/", "foot", "Podologia", "Pielęgnacja stóp, odciski, wrastające paznokcie"),
    ("/zaopatrzenie-medyczne/", "crutch", "Zaopatrzenie medyczne", "Wkładki, obuwie i sprzęt, także z NFZ"),
]


# Menu „Wyroby medyczne” i „Dla pacjenta” (układ menu klienta, 4.12.2026), wygląd nasz
WYROBY_MENU = [
    ("/wkladki-i-obuwie/", "wkladka", "Wkładki i obuwie", "Indywidualne wkładki, obuwie zdrowotne"),
    ("/ortezy-i-stabilizatory/", "ikona-klamra", "Ortezy i stabilizatory", "Kolano, kręgosłup, nadgarstek, kostka"),
    ("/wyroby-uciskowe/", "kompresja", "Wyroby uciskowe", "Pończochy i rękawy kompresyjne"),
    ("/wozki-inwalidzkie/", "wozek", "Wózki, balkoniki i kule", "Sprzęt do poruszania się"),
    ("/lozka-rehabilitacyjne/", "sprzet", "Łóżka i sprzęt do domu", "Opieka nad osobą leżącą"),
    ("/zaopatrzenie-medyczne/#pielegnacja", "ikona-plaster", "Produkty chłonne i stomijne", "Pielęgnacja i zaopatrzenie"),
    ("/dobierz-sprzet/", "kontrola", "Dobierz sprzęt do problemu", "Pomożemy wybrać właściwy wyrób"),
    ("/refundacja/", "dokumenty", "Refundacja NFZ i PFRON", "Jak skorzystać z dofinansowania"),
]


PACJENT_MENU = [
    ("/pierwsza-wizyta/", "zapis", "Pierwsza wizyta", "Jak się przygotować i co zabrać"),
    ("/#programy", "program-dzieci", "Programy i wsparcie", "Zdrowa Nóżka, Aktywny Senior, Mobilny Podolog"),
    ("/blog/", "ikona-ksiazeczka", "Poradniki", "Porady specjalistów"),
    ("/#pytania", "ikona-notatnik", "Najczęstsze pytania", "Odpowiedzi rejestracji"),
    ("/kontakt/", "telefon", "Kontakt z rejestracją", "Infolinia 665 035 035"),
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
    # stare podstrony podologii z WordPressa (sitemap 6.12.2026) → strona Podologia
    # profile usunięte przez klienta (4.12.2026), źródła w src/wycofane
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
    ("podologia/.+", "/podologia/"),
    ("korekta-wrastajacych-paznokci", "/podologia/"),
    ("pedicure-medyczny", "/podologia/"),
    ("usuwanie-odciskow", "/podologia/"),
    ("category/blog", "/blog/"),
    # mapy strony Yoast zgłoszone w Search Console → jedna mapa
    ("sitemap_index\\.xml", "/sitemap.xml"),
    ("page-sitemap\\.xml", "/sitemap.xml"),
    ("post-sitemap\\.xml", "/sitemap.xml"),
]


USUNIETE = ["koszyk", "produkty", "zamowienie", "login", "kion", "membership-account(/.*)?", "wp-admin(/.*)?",
            "wp-login\\.php", "xmlrpc\\.php", "wp-json(/.*)?", "author/.*", "tag/.*"]


MIESIACE = "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()
