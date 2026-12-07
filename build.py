#!/usr/bin/env python3
"""Składa strony prototypu z treści w src/pages/*.html i wspólnych części (nagłówek, stopka, okno rejestracji).

Każda strona w src/pages zaczyna się od komentarzy z metadanymi:
<!-- title: ... -->
<!-- desc: ... -->
<!-- nav: home | oferta | kadra | blog | kontakt -->
"""
import datetime
import html as htmlmod
from html.parser import HTMLParser
import json
import os
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).parent
WERSJA = str(int(max((ROOT / "assets/css/style.css").stat().st_mtime, (ROOT / "assets/js/main.js").stat().st_mtime)))
SRC = ROOT / "src" / "pages"
BLOG = ROOT / "src" / "blog"
DIST = ROOT / "dist"
SITE = "https://spondylus.pl"
# Podgląd na GitHub Pages: `python3 build.py --podglad /spondylus` (adresy z prefiksem, cała kopia ukryta przed Google,
# canonical dalej wskazuje spondylus.pl, żeby podgląd nie konkurował z prawdziwą stroną)
PODGLAD = sys.argv[sys.argv.index("--podglad") + 1] if "--podglad" in sys.argv else ""
GA4, GTM = "G-YJRR4EB0F8", "GTM-PB32PJXN"                 # te same identyfikatory co na starej stronie
WERYFIKACJA = "lbUk6mZ_tkEB4CB4ezk1PtR3wNAIBQ8iYaYgEqLZlIA"   # Google Search Console (meta ze starej strony)

PLACOWKI = {
    "szczecin-jp": {"nazwa": "Spondylus Szczecin, centrum", "ulica": "al. Jana Pawła II 36", "kod": "70-453",
                    "miasto": "Szczecin", "wew": "1", "od": "09:00", "do": "18:00", "geo": (53.43460, 14.54550), "wizytowka": "Spondylus - Fizjoterapia | Rehabilitacja | Podologia",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=al.+Jana+Pawła+II+36+Szczecin"},
    "szczecin-ul": {"nazwa": "Spondylus Szczecin Pogodno", "ulica": "ul. Unii Lubelskiej 2B", "kod": "71-252",
                    "miasto": "Szczecin", "wew": "2", "od": "08:00", "do": "19:00", "geo": (53.45115, 14.51100), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Przychodnia Specjalistyczna",
                    "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Unii+Lubelskiej+2B+Szczecin"},
    "koszalin": {"nazwa": "Spondylus Koszalin", "ulica": "ul. Jana Pawła II 21", "kod": "75-452",
                 "miasto": "Koszalin", "wew": "4", "od": "09:00", "do": "18:00", "geo": (54.20543, 16.18616), "wizytowka": "Spondylus Centrum Zaopatrzenia Medycznego i Gabinety Specjalistów",
                 "mapa": "https://www.google.com/maps/dir/?api=1&destination=ul.+Jana+Pawła+II+21+Koszalin"},
}


def esc(t):
    return htmlmod.escape(htmlmod.unescape(t or ""), quote=True)

ICONS = {
    "wozek": '<path d="M4.5 3.5h2.25l1.25 8h6.5"/><path d="M7.5 7.5h5"/><path d="M14.5 11.5l2 5h3"/><circle cx="10" cy="16.5" r="4.5"/><circle cx="10" cy="16.5" r="1"/><circle cx="18.5" cy="20" r="1.3"/>',
    "phone": '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "chev-right": '<path d="m9 6 6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h10"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.4 7.5 9.5 4.3-1.1 7.5-4.9 7.5-9.5V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.2a6.5 6.5 0 0 1 3.5 5.8"/>',
    "spine": '<rect x="8" y="2.5" width="8" height="3.5" rx="1.6"/><rect x="7" y="8" width="10" height="3.5" rx="1.6"/><rect x="7.5" y="13.5" width="9" height="3.5" rx="1.6"/><rect x="8.5" y="19" width="7" height="2.8" rx="1.4"/>',
    "foot": '<path d="M8.5 21c-2.4 0-3.5-1.7-3.5-4 0-3 2-4.5 2-8 0-2.5 1.5-4 3.5-4S14 6.6 14 9c0 3.5-1 4.5-1 7.5 0 2.5-1.6 4.5-4.5 4.5z"/><circle cx="16.5" cy="5" r="1.3"/><circle cx="19" cy="7.8" r="1.1"/><circle cx="19.8" cy="11" r="1"/>',
    "run": '<circle cx="14.5" cy="4.5" r="2"/><path d="M8 21l2.5-5.5 3 2.5V22M6 11.5l3-3.5 4.5.5 2.5 3.5 3 1M10.5 15.5 13 9"/>',
    "scan": '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16"/><path d="M12 7v10M9 9.5h6M9.5 14.5h5"/>',
    "leaf": '<path d="M5 19c0-8 5-13 15-14-1 10-6 15-14 15"/><path d="M5 19c3-4 6-7 10-9"/>',
    "sparkle": '<path d="M12 3.5 13.8 10 20.5 12l-6.7 2L12 20.5 10.2 14 3.5 12l6.7-2z"/><path d="M19 3v3M17.5 4.5h3"/>',
    "crutch": '<path d="M9 3h6M12 3v6M8.5 9h7M12 9v12M10 15h4"/>',
    "cart": '<path d="M3 4h2.5l2.3 11h10l2-8H7"/><circle cx="9.5" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>',
    "stethoscope": '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v2.5a5 5 0 0 0 10 0V13"/><circle cx="20" cy="11" r="2"/>',
    "child": '<circle cx="12" cy="5" r="2.5"/><path d="M8 11h8M12 9v6M9.5 21l2.5-6 2.5 6"/>',
    "home": '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
    "star": '<path d="m12 4 2.4 5 5.4.6-4 3.8 1 5.4L12 16.3 7.2 18.8l1-5.4-4-3.8 5.4-.6z"/>',
    "nail": '<rect x="7" y="3.5" width="10" height="17" rx="5"/><path d="M9.5 9h5"/>',
    "drop": '<path d="M12 3.5s6 6.4 6 10.5a6 6 0 0 1-12 0C6 9.9 12 3.5 12 3.5z"/>',
    "map": '<path d="m3.5 6.5 5.5-2 6 2 5.5-2v13l-5.5 2-6-2-5.5 2z"/><path d="M9 4.5v13M15 6.5v13"/>',
    "a11y": '<circle cx="12" cy="4.5" r="1.8"/><path d="M4.5 8.5 12 10l7.5-1.5M12 10v4.5M12 14.5 9 21M12 14.5l3 6.5"/>',
    "text": '<path d="M4 7V5h11v2M9.5 5v14M7 19h5"/><path d="M14 12v-1.5h6V12M17 10.5V19M15.5 19h3"/>',
    "contrast": '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/>',
    "link": '<path d="M9.5 6.5H7a3.5 3.5 0 0 0 0 7h2.5M14.5 6.5H17a3.5 3.5 0 0 1 0 7h-2.5M8.5 10h7M4 19h16"/>',
    "pause": '<circle cx="12" cy="12" r="8.5"/><path d="M10 9v6M14 9v6"/>',
    "spacing": '<path d="M11 6h9M11 12h9M11 18h9M5.5 4v16M3.5 6.5l2-2.5 2 2.5M3.5 17.5l2 2.5 2-2.5"/>',
    "font": '<path d="M2.5 19 7.5 5l5 14M4.3 14h6.4M20.5 11.5V19"/><circle cx="17.3" cy="15.8" r="3.2"/>',
    "cursor": '<path d="M5.5 3.5 19 11.2l-6.1 1.7 3.2 6.6-2.8 1.3-3.2-6.6-4.6 4z" fill="currentColor" fill-opacity=".18"/>',
    "fb": '<path d="M14 21v-7.5h2.6l.4-3H14V8.7c0-.9.3-1.5 1.6-1.5H17V4.5a19 19 0 0 0-2.3-.1c-2.3 0-3.7 1.4-3.7 3.9v2.2H8.5v3H11V21"/>',
}


IKONA_OBSZARU = {"foot": "podologia", "spine": "rehabilitacja", "scan": "diagnostyka", "run": "sport", "stethoscope": "lekarze", "leaf": "dietetyka", "sparkle": "estetyka", "crutch": "zaopatrzenie"}


def DEMO(h):
    return "" if h != "#" else ' data-demo="1" aria-disabled="true" title="Podstrona w przygotowaniu"'


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def why(nr, tytul, problem, rozwiazanie, efekt):
    """Notatka trybu „Uzasadnienie” dla klienta: problem obecnej strony, rozwiązanie, efekt."""
    return (f'<aside class="why-note" aria-label="Uzasadnienie sekcji"><b><i>{nr}</i>{tytul}</b><dl>'
            f'<div><dt>Obecnie</dt><dd>{problem}</dd></div>'
            f'<div><dt>Propozycja</dt><dd>{rozwiazanie}</dd></div>'
            f'<div><dt>Po co</dt><dd>{efekt}</dd></div></dl></aside>')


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


def header(nav):
    def cur(key):
        return ' aria-current="page"' if nav == key else ""

    def pozycje(lista, kolo=False):
        return "".join(
            f'<a class="mega__item" href="{h}"{DEMO(h)}><img class="mega__ilu" src="assets/img/ilu/{("kolo-" + IKONA_OBSZARU[i]) if kolo else i}.webp" alt="" width="256" height="256" loading="lazy"><div><b>{t}</b><span>{d}</span></div></a>'
            for h, i, t, d in lista)

    def panel(id_, tresc, wszystkie, aside):
        return f'''<div class="mega" id="{id_}">
    <div class="wrap">
      {tresc}
      <div class="mega__aside">{aside}<a class="link-arrow" href="{wszystkie[0]}">{wszystkie[1]} {icon("chev-right")}</a></div>
    </div>
  </div>'''

    zapis = f'''<b>Nie wiesz, do kogo się zapisać?</b>
        <p>Rejestracja dobierze specjalistę i najbliższy termin.</p>
        <a class="btn btn--primary btn--sm" href="tel:+48665035035">{icon("phone")}665 035 035</a>'''
    def przycisk(id_, t, k):
        biezacy = ' class="is-current"' if nav in k else ""
        return f'<button type="button" aria-expanded="false" aria-controls="{id_}" data-mega="{id_}"{biezacy}>{t} {icon("chev")}</button>'
    d_grupa = lambda tytul, lista: f'''<details class="d-grupa"><summary class="d-link">{tytul} {icon("chev")}</summary><div class="d-grupa__lista">{"".join(f'<a href="{h}">{t}</a>' for h, _, t, _ in lista)}</div></details>'''
    return f'''
<a class="sr-only" href="#tresc">Przejdź do treści</a>
<div class="topbar">
  <div class="wrap">
    <div class="topbar__places">
      <a href="placowka-szczecin-centrum.html">{icon("pin")}Szczecin, al. Jana Pawła II 36</a>
      <a href="placowka-szczecin-pogodno.html">{icon("pin")}Szczecin Pogodno, ul. Unii Lubelskiej 2B</a>
      <a href="placowka-koszalin.html">{icon("pin")}Koszalin, ul. Jana Pawła II 21</a>
    </div>
    <div class="topbar__right">
      <div class="topbar__linki"><a href="o-nas.html"{cur("onas")}>O nas</a><a href="kontakt.html"{cur("kontakt")}>Kontakt</a></div>
      <div class="topbar__a11y" role="group" aria-label="Wielkość tekstu">
        <span aria-hidden="true">Tekst</span>
        <button type="button" aria-pressed="true" data-a11y-size="0" aria-label="A, tekst standardowy">A</button>
        <button type="button" aria-pressed="false" data-a11y-size="1" aria-label="A+, tekst większy">A+</button>
        <button type="button" aria-pressed="false" data-a11y-size="2" aria-label="A++, tekst największy">A++</button>
        <button class="topbar__dostepnosc" type="button" aria-expanded="false" aria-controls="a11y-panel" data-a11y-open>Dostępność</button>
      </div>
    </div>
  </div>
</div>
<header class="header" id="header">
  <div class="wrap">
    <a class="header__logo" href="index.html" aria-label="Spondylus, strona główna"><img src="assets/img/logo.webp" alt="Spondylus" width="312" height="97"></a>
    <nav class="nav" aria-label="Menu główne">
      {przycisk("mega", "Oferta medyczna", ("oferta",))}
      {przycisk("mega-wyroby", "Wyroby medyczne", ("wyroby",))}
      <a href="kadra.html"{cur("kadra")}>Specjaliści</a>
      <a href="placowki.html"{cur("placowki")}>Placówki</a>
      <a href="cennik.html"{cur("cennik")}>Cennik</a>
      {przycisk("mega-pacjent", "Dla pacjenta", ("blog", "pacjent"))}
    </nav>
    <div class="header__actions">
      <a class="header__phone" href="tel:+48665035035"><small>Infolinia</small>665 035 035</a>
      <button class="btn btn--primary" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      <button class="a11y-hdr" type="button" aria-label="Ustawienia dostępności" aria-expanded="false" aria-controls="a11y-panel" data-a11y-open>{ikona_dostepnosci()}</button>
      <button class="burger" type="button" aria-label="Otwórz menu" data-drawer-open>{icon("menu")}</button>
    </div>
  </div>
  {panel("mega", pozycje(OBSZARY[:-1], True), ("oferta.html", "Wszystkie usługi"), zapis)}
  {panel("mega-wyroby", pozycje(WYROBY_MENU), ("zaopatrzenie-medyczne.html", "Wszystkie wyroby"), "<b>Wyroby z refundacją NFZ</b><p>Na zlecenie lekarza część kosztów pokrywa NFZ, resztę może dofinansować PCPR.</p>")}
  {panel("mega-pacjent", pozycje(PACJENT_MENU), ("kontakt.html", "Kontakt z rejestracją"), zapis)}
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer__bg" data-drawer-close></div>
  <div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Menu">
    <div class="drawer__top"><a class="drawer__logo" href="index.html"><img src="assets/img/logo.webp" alt="Spondylus, strona główna" width="312" height="97"></a><button class="burger burger--zamknij" type="button" aria-label="Zamknij menu" data-drawer-close>{icon("close")}</button></div>
    <div class="drawer__tresc">
      <div class="drawer__group">Oferta medyczna</div>
      <div class="drawer__areas">{"".join(f'<a href="{h}"><img src="assets/img/ilu/kolo-{IKONA_OBSZARU[i]}.webp" alt="" width="256" height="256" loading="lazy"><span>{t}</span></a>' for h, i, t, d in OBSZARY[:-1])}</div>
      <nav class="drawer__nav" aria-label="Menu na telefonie">
        <a class="d-link" href="oferta.html">Wszystkie usługi {icon("chev-right")}</a>
        {d_grupa("Wyroby medyczne", WYROBY_MENU + [("zaopatrzenie-medyczne.html", "", "Wszystkie wyroby", "")])}
        <a class="d-link" href="kadra.html">Specjaliści {icon("chev-right")}</a>
        <a class="d-link" href="placowki.html">Placówki {icon("chev-right")}</a>
        <a class="d-link" href="cennik.html">Cennik {icon("chev-right")}</a>
        {d_grupa("Dla pacjenta", PACJENT_MENU)}
        <a class="d-link" href="o-nas.html">O nas {icon("chev-right")}</a>
        <a class="d-link" href="kontakt.html">Kontakt {icon("chev-right")}</a>
        <a class="d-link" href="https://spondylus-sklep.pl/" target="_blank" rel="noopener">Sklep internetowy<span class="sr-only"> (otwiera się w nowej karcie)</span> {icon("chev-right")}</a>
      </nav>
      <p class="drawer__info">Infolinia dla wszystkich placówek, od poniedziałku do piątku: Szczecin, centrum i Koszalin 9:00 do 18:00, Pogodno 8:00 do 19:00.</p>
    </div>
    <div class="drawer__akcje">
      <button class="btn btn--primary" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      <a class="btn btn--ghost" href="tel:+48665035035">{icon("phone")}665 035 035</a>
    </div>
  </div>
</div>
'''


def footer():
    return f'''
<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__marka">
        <span class="footer__logo"><img src="assets/img/logo.webp" alt="Spondylus" width="312" height="97" loading="lazy" decoding="async"></span>
        <p>Centrum medyczne w Szczecinie i Koszalinie. Rehabilitacja, diagnostyka i zaopatrzenie medyczne od 1989 roku.</p>
        <div class="footer__kontakt">
          <span class="footer__etykieta">Infolinia dla wszystkich placówek</span>
          <a class="footer__phone" href="tel:+48665035035">665 035 035</a>
          <a class="footer__mail" href="mailto:doktor@spondylus.pl">doktor@spondylus.pl</a>
        </div>
        <button class="btn btn--primary btn--sm" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      </div>
      <div class="footer__kol">
        <details class="f-sekcja" open><summary><h2 class="f-title">Oferta</h2>{icon("chev")}</summary>
        <ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, i, t, d in OBSZARY)}</ul></details>
        <details class="f-sekcja" open><summary><h2 class="f-title">Programy</h2>{icon("chev")}</summary>
        <ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in PROGRAMY)}</ul></details>
      </div>
      <div class="footer__kol">
        <details class="f-sekcja" open><summary><h2 class="f-title">Dla pacjenta</h2>{icon("chev")}</summary>
        <ul>
          <li><a href="pierwsza-wizyta.html">Pierwsza wizyta</a></li>
          <li><a href="kadra.html">Specjaliści</a></li>
          <li><a href="cennik.html">Cennik</a></li>
          <li><a href="dobierz-sprzet.html">Dobierz sprzęt</a></li>
          <li><a href="refundacja.html">Refundacja NFZ</a></li>
          <li><a href="index.html#opinie">Opinie pacjentów</a></li>
          <li><a href="o-nas.html">O nas</a></li>
          <li><a href="blog.html">Poradniki</a></li>
          <li><a href="https://spondylus-sklep.pl/" target="_blank" rel="noopener">Sklep internetowy<span class="sr-only"> (otwiera się w nowej karcie)</span></a></li>
          <li><a href="rejestracja-online.html">Rejestracja online</a></li>
        </ul></details>
      </div>
      <div>
        <h2 class="f-title">Placówki</h2>
        <ul class="footer__placowki">
          <li><b><a href="placowka-szczecin-centrum.html">Szczecin, centrum</a></b><span class="otwarte" data-dni="1-5" data-od="9" data-do="18" hidden></span><span>al. Jana Pawła II 36</span><span class="f-godz">pon. do pt. 9:00 do 18:00, wew. 1</span><a class="f-dojazd" href="https://www.google.com/maps/dir/?api=1&amp;destination=al.+Jana+Pawła+II+36+Szczecin" target="_blank" rel="noopener">Dojazd</a></li>
          <li><b><a href="placowka-szczecin-pogodno.html">Szczecin, Pogodno</a></b><span class="otwarte" data-dni="1-5" data-od="8" data-do="19" hidden></span><span>ul. Unii Lubelskiej 2B</span><span class="f-godz">pon. do pt. 8:00 do 19:00, wew. 2</span><a class="f-dojazd" href="https://www.google.com/maps/dir/?api=1&amp;destination=ul.+Unii+Lubelskiej+2B+Szczecin" target="_blank" rel="noopener">Dojazd</a></li>
          <li><b><a href="placowka-koszalin.html">Koszalin</a></b><span class="otwarte" data-dni="1-5" data-od="9" data-do="18" hidden></span><span>ul. Jana Pawła II 21</span><span class="f-godz">pon. do pt. 9:00 do 18:00, wew. 4</span><a class="f-dojazd" href="https://www.google.com/maps/dir/?api=1&amp;destination=ul.+Jana+Pawła+II+21+Koszalin" target="_blank" rel="noopener">Dojazd</a></li>
        </ul>
        <a class="f-wszystkie" href="placowki.html">Godziny i dojazd do placówek</a>
      </div>
    </div>
    <div class="footer__nfz"><img src="assets/img/nfz.webp" alt="Narodowy Fundusz Zdrowia" width="142" height="57" loading="lazy" decoding="async"><span>Mamy umowę z NFZ na zaopatrzenie w wyroby medyczne: wózki, wkładki, obuwie i sprzęt na zlecenie.</span></div>
    <div class="footer__bottom">
      <span class="footer__prawa"><span>© 2026 Spondylus Wojciech Wetoszka sp.k., <span class="nowrap">NIP 852-182-32-11</span></span><span>Projekt i wykonanie: <a href="https://codingmaks.com">codingmaks.com</a></span></span>
      <span class="footer__linki"><a href="polityka-prywatnosci-i-plikow-cookies.html">Polityka prywatności i cookies</a><a href="regulamin-kart-podarunkowych.html">Regulamin kart podarunkowych</a><a href="regulamin-sportowych-pakietow-medycznych.html">Regulamin pakietów sportowych</a><button class="footer__cookies" type="button" data-cookies-open>Ustawienia cookies</button><a class="footer__fb" href="https://www.facebook.com/doktor.spondylus/" target="_blank" rel="noopener" aria-label="Spondylus na Facebooku">{icon("fb")}</a></span>
    </div>
  </div>
</footer>
<div class="booking" id="booking" aria-hidden="true">
  <div class="booking__backdrop" data-book-close></div>
  <div class="booking__box" role="dialog" aria-modal="true" aria-labelledby="booking-title">
    <button class="booking__close" type="button" aria-label="Zamknij" data-book-close>{icon("close")}</button>
    <h2 id="booking-title">Umów wizytę</h2>
    <div class="booking__steps" aria-hidden="true"><i class="is-done"></i><i></i><i></i></div>
    <div data-step="1">
      <p style="margin-bottom:16px">Wybierz placówkę. Pokażemy kalendarz wolnych terminów tej placówki.</p>
      <div class="options">
        <button class="option" type="button" data-place="szczecin-jp">{icon("pin")}<div><b>Szczecin, al. Jana Pawła II 36</b><span>Usługi i specjaliści</span></div>{icon("chev-right", "chev")}</button>
        <button class="option" type="button" data-place="szczecin-ul">{icon("pin")}<div><b>Szczecin Pogodno, ul. Unii Lubelskiej 2B</b><span>Usługi i specjaliści</span></div>{icon("chev-right", "chev")}</button>
        <button class="option" type="button" data-place="koszalin">{icon("pin")}<div><b>Koszalin, ul. Jana Pawła II 21</b><span>Usługi i specjaliści</span></div>{icon("chev-right", "chev")}</button>
      </div>
    </div>
    <div data-step="2" hidden>
      <button class="booking__back" type="button" data-back="1">{icon("arrow-left")}Zmień placówkę</button>
      <p style="margin:10px 0 16px" data-rodzaj-tytul>Czego szukasz?</p>
      <div class="options">
        <button class="option" type="button" data-rodzaj="uslugi" data-place="koszalin-uslugi">{icon("sparkle")}<div><b>Usługa</b><span>Wybierz usługę, np. fizjoterapię, badanie lub zabieg, i wolny termin</span></div>{icon("chev-right", "chev")}</button>
        <button class="option" type="button" data-rodzaj="spec" data-place="koszalin-spec">{icon("stethoscope")}<div><b>Specjalista</b><span>Wybierz konkretną osobę: fizjoterapeutę lub lekarza</span></div>{icon("chev-right", "chev")}</button>
      </div>
    </div>
    <div data-step="3" hidden>
      <button class="booking__back" type="button" data-back="2" data-back-rodzaj>{icon("arrow-left")}Zmień: usługa czy specjalista</button>
      <p style="margin:10px 0 14px" data-place-name></p>
      <div class="booking__widget"><iframe title="Kalendarz wolnych terminów" loading="lazy" data-widget></iframe></div>
      <div class="booking__alt">Wolisz telefonicznie? <a class="link-arrow" href="tel:+48665035035" data-place-tel>665 035 035</a></div>
    </div>
  </div>
</div>
<section class="a11y-panel" id="a11y-panel" role="dialog" aria-modal="false" aria-labelledby="a11y-title">
  <h2 id="a11y-title">Dostępność <button type="button" aria-label="Zamknij ustawienia dostępności" data-a11y-close>{icon("close")}</button></h2>
  <p>Dostosuj stronę do swoich potrzeb. Ustawienia zapamiętamy na tym urządzeniu.</p>
  <div class="a11y-size" role="group" aria-label="Wielkość tekstu">
    <button class="a11y-opt" type="button" aria-pressed="true" data-a11y-size="0">A</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y-size="1" style="font-size:17px">A+</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y-size="2" style="font-size:19px">A++</button>
  </div>
  <div class="a11y-grid">
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="contrast">{icon("contrast")}Wysoki kontrast</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="links">{icon("link")}Podkreśl linki</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="spacing">{icon("spacing")}Większe odstępy</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="font">{icon("font")}Czytelna czcionka</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="still">{icon("pause")}Zatrzymaj animacje</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y="cursor">{icon("cursor")}Duży kursor</button>
  </div>
  <button class="btn btn--ghost btn--sm a11y-reset" type="button" data-a11y-reset>Przywróć ustawienia domyślne</button>
</section>
<a class="tel-btn" href="tel:+48665035035" aria-label="Zadzwoń na infolinię 665 035 035">{ikona_telefonu()}</a>
<div class="cookies" id="cookies" role="region" aria-label="Zgoda na pliki cookies" hidden>
  <p>Używamy plików cookies do statystyk odwiedzin i reklam. Wymagane do działania strony zapisujemy zawsze, pozostałe tylko za Twoją zgodą. <a href="polityka-prywatnosci-i-plikow-cookies.html">Polityka prywatności</a></p>
  <div class="cookies__akcje"><button class="btn btn--primary btn--sm" type="button" data-cookies-tak>Akceptuję</button><button class="btn btn--ghost btn--sm" type="button" data-cookies-nie>Tylko niezbędne</button></div>
</div>
<script src="assets/js/main.js?v={WERSJA}" defer></script>
'''


def head(m, url, jsonld):
    """<head> strony: tytuł, opis, adres kanoniczny, Open Graph, dane strukturalne, zgody i pomiar (jak na starej stronie)."""
    kan = SITE + url
    og = m.get("og") or "/assets/img/og-spondylus.jpg"
    og = og if og.startswith("http") else SITE + og
    robots = "noindex, follow" if m.get("noindex") else "index, follow, max-image-preview:large"
    typ = "article" if m.get("typ") == "wpis" else "website"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>\n' for x in jsonld)
    art = (f'<meta property="article:published_time" content="{m["data"]}">\n'
           f'<meta property="article:modified_time" content="{m.get("zmiana", m["data"])}">\n') if m.get("typ") == "wpis" else ""
    return f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(m["title"])}</title>
<meta name="description" content="{esc(m["desc"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{kan}">
<meta property="og:locale" content="pl_PL">
<meta property="og:type" content="{typ}">
<meta property="og:site_name" content="Spondylus">
<meta property="og:title" content="{esc(m.get("og_title") or m["title"])}">
<meta property="og:description" content="{esc(m["desc"])}">
<meta property="og:url" content="{kan}">
<meta property="og:image" content="{og}">
{art}<meta name="twitter:card" content="summary_large_image">
<meta name="google-site-verification" content="{WERYFIKACJA}">
<meta name="theme-color" content="#279D47">
<link rel="icon" href="/assets/img/favicon.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/img/favicon.png">
<link rel="alternate" type="application/rss+xml" title="Spondylus: poradniki" href="{SITE}/feed/">
<link rel="preload" href="/assets/fonts/onest-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/onest-latin-ext.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/style.css?v={WERSJA}">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500}});
try{{if(localStorage.getItem('spondylus-cookies')==='tak')gtag('consent','update',{{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'}});}}catch(e){{}}
gtag('js',new Date());gtag('config','{GA4}');</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
{ld}</head>
<body class="{m.get("body", "")}">
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'''


def przygotuj_zdjecia_objawow():
    """Zdjęcia z assets/src/objawy/ zamienia na WebP 768x512 w assets/img/objawy/."""
    src, dst = ROOT / "assets/src/objawy", ROOT / "assets/img/objawy"
    if not src.exists():
        return
    try:
        from PIL import Image
    except ImportError:
        print("Brak biblioteki Pillow: pip3 install pillow")
        return
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        out = dst / (f.stem.lower() + ".webp")
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            continue
        im = Image.open(f).convert("RGB")
        w, h = im.size
        cel = 3 / 2
        if w / h > cel:
            nw = int(h * cel); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / cel); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im.resize((768, 512), Image.LANCZOS).save(out, quality=80)
        print("zdjęcie:", out.name)


def przygotuj_ilustracje():
    """PNG z przezroczystym tłem z assets/src/ilustracje/ przycina do treści, wyrównuje margines i zapisuje jako WebP 256x256."""
    src, dst = ROOT / "assets/src/ilustracje", ROOT / "assets/img/ilu"
    if not src.exists():
        return
    try:
        from PIL import Image
    except ImportError:
        return
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.suffix.lower() not in (".png", ".webp") or "podglad" in f.stem.lower():
            continue
        out = dst / (f.stem.lower() + ".webp")
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            continue
        im = Image.open(f).convert("RGBA")
        bbox = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        if f.stem.lower().startswith(("scena-", "hist3-")):
            # większe ilustracje sceniczne: zachowują proporcje, dłuższy bok 960 px
            m = int(max(im.size) * 0.06)
            plotno = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
            plotno.paste(im, (m, m), im)
            plotno.thumbnail((960, 960), Image.LANCZOS)
            plotno.save(out, quality=88)
            print("ilustracja:", out.name)
            continue
        bok = int(max(im.size) * 1.12)
        plotno = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
        plotno.paste(im, ((bok - im.width) // 2, (bok - im.height) // 2), im)
        plotno.resize((256, 256), Image.LANCZOS).save(out, quality=88)
        print("ilustracja:", out.name)


def ilu(m):
    """Ilustracja, jeśli plik już jest; w przeciwnym razie ikona zastępcza (albo nic)."""
    nazwa, ikona = m.group(1), m.group(2)
    plik = ROOT / f"assets/img/ilu/{nazwa}.webp"
    if plik.exists() and nazwa.startswith(("scena-", "hist3-")):
        from PIL import Image
        w, h = Image.open(plik).size
        return f'<img class="ilu ilu--scena" src="assets/img/ilu/{nazwa}.webp" alt="" width="{w}" height="{h}" loading="lazy">'
    if plik.exists():
        return f'<img class="ilu" src="assets/img/ilu/{nazwa}.webp" alt="" width="256" height="256" loading="lazy">'
    if ikona.startswith("img:") and (ROOT / ikona[4:]).exists():
        # zastępczo dotychczasowa grafika, dopóki nie ma nowej ilustracji
        from PIL import Image
        w, h = Image.open(ROOT / ikona[4:]).size
        return f'<img class="ilu ilu--stara" src="{ikona[4:]}" alt="" width="{w}" height="{h}" loading="lazy">'
    if ikona.startswith("ilu-") and (ROOT / f"assets/img/ilu/{ikona[4:]}.webp").exists():
        return f'<img class="ilu" src="assets/img/ilu/{ikona[4:]}.webp" alt="" width="256" height="256" loading="lazy">'
    return "{{icon:%s}}" % ikona if ikona else ""


def przygotuj_portrety():
    """Portrety z assets/src/portrety/ zapisuje jako WebP 600x750 (4:5) w assets/img/portrety/."""
    src, dst = ROOT / "assets/src/portrety", ROOT / "assets/img/portrety"
    if not src.exists():
        return
    try:
        from PIL import Image
    except ImportError:
        return
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        out = dst / (f.stem.lower() + ".webp")
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            continue
        im = Image.open(f).convert("RGB")
        w, h = im.size
        cel = 4 / 5
        if w / h > cel:
            nw = int(h * cel); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / cel); im = im.crop((0, 0, w, nh))
        im.resize((600, 750), Image.LANCZOS).save(out, quality=82)
        print("portret:", out.name)


def portret(m):
    """Portret w jednolitym szablonie, jeśli już jest; w przeciwnym razie obecne zdjęcie ze strony."""
    slug = m.group(1)
    nowy = ROOT / f"assets/img/portrety/{slug}.webp"
    src = f"assets/img/portrety/{slug}.webp" if nowy.exists() else f"assets/img/kadra-{slug}.webp"
    klasa = "is-szablon" if nowy.exists() else "is-stare"
    return f'<img class="{klasa}" src="{src}" alt="" loading="lazy" width="600" height="750">'


def ikona_telefonu():
    if (ROOT / "assets/img/ilu/telefon.webp").exists():
        return '<img class="ilu" src="assets/img/ilu/telefon.webp" alt="" width="256" height="256">'
    return icon("phone")


def ikona_dostepnosci():
    if (ROOT / "assets/img/ilu/dostepnosc.webp").exists():
        return '<img class="ilu" src="assets/img/ilu/dostepnosc.webp" alt="" width="256" height="256">'
    return icon("a11y")


def fotka(m):
    """Zdjęcie, jeśli plik już jest w projekcie; w przeciwnym razie ikona zastępcza."""
    sciezka, ikona = m.group(1), m.group(2)
    if os.path.exists(os.path.join(ROOT, sciezka)):
        return f'<span class="objaw__img"><img src="{sciezka}" alt="" loading="lazy" width="768" height="512"></span>'
    return "{{icon:%s}}" % ikona


def etykiety_placowek(html):
    """Linki „Nawiguj” i „Szczegóły placówki” w kartach placówek dostają nazwę placówki (czytniki ekranu, audyt UI)."""
    czesci = re.split(r'(?=<div class="place(?: reveal)?">)', html)
    for i, c in enumerate(czesci[1:], 1):
        n = re.search(r"<h3>(.*?)</h3>", c)
        if not n:
            continue
        nazwa = re.sub(r"<[^>]+>", "", n.group(1))
        c = re.sub(r'(<a class="btn btn--ghost btn--sm" href="https://www\.google\.com/maps/dir/[^"]*" target="_blank" rel="noopener")>',
                   lambda x: x.group(1) + f' aria-label="Nawiguj do placówki {nazwa}">', c, count=1)
        w = re.search(r'<a class="place__wiecej" [^>]*>([^<]+)</a>', c)
        if w and '<a class="place__wiecej" aria-label=' not in c:
            c = c.replace('<a class="place__wiecej" ', f'<a class="place__wiecej" aria-label="{w.group(1).strip()} {nazwa}" ', 1)
        czesci[i] = c
    return "".join(czesci)


def twarde_spacje(html):
    """D3: twarda spacja po jednoliterowych słowach (a, i, o, u, w, z), tylko w tekście między tagami."""
    czesci = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<title>.*?</title>|<[^>]+>)", html, flags=re.S | re.I)
    wzor = re.compile(r"(^|[\s(„])([aiouwzAIOUWZ]) (?=\S)")
    for i in range(0, len(czesci), 2):
        czesci[i] = wzor.sub(lambda m: m.group(1) + m.group(2) + "&nbsp;", czesci[i])
    return "".join(czesci)


STRONA_PLACOWKI = {"szczecin-jp": "/placowka-szczecin-centrum/", "szczecin-ul": "/placowka-szczecin-pogodno/", "koszalin": "/placowka-koszalin/"}


def placowka_ld(k):
    p = PLACOWKI[k]
    adres = {"@type": "PostalAddress", "streetAddress": p["ulica"], "addressLocality": p["miasto"],
             "addressRegion": "zachodniopomorskie", "addressCountry": "PL"}
    if p["kod"]:
        adres["postalCode"] = p["kod"]
    return {"@type": "MedicalClinic", "@id": f"{SITE}/#{k}", "name": p["nazwa"], "alternateName": p["wizytowka"], "address": adres,
            "telephone": "+48665035035", "email": "doktor@spondylus.pl", "url": f"{SITE}{STRONA_PLACOWKI[k]}",
            "parentOrganization": {"@id": f"{SITE}/#organizacja"},
            # współrzędne budynków z OpenStreetMap (Nominatim, 4.11.2026)
            "geo": {"@type": "GeoCoordinates", "latitude": p["geo"][0], "longitude": p["geo"][1]}, "hasMap": p["mapa"],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                           "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                           "opens": p["od"], "closes": p["do"]}]}


ORGANIZACJA = {"@type": "MedicalOrganization", "@id": f"{SITE}/#organizacja", "name": "Spondylus",
               "legalName": "Spondylus Wojciech Wetoszka sp.k.", "url": SITE + "/", "logo": f"{SITE}/assets/img/logo.png",
               "foundingDate": "1989", "telephone": "+48665035035", "email": "doktor@spondylus.pl",
               "sameAs": ["https://www.facebook.com/doktor.spondylus/"],
               "founder": {"@type": "Person", "name": "Ryszard Wetoszka", "honorificPrefix": "dr"},
               "areaServed": [{"@type": "City", "name": "Szczecin"}, {"@type": "City", "name": "Koszalin"}],
               "department": [{"@id": f"{SITE}/#{k}"} for k in ("szczecin-jp", "szczecin-ul", "koszalin")]}


def okruszki_ld(okruszki, url):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or url)} for i, (n, u) in enumerate(okruszki)]}


def faq_ld(body):
    """Pytania i odpowiedzi z <details><summary> na stronie (to samo, co widzi pacjent)."""
    pary = re.findall(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", body, re.S)
    # tylko prawdziwe pytania (np. paragrafy regulaminu w akordeonie to nie FAQ)
    pary = [(q, a) for q, a in pary if re.sub(r"<[^>]+>", "", q).strip().endswith("?")]
    if len(pary) < 2:
        return None
    txt = lambda h: re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": txt(q), "acceptedAnswer": {"@type": "Answer", "text": txt(a)}} for q, a in pary]}


def dane_strukturalne(m, url, body):
    ld = []
    if url in ("/", "/kontakt/", "/o-nas/", "/placowki/"):
        ld.append({"@context": "https://schema.org", "@graph": [ORGANIZACJA] + [placowka_ld(k) for k in PLACOWKI]})
    elif m.get("placowka") in PLACOWKI:
        ld.append({"@context": "https://schema.org", "@graph": [ORGANIZACJA, placowka_ld(m["placowka"])]})
    if m.get("okruszki"):
        ld.append(okruszki_ld(m["okruszki"], url))
    if m.get("osoba"):  # „Imię Nazwisko | rola | klucz placówki”
        imie, rola, pl = [x.strip() for x in m["osoba"].split("|")]
        osoba = {"@context": "https://schema.org", "@type": "Physician" if re.search(r"lekarz|ortoped|neurolog|neurochirurg", rola, re.I) else "Person",
                 "name": imie, "jobTitle": rola, "url": SITE + url, "worksFor": {"@id": f"{SITE}/#organizacja"}}
        if pl in PLACOWKI:
            osoba["workLocation" if osoba["@type"] == "Person" else "location"] = {"@id": f"{SITE}/#{pl}"}
        if m.get("og"):
            osoba["image"] = SITE + m["og"] if m["og"].startswith("/") else m["og"]
        ld.append(osoba)
    if m.get("typ") == "wpis":
        ld.append({"@context": "https://schema.org", "@type": "BlogPosting", "headline": m["h1"], "description": m["desc"],
                   "datePublished": m["data"], "dateModified": m.get("zmiana", m["data"]), "inLanguage": "pl-PL",
                   "image": SITE + m["og"] if m.get("og") else None, "mainEntityOfPage": SITE + url,
                   "author": {"@id": f"{SITE}/#organizacja"}, "publisher": {"@id": f"{SITE}/#organizacja"}})
    f = faq_ld(body)
    if f:
        ld.append(f)
    return ld


def wczytaj(plik):
    raw = plik.read_text(encoding="utf-8")
    m = dict(re.findall(r"<!--\s*(\w+):\s*(.*?)\s*-->", raw[:3000], re.S))
    body = re.sub(r"^(\s*<!--.*?-->\s*)+", "", raw, flags=re.S)
    if "okruszki" in m:  # „Nasza kadra=/kadra/ > Tomasz Gnus”
        kroki = [x.strip() for x in m["okruszki"].split(">")]
        m["okruszki"] = [("Strona główna", "/")] + [tuple(k.split("=")) if "=" in k else (k, None) for k in kroki]
    return m, body


def adres(plik):
    nazwa = plik.stem
    return "/" if nazwa == "index" else f"/{nazwa}/"


def okruszki_html(okruszki, url):
    czesci = []
    for i, (n, u) in enumerate(okruszki):
        if i == len(okruszki) - 1:
            czesci.append(f'<span aria-current="page">{n}</span>')
        else:
            czesci.append(f'<a href="{u}">{n}</a>')
    return ('<nav class="crumbs" aria-label="Okruszki">'
            + '<span class="crumbs__sep" aria-hidden="true">/</span>'.join(czesci) + "</nav>")


def przetworz(body):
    body = re.sub(r"\{\{why:.*?\}\}", "", body, flags=re.S)
    body = body.replace(" data-why", "")
    body = re.sub(r"\{\{portret:([\w-]+)\}\}", portret, body)
    body = re.sub(r"\{\{ilu:([\w-]+)\|([\w:/.-]*)\}\}", ilu, body)
    body = re.sub(r"\{\{fotka:([\w/.-]+)\|([\w-]+)\}\}", fotka, body)
    body = re.sub(r"\{\{icon:([\w-]+)(?::([\w-]+))?\}\}", lambda m: icon(m.group(1), m.group(2) or ""), body)
    # zdjęcie w karcie profilu to główny element ekranu: ładowane od razu, nie leniwie
    body = re.sub(r'(<div class="profile__foto">\s*<img[^>]*?) loading="lazy"', r'\1 fetchpriority="high"', body)
    body = re.sub(r"\{\{tresc:([\w-]+)\}\}", lambda m: (ROOT / "src/tresci" / f"{m.group(1)}.html").read_text(encoding="utf-8"), body)
    return body


ZNANE = set()


def nowa_karta(html):
    """Linki otwierane w nowej karcie mówią o tym czytnikowi ekranu (WCAG 3.2.5, technika G201)."""
    def a(m):
        tag, tresc = m.group(1), m.group(2)
        if "nowej karcie" in tag + tresc:
            return m.group(0)
        if 'aria-label="' in tag:
            return re.sub(r'aria-label="([^"]*)"', r'aria-label="\1 (otwiera się w nowej karcie)"', tag, count=1) + tresc + "</a>"
        return tag + tresc + '<span class="sr-only"> (otwiera się w nowej karcie)</span></a>'
    return re.sub(r'(<a\b[^>]*target="_blank"[^>]*>)(.*?)</a>', a, html, flags=re.S)


def adresy_absolutne(html):
    """Linki prototypu (x.html, assets/...) na adresy produkcyjne (/x/, /assets/...)."""
    def link(m):
        nazwa, kotwica = m.group(1), m.group(2) or ""
        return f'href="/{kotwica}"' if nazwa == "index" else f'href="/{nazwa}/{kotwica}"'
    html = re.sub(r'href="([\w-]+)\.html(#[\w-]+)?"', link, html)
    html = re.sub(r'(src|href|srcset|data-src)="assets/', r'\1="/assets/', html)
    html = re.sub(r"url\((['\"]?)assets/", r"url(\1/assets/", html)
    # każdy kandydat w srcset, nie tylko pierwszy
    html = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)assets/', r'\1/assets/', m.group(1)) + '"', html)
    return html


def sprawdz_linki(wyniki):
    """Każdy link wewnętrzny musi prowadzić do strony z tej budowy albo do pliku w dist (inaczej przerwij)."""
    bledy = []
    for url, html in wyniki.items():
        for h in re.findall(r'href="(/[^"#?]*)', html):
            if h.startswith(("/assets/", "/feed/", "/wp-content/")) or h in ZNANE:
                continue
            if not (DIST / h.lstrip("/")).exists():
                bledy.append(f"{url} -> {h}")
    return sorted(set(bledy))


def na_podglad(html):
    html = re.sub(r'((?:href|src|action|data-src)=")/(?!/)', rf"\1{PODGLAD}/", html)
    html = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)/(?!/)', rf"\1{PODGLAD}/", m.group(1)) + '"', html)
    html = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', html, count=1)
    return html.replace("<body", '<body data-podglad="1"', 1)


def bez_lamania(html):
    """Numer infolinii i numer wewnętrzny nie łamią się między wierszami (tylko tekst w <body>, poza skryptami)."""
    i = html.find("<body")
    if i == -1:
        return html
    glowa, cialo = html[:i], html[i:]
    czesci = re.split(r"(<script\b.*?</script>)", cialo, flags=re.S)
    for k in range(0, len(czesci), 2):
        czesci[k] = re.sub(r">([^<]+)<", lambda m: ">" + re.sub(r"(665) (035) (035)|(wew\.) (\d)", lambda n: "\u00a0".join(g for g in n.groups() if g), m.group(1)) + "<", czesci[k])
    return glowa + "".join(czesci)


def zapisz(url, html):
    html = bez_lamania(html)
    if PODGLAD:
        html = na_podglad(html)
    cel = DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html"
    cel.parent.mkdir(parents=True, exist_ok=True)
    cel.write_text(html, encoding="utf-8")

def _czysty(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t).replace("&nbsp;", " ")).strip()


def alty_seo(html, m):
    """Uzupełnia puste alty zdjęć (SEO, Grafika Google): kafelki z tytułem, karty kadry, zdjęcie profilu.
    Ilustracje (img.ilu) zostają ozdobnikami z pustym altem."""
    # kafelek: <img alt=""> zaraz przed <span><b>Tytuł</b><small>Podpis</small>
    def kafel(x):
        alt = _czysty(x.group(3)) + (", " + _czysty(x.group(4)) if x.group(4) else "")
        return x.group(1) + 'alt="' + esc(alt) + '"' + x.group(2)
    html = re.sub(r'(<img\b(?![^>]*class="ilu)[^>]*?)alt=""([^>]*>\s*(?:</span>\s*)?<span[^>]*>\s*<b>(.*?)</b>(?:\s*<(?:small|span)>(.*?)</(?:small|span)>)?)', kafel, html, flags=re.S)
    # karta osoby na stronie głównej: imię + rola
    def osoba(x):
        a = x.group(0)
        im = re.search(r'class="osoba__imie"[^>]*>(.*?)</b>', a, re.S); rola = re.search(r'class="osoba__rola"[^>]*>(.*?)</span>', a, re.S)
        if not im: return a
        alt = _czysty(im.group(1)) + (", " + _czysty(rola.group(1)) if rola else "") + ", Spondylus"
        return re.sub(r'(<img\b[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc(alt) + '"', a, count=1)
    html = re.sub(r'<a class="osoba"[^>]*>.*?</a>', osoba, html, flags=re.S)
    # mapa dojazdu w linku z aria-label
    html = re.sub(r'(<a class="map[^"]*"[^>]*aria-label="Mapa dojazdu: ([^"]*?)(?:, otwiera Google Maps)?"[^>]*>\s*<img\b[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc("Mapa dojazdu do Spondylus: " + y.group(2)) + '"', html)
    # logo programu obok nazwy programu
    def program(x):
        a = x.group(0); n = re.search(r'class="prog__nazwa"[^>]*>(.*?)</b>', a, re.S)
        return re.sub(r'(<img class="prog__logo"[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc("Logo programu " + _czysty(n.group(1))) + '"', a) if n else a
    html = re.sub(r'<a class="prog__karta"[^>]*>.*?</a>', program, html, flags=re.S)
    # karta osoby: zdjęcie + rola + imię (kadra, placówki)
    def karta(x):
        art = x.group(0)
        imie = re.search(r'class="spec__imie"[^>]*>(.*?)</h3>', art, re.S)
        rola = re.search(r'class="spec__rola"[^>]*>(.*?)</p>', art, re.S)
        if not imie: return art
        alt = _czysty(imie.group(1)) + (", " + _czysty(rola.group(1)).lower() if rola else "") + ", Spondylus"
        return re.sub(r'(<a class="spec__foto"[^>]*>\s*<img\b[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc(alt) + '"', art, count=1)
    html = re.sub(r'<article class="spec\b.*?</article>', karta, html, flags=re.S)
    # karta-link ze zdjęciem i nagłówkiem (blog, osoby na stronie głównej): alt z nagłówka karty
    def link(x):
        a = x.group(0)
        if 'alt=""' not in a: return a
        h = re.search(r'<h[23][^>]*>(.*?)</h[23]>', a, re.S)
        if not h: return a
        return re.sub(r'(<img\b(?![^>]*class="ilu)[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc(_czysty(h.group(1))) + '"', a, count=1)
    html = re.sub(r'<a\b[^>]*>(?:(?!</a>).)*?</a>', link, html, flags=re.S)
    # zdjęcie na profilu specjalisty: alt z H1 strony
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    nazwa = _czysty(h1.group(1)) if h1 else _czysty(m.get("h1", ""))
    if nazwa:
        html = re.sub(r'(<div class="profile__foto">\s*<img\b[^>]*?)alt=""', lambda y: y.group(1) + 'alt="' + esc(nazwa + ", Spondylus") + '"', html)
    return html


def strona(m, url, body):
    jsonld = dane_strukturalne(m, url, body)
    html = head(m, url, jsonld) + header(m.get("nav", "")) + '<main id="tresc">' + body + "</main>" + footer() + "\n</body>\n</html>\n"
    html = twarde_spacje(etykiety_placowek(nowa_karta(alty_seo(html, m))))
    return adresy_absolutne(html)


def szablon_artykulu(m, body):
    """Wpis bloga: okruszki, H1, data, zdjęcie, treść bez zmian (treść = pozycje w Google), zachęta do wizyty."""
    obraz = (f'<img class="post__img" src="{m["og"]}" alt="{esc(m.get("og_alt") or m["h1"])}" width="{m.get("og_w", 1200)}" '
             f'height="{m.get("og_h", 630)}" fetchpriority="high">') if m.get("og") else ""
    return f'''
<section class="page-hero page-hero--wpis">
  <div class="wrap wrap--tekst">
    {okruszki_html(m["okruszki"], None)}
    <h1>{m["h1"]}</h1>
    <p class="post__meta"><time datetime="{m["data"][:10]}">{data_pl(m["data"])}</time> · Spondylus, poradnik</p>
  </div>
</section>
<article class="section wpis">
  <div class="wrap wrap--tekst">
    {obraz}
    <div class="prose">{body}</div>
    <aside class="wpis__cta">
      <b>Potrzebujesz porady specjalisty?</b>
      <p>Zadzwoń na infolinię albo zapisz się online do placówki w Szczecinie lub Koszalinie.</p>
      <div class="cta-band__actions"><button class="btn btn--primary" type="button" data-book>Umów wizytę</button><a class="btn btn--ghost" href="tel:+48665035035">665 035 035</a></div>
    </aside>
  </div>
</article>'''


PRZEKIEROWANIA = [
    # stare podstrony podologii z WordPressa (sitemap 6.12.2026) → strona Podologia
    ("podologia/pielegnacja-i-leczenie/pedicure-medyczny", "/podologia/"),
    ("podologia/pielegnacja-i-leczenie/usuwanie-odciskow", "/podologia/"),
    ("podologia/pielegnacja-i-leczenie", "/podologia/"),
    ("podologia/korekta-wrastajacych-paznokci", "/podologia/"),
    ("podologia/diagnostyka/konsultacja-z-podologiem", "/podologia/"),
    ("podologia/diagnostyka/badania-mykologiczne", "/podologia/"),
    ("podologia/diagnostyka", "/podologia/"),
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
    ("kinezyterapia", "/rehabilitacja-2/"),
    ("fizykoterapia", "/rehabilitacja-2/"),
    ("terapia-manualna", "/rehabilitacja-2/"),
    ("masaze-terapeutyczne", "/rehabilitacja-2/"),
    ("masaz-banka-chinska", "/rehabilitacja-2/"),
    ("drenaz-limfatyczny", "/rehabilitacja-2/"),
    ("drenaz-pneumatyczny", "/rehabilitacja-2/"),
    ("komputerowe-badanie-stop", "/zakres-uslug-diagnostycznych/"),
    ("diagnostyka-komputerowa-stop", "/zakres-uslug-diagnostycznych/"),
    ("analiza-skladu-ciala", "/dietetyka/"),
    ("zabieg-bankietowy-na-twarz", "/medycyna-estetyczna/"),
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


def htaccess():
    linie = ["# Wygenerowane przez build.py. Nie edytować ręcznie.", "Options -Indexes", "DirectoryIndex index.html",
             "ErrorDocument 404 /404.html", "AddDefaultCharset utf-8", "AddType text/markdown;charset=utf-8 .md", "AddType text/plain;charset=utf-8 .txt", "", "RewriteEngine On",
             "# Booksy podologa w Koszalinie (reguła klienta, 302 bez parametrów, bez cache)",
             "RewriteRule ^podolog-koszalin/?$ https://booksy.com/pl-pl/358403_spondylus-podolog_podologia_19501_koszalin [R=302,L,QSD]",
             "<IfModule mod_headers.c>",
             '    Header always set Cache-Control "no-store" "expr=%{REQUEST_URI} =~ m#^/podolog-koszalin/?$#"',
             "</IfModule>", "",
             "# jeden adres: https i bez www",
             "RewriteCond %{HTTPS} off [OR]", "RewriteCond %{HTTP_HOST} ^www\\. [NC]",
             "RewriteRule ^(.*)$ https://spondylus.pl/$1 [R=301,L]",
             "# ukośnik na końcu jak w WordPressie",
             "RewriteCond %{REQUEST_FILENAME} !-f", "RewriteCond %{REQUEST_URI} !(\\.[a-z0-9]+|/)$ [NC]",
             "RewriteRule ^(.*)$ /$1/ [R=301,L]",
             "# kanał RSS bloga", "RewriteRule ^feed/?$ /feed.xml [L,T=application/rss+xml]",
             "# ?p=ID i podobne adresy WordPressa", "RewriteCond %{QUERY_STRING} (^|&)(p|page_id)=\\d+ [NC]",
             "RewriteRule ^$ /? [R=301,L]", "", "# przekierowania 301 ze starych adresów"]
    for stary, nowy in PRZEKIEROWANIA:
        linie.append(f"RewriteRule ^{stary}/?$ {nowy} [R=301,L]")
    linie += ["", "# sklep, członkostwo i panel WordPressa: usunięte na stałe"]
    for u in USUNIETE:
        linie.append(f"RewriteRule ^{u}/?$ - [G,L]")
    linie += ["", "<IfModule mod_deflate.c>",
              "AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml application/xml application/rss+xml text/plain",
              "</IfModule>", "<IfModule mod_expires.c>", "ExpiresActive On", 'ExpiresByType text/html "access plus 0 seconds"',
              'ExpiresByType text/css "access plus 1 year"', 'ExpiresByType application/javascript "access plus 1 year"',
              'ExpiresByType image/webp "access plus 1 year"', 'ExpiresByType image/png "access plus 1 year"',
              'ExpiresByType image/jpeg "access plus 1 year"', 'ExpiresByType font/woff2 "access plus 1 year"', "</IfModule>",
              "<IfModule mod_headers.c>", 'Header always set X-Content-Type-Options "nosniff"',
              'Header always set Referrer-Policy "strict-origin-when-cross-origin"',
              'Header always set X-Frame-Options "SAMEORIGIN"',
              'Header always set Strict-Transport-Security "max-age=31536000"', "</IfModule>", ""]
    return "\n".join(linie)


def sitemap(adresy):
    w = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in sorted(adresy.items()):
        w.append(f"<url><loc>{SITE}{url}</loc><lastmod>{lastmod}</lastmod></url>")
    w.append("</urlset>")
    return "\n".join(w) + "\n"


def rss(wpisy):
    rfc = lambda d: datetime.datetime.fromisoformat(d).strftime("%a, %d %b %Y %H:%M:%S +0100")
    items = "".join(
        f"<item><title>{esc(m['h1'])}</title><link>{SITE}{u}</link><guid>{SITE}{u}</guid>"
        f"<pubDate>{rfc(m['data'])}</pubDate><description>{esc(m['desc'])}</description></item>\n"
        for u, m in wpisy)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Spondylus: poradniki</title>'
            f"<link>{SITE}/blog/</link><description>Poradniki specjalistów Spondylus</description><language>pl</language>\n"
            f"{items}</channel></rss>\n")


class DoMarkdown(HTMLParser):
    """Treść strony (<main>) jako czysty Markdown dla wyszukiwarek: nagłówki, akapity, listy, tabele, pytania."""
    POMIN = {"script", "style", "svg", "button", "form", "img", "picture", "iframe", "select", "input", "textarea", "noscript"}
    BLOK = {"p", "div", "section", "ul", "ol", "table", "details", "address", "header", "article", "aside", "figure", "blockquote", "dl"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stos, self.pomin, self.listy, self.link, self.wiersz = [], [], 0, [], None, None

    def _blok(self):
        if self.out and not self.out[-1].endswith("\n\n"):
            self.out.append("\n\n")

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        kl = a.get("class") or ""
        ukryty = (a.get("aria-hidden") == "true" or re.search(r"\b(sr-only|crumbs|btn|page-hero__cta|obszary__wiecej|faq__kontakt|galeria|cookies|os__ocena-m|proc__nr|nfz2__ikona)\b", kl)
                  or a.get("data-book") is not None)
        if self.pomin or tag in self.POMIN or (ukryty and tag not in ("br",)) or tag == "nav":
            if tag not in ("br", "img", "input"):
                self.pomin += 1
                self.stos.append((tag, True))
            return
        self.stos.append((tag, False))
        if re.fullmatch(r"h[1-6]", tag):
            if self.listy:
                self.listy[-1].append("karta")
            self._blok(); self.out.append("#" * int(tag[1]) + " ")
        elif tag == "summary":
            self._blok(); self.out.append("### ")
        elif tag in ("ul", "ol"):
            self.listy.append([tag, 0]); self._blok()
        elif tag == "li":
            if self.listy:
                self.listy[-1][1] += 1
                znak = f"{self.listy[-1][1]}." if self.listy[-1][0] == "ol" else "-"
                wciecie = sum(1 for l in self.listy[:-1] if "karta" not in l)
                self.out.append("\n" + "  " * wciecie + znak + " ")
        elif tag == "tr":
            self.wiersz = []
        elif tag in ("td", "th"):
            if self.wiersz is not None:
                self.wiersz.append("")
        elif tag == "br":
            self.out.append("\n")
        elif tag in ("strong",):
            self.out.append("**")
        elif tag == "a":
            href = a.get("href") or ""
            if href.startswith("/") and not href.startswith("//"):
                href = SITE + href
            self.link = href if href.startswith(("http", "mailto:")) else None
            if self.link:
                self.out.append("[")
                self.link_od = len(self.out) - 1
        elif tag in self.BLOK:
            self._blok()

    def handle_endtag(self, tag):
        if not self.stos:
            return
        # zamykamy do najbliższego pasującego znacznika (HTML bywa niedomknięty)
        while self.stos:
            t, pomin = self.stos.pop()
            if pomin:
                self.pomin -= 1
            if t == tag:
                break
        if self.pomin:
            return
        if re.fullmatch(r"h[1-6]", tag) or tag == "summary":
            self.out.append("\n\n")
        elif tag in ("ul", "ol"):
            if self.listy:
                self.listy.pop()
            self.out.append("\n\n")
        elif tag == "tr" and self.wiersz is not None:
            k = [re.sub(r"\s+", " ", x).strip() for x in self.wiersz if x.strip()]
            if len(k) >= 2:
                self.out.append(f"\n- **{k[0]}:** " + "; ".join(k[1:]))
            elif k:
                self.out.append("\n- " + k[0])
            self.wiersz = None
        elif tag == "table":
            self.out.append("\n\n")
        elif tag == "strong":
            self.out.append("**")
        elif tag in ("span", "b", "em", "small", "i", "time"):
            self.out.append(" ")
        elif tag == "a" and self.link:
            seg = "".join(self.out[self.link_od + 1:])
            if "\n" in seg:  # karta-link: nagłówek karty staje się linkiem
                seg = re.sub(r"(#{1,6} )([^\n]+)", lambda m: f"{m.group(1)}[{m.group(2).strip()}]({self.link})", seg, count=1)
                if "](" not in seg:
                    seg = seg.rstrip() + f"\n\nStrona: {self.link}"
                self.out[self.link_od:] = [seg]
            elif len(seg.strip()) > 90:
                self.out[self.link_od:] = [seg.strip() + f" (strona: {self.link})"]
            else:
                self.out.append(f"]({self.link})")
            self.link = None
        elif tag in self.BLOK:
            self._blok()

    def handle_data(self, data):
        if self.pomin:
            return
        t = re.sub(r"\s+", " ", data)
        if self.wiersz is not None and self.wiersz:
            self.wiersz[-1] += t
            return
        if t.strip() or (self.out and not self.out[-1].endswith((" ", "\n"))):
            self.out.append(t)

    def wynik(self):
        md = "".join(self.out).replace(" ", " ")
        md = re.sub(r"\*\*\s*\*\*", "", md)
        md = re.sub(r"\n\s*(?:-|\d+\.)\s*\n+(\s*#{1,6} )", r"\n\n\1", md)  # pusty punkt przed kartą
        md = re.sub(r"\[\s*\]\([^)]*\)", "", md)
        md = re.sub(r"(?<=\S) {2,}", " ", md)
        md = re.sub(r"\[ +", "[", md)
        md = re.sub(r" +\]", "]", md)
        md = re.sub(r" +([.,:;!?)])", r"\1", md)
        md = re.sub(r"[ \t]+\n", "\n", md)
        md = re.sub(r"\n(#{1,6}) +", r"\n\1 ", md)
        md = re.sub(r"\n{3,}", "\n\n", md)
        linie = []
        for l in md.split("\n"):
            # kilka kafelków-linków w jednym wierszu: każdy osobno
            if l.startswith("[") and l.count("](") >= 2:
                linie += ["- " + x.strip() for x in re.split(r"(?<=\)) (?=\[)", l)]
                continue
            if l.count("(strona: ") >= 2:
                linie += [x.strip() + "\n" for x in re.split(r"(?<=\)) (?=\S)", l)]
                continue
            linie.append(l)
        md = "\n".join(l.strip() if not l.lstrip().startswith(("-", "1", "2", "3", "4", "5", "6", "7", "8", "9")) else l.rstrip() for l in linie)
        return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


def strona_md(html, url, m):
    """Wersja Markdown jednej strony: adres, opis i treść z <main>."""
    tresc = re.search(r'<main id="tresc">(.*)</main>', html, re.S).group(1)
    tresc = re.sub(r'<section[^>]*class="[^"]*cta-band[^"]*".*?</section>', "", tresc, flags=re.S)
    p = DoMarkdown(); p.feed(tresc)
    md = p.wynik()
    naglowek = f"Adres: {SITE}{url}\nOpis: {htmlmod.unescape(m['desc'])}\n"
    h1 = re.search(r"^# .+$", md, re.M)
    if h1:  # tytuł strony zawsze na górze (w profilach h1 stoi po roli specjalisty)
        md = h1.group(0) + "\n\n" + (md[:h1.start()] + md[h1.end():]).strip() + "\n"
    else:
        md = f"# {htmlmod.unescape(m.get('h1') or m['title'])}\n\n" + md
    pierwsza, _, reszta = md.partition("\n")
    stopka = (f"\n---\nSpondylus, centrum medyczne w Szczecinie i Koszalinie. Infolinia +48 665 035 035 "
              f"(wewnętrzny 1 Szczecin centrum, 2 Szczecin Pogodno, 4 Koszalin). Rejestracja online: {SITE}/rejestracja-online/\n")
    return re.sub(r"\n{3,}", "\n\n", f"{pierwsza}\n\n{naglowek}{reszta}{stopka}")


def adres_md(url):
    return f"{SITE}/index.md" if url == "/" else f"{SITE}{url.rstrip('/')}.md"


def faq_strony_glownej(html):
    pary = re.findall(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", html, re.S)
    txt = lambda h: re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
    return "\n".join(f"- **{txt(q)}** {txt(a)}" for q, a in pary if txt(q).endswith("?"))


def mapa_tresci(strony, wpisy, html_glowna):
    """llms.txt (standard llmstxt.org): mapa treści serwisu dla wyszukiwarek. Tylko fakty ze strony."""
    czysty = lambda t: re.sub(r"\s*\|\s*Spondylus$", "", htmlmod.unescape(t))
    grupy = {"oferta": [], "kadra": [], "inne": [], "opcjonalne": []}
    for url, m in strony:
        if m.get("noindex") or url in ("/", "/404/"):
            continue
        opis = htmlmod.unescape(m["desc"])
        if m.get("osoba"):
            imie, rola, pl = [x.strip() for x in m["osoba"].split("|")]
            gdzie = PLACOWKI[pl]["nazwa"] if pl in PLACOWKI else ""
            opis = f"{rola}, {gdzie}. {opis}" if gdzie else f"{rola}. {opis}"
        linia = f"- [{czysty(m['title'])}]({SITE}{url}): {opis} Tekst: {adres_md(url)}"
        if re.search(r"polityka|regulamin", url):
            grupy["opcjonalne"].append(linia)
        elif m.get("nav") in ("oferta", "nfz") or url in ("/refundacja/", "/pakietysportowe/"):
            grupy["oferta"].append(linia)
        elif m.get("nav") == "kadra":
            grupy["kadra"].append(linia)
        else:
            grupy["inne"].append(linia)
    placowki = "\n".join(f"- {p['nazwa']}: {p['ulica']}, {(p['kod'] + ' ') if p['kod'] else ''}{p['miasto']}. "
                         f"Poniedziałek do piątku {p['od']} do {p['do']}. Infolinia 665 035 035, wewnętrzny {p['wew']}."
                         for p in PLACOWKI.values())
    poradniki = "\n".join(f"- [{htmlmod.unescape(m['h1'])}]({SITE}{u}): {htmlmod.unescape(m['desc'])} Tekst: {adres_md(u)}" for u, m in wpisy)
    return f"""# Spondylus

> Spondylus to centrum medyczne w Szczecinie i Koszalinie, działające od 1989 roku. Rehabilitacja i fizjoterapia,
> diagnostyka wad postawy i komputerowe badanie stóp, medycyna sportowa, konsultacje lekarskie (ortopeda, neurolog,
> neurochirurg), podologia, dietetyka, medycyna estetyczna oraz zaopatrzenie medyczne, także z refundacją NFZ.

Każda strona serwisu ma wersję tekstową w Markdown (adres strony z końcówką .md, np. {SITE}/oferta.md).
Cała treść serwisu w jednym pliku: {SITE}/llms-full.txt

## Najważniejsze informacje

- Firma rodzinna założona w 1989 roku przez dr. Ryszarda Wetoszkę; w 1997 roku dołączył jego syn, Wojciech Wetoszka.
- Trzy placówki: dwie w Szczecinie (centrum i Pogodno) i jedna w Koszalinie, połączone jedną infolinią +48 665 035 035.
- Wizytę prywatną umawia się online w kalendarzu wybranej placówki ({SITE}/rejestracja-online/) albo telefonicznie; skierowanie zwykle nie jest potrzebne.
- Spondylus ma umowę z NFZ na zaopatrzenie w wyroby medyczne: wózki, wkładki, obuwie i sprzęt na zlecenie. Opis krok po kroku: {SITE}/refundacja/
- Program „Zdrowa Nóżka i Kręgosłup”: badania postawy i stóp dzieci w przedszkolach, ponad 25 000 przebadanych dzieci.
- Program „Aktywny Senior”: bezpłatne konsultacje i badania profilaktyczne dla osób po 60. roku życia; zapisy pod numerem 609 442 071.
- Mobilny Podolog: zabiegi podologiczne w domu pacjenta na terenie Szczecina; umawianie pod numerem 609 442 071.
- Kontakt e-mail: doktor@spondylus.pl.

## Placówki

{placowki}

## Usługi i programy

{chr(10).join(grupy["oferta"])}

## Specjaliści

{chr(10).join(grupy["kadra"])}

## Najczęstsze pytania pacjentów

{faq_strony_glownej(html_glowna)}

## Poradniki

{poradniki}

## Informacje

{chr(10).join(grupy["inne"])}

## Optional

{chr(10).join(grupy["opcjonalne"])}
"""


def build():
    przygotuj_zdjecia_objawow()
    przygotuj_ilustracje()
    DIST.mkdir(exist_ok=True)
    for f in DIST.iterdir():  # czyszczenie zawartości, nie folderu: lokalny serwer podglądu działa dalej
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    shutil.copytree(ROOT / "assets", DIST / "assets", ignore=shutil.ignore_patterns("src", ".DS_Store"))
    css = (DIST / "assets/css/style.css").read_text(encoding="utf-8")  # lżejszy CSS: bez komentarzy i zbędnych odstępów
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css).replace(";}", "}")
    (DIST / "assets/css/style.css").write_text(css.strip(), encoding="utf-8")
    for f in (ROOT / "static").glob("*") if (ROOT / "static").exists() else []:
        (shutil.copytree if f.is_dir() else shutil.copy2)(f, DIST / f.name)

    wyniki, mapa, wpisy, opisy = {}, {}, [], []
    for plik in sorted(BLOG.glob("*.html")) if BLOG.exists() else []:
        m, body = wczytaj(plik)
        url = f"/{plik.stem}/"
        m["typ"] = "wpis"
        m.setdefault("okruszki", [("Strona główna", "/"), ("Poradniki", "/blog/"), (m["h1"], None)])
        m["_body"] = body
        wpisy.append((url, m))
    wpisy.sort(key=lambda x: x[1]["data"], reverse=True)
    ZNANE.update(u for u, _ in wpisy)
    stron = sorted(SRC.glob("*.html"))
    ZNANE.update(adres(p) for p in stron)

    for url, m in wpisy:
        body = przetworz(m.pop("_body"))
        if not m.get("gotowe"):  # wpisy z poprawkami klienta (4.12.2026) mają gotowy szablon wpisu w treści (nasze klasy)
            body = szablon_artykulu(m, body)
        wyniki[url] = strona(m, url, body)
        mapa[url] = (m.get("zmiana") or m["data"])[:10]

    for plik in stron:
        m, body = wczytaj(plik)
        url = adres(plik)
        body = przetworz(body)
        if "{{okruszki}}" in body:
            body = body.replace("{{okruszki}}", okruszki_html(m["okruszki"], url))
        if "{{wpisy}}" in body:
            body = body.replace("{{wpisy}}", lista_wpisow(wpisy))
        wyniki[url] = strona(m, url, body)
        opisy.append((url, m))
        if not m.get("noindex"):
            mapa[url] = m.get("zmiana") or datetime.date.fromtimestamp(plik.stat().st_mtime).isoformat()

    meta = dict(opisy)
    meta.update(dict(wpisy))
    pelny = []
    for url, html in list(wyniki.items()):
        m = meta.get(url)
        if m and not m.get("noindex") and url != "/404/":
            md = strona_md(html, url, m)
            plik_md = DIST / ("index.md" if url == "/" else url.strip("/") + ".md")
            plik_md.write_text(md, encoding="utf-8")
            pelny.append(md)
            html = html.replace("</head>", f'<link rel="alternate" type="text/markdown" href="{adres_md(url)}">\n</head>', 1)
            wyniki[url] = html
    for url, html in wyniki.items():
        zapisz(url, html)
    # 404: osobny plik w katalogu głównym (ErrorDocument)
    if (DIST / "404" / "index.html").exists():
        (DIST / "404" / "index.html").rename(DIST / "404.html")
        (DIST / "404").rmdir()
        mapa.pop("/404/", None)

    ht = htaccess()
    # reguła klienta: ten blok musi zostać w .htaccess dosłownie
    for wymagane in ("RewriteEngine On",
                     "RewriteRule ^podolog-koszalin/?$ https://booksy.com/pl-pl/358403_spondylus-podolog_podologia_19501_koszalin [R=302,L,QSD]",
                     '<IfModule mod_headers.c>\n    Header always set Cache-Control "no-store" "expr=%{REQUEST_URI} =~ m#^/podolog-koszalin/?$#"\n</IfModule>'):
        if wymagane not in ht:
            sys.exit("BŁĄD: w .htaccess brakuje wymaganej reguły klienta (Booksy podolog-koszalin)")
    (DIST / ".htaccess").write_text(ht, encoding="utf-8")
    (DIST / "sitemap.xml").write_text(sitemap(mapa), encoding="utf-8")
    boty = ["Bingbot", "Googlebot"]
    (DIST / "robots.txt").write_text(
        "User-agent: *\nDisallow: /api/\n\n"
        + "".join(f"User-agent: {b}\nAllow: /\nDisallow: /api/\n\n" for b in boty)
        + f"# Mapa treści: {SITE}/llms.txt (pełna treść: {SITE}/llms-full.txt)\n"
        + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    if PODGLAD:  # podgląd: nic do indeksowania, bez .htaccess i PHP (GitHub Pages ich nie obsługuje)
        (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "feed.xml").write_text(rss(wpisy), encoding="utf-8")
    (DIST / "llms.txt").write_text(mapa_tresci(sorted(opisy), wpisy, wyniki.get("/", "")), encoding="utf-8")
    (DIST / "llms-full.txt").write_text(
        f"# Spondylus: pełna treść serwisu {SITE}\n\nWszystkie strony i poradniki w Markdown, w kolejności mapy treści ({SITE}/llms.txt).\n\n"
        + "\n\n".join(pelny), encoding="utf-8")

    bledy = sprawdz_linki(wyniki)
    print(f"zbudowano {len(wyniki)} stron ({len(wpisy)} wpisów), mapa strony: {len(mapa)} adresów")
    if bledy:
        print("UWAGA, linki do nieistniejących stron:")
        print("\n".join("  " + b for b in bledy))


MIESIACE = "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()


def data_pl(iso):
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d.day} {MIESIACE[d.month - 1]} {d.year}"


def lista_wpisow(wpisy):
    karty = []
    for url, m in wpisy:
        img = (f'<span class="post__img"><img src="{m["og"]}" alt="{esc(m.get("og_alt") or m["h1"])}" width="{m.get("og_w", 1200)}" height="{m.get("og_h", 630)}" loading="lazy"></span>'
               if m.get("og") else "")
        karty.append(f'<a class="post" href="{url}">{img}<span class="post__meta">{data_pl(m["data"])}</span><h2>{m["h1"]}</h2><p>{m["desc"]}</p></a>')
    return '<div class="posts">' + "".join(karty) + "</div>"


if __name__ == "__main__":
    build()
