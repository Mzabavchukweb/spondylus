"""Szablony wspólne: <head>, nagłówek, stopka z oknami, wpis bloga, lista wpisów."""
import functools
import hashlib
import json

from .ikony import icon
from .konfiguracja import (EMAIL, GA4, KALENDARZE_OSOB, MENU_LINKI, MENU_OFERTA, MENU_PACJENT, MENU_WYROBY, OG_DOMYSLNY, PLACOWKI,
                           POMIAR_SKUTECZNOSCI, PROASSIST_FIRMA, PROGRAMY, ROOT, SITE, SRC, STOPKA_OFERTA, TELEFON, TELEFON_LINK, USTAWIENIA, WERSJA,
                           WERYFIKACJA, ZGODA_DNI, ZGODA_WERSJA)
from .obrazy import IKONA_DOSTEPNOSCI, IKONA_TELEFONU
from .seo import dane_strukturalne
from .tekst import data_pl, esc
from .tresc import nowa_karta, odciski_zasobow, twarde_spacje, wczytaj


def header(url):
    """Pasek górny, nagłówek z menu (dwa rzędy na komputerze) i szuflada menu na telefonie; url = adres bieżącej strony.

    „Oferta medyczna” i „Wyroby medyczne” są wyróżnione (jasnozielone tło, piktogram) i rozwijają listę kategorii.
    Przyciski rozwijania są linkami do stron zbiorczych, więc bez JS menu nadal prowadzi do oferty.
    Panele mają dwa wyglądy (main.js, parametr ?menu=): domyślnie kafle z piktogramami i zdjęciami, „lista” w jednej kolumnie z ikonami.
    """
    def cur(href):
        return ' aria-current="page"' if url == href else ""

    def obraz(sciezka):
        if not sciezka:
            return ""
        plik = f"{sciezka}-240" if sciezka.startswith("produkty/") else sciezka
        return f'<img src="/assets/img/{plik}.webp" alt="" width="240" height="240" loading="lazy">'

    def pozycje(lista, klasa, z_opisem=True):
        return "".join(
            f'<a class="{klasa}" href="{h}"{cur(h)}><span class="{klasa}-obraz" aria-hidden="true">{obraz(o) or icon(i)}</span>'
            f'<span class="{klasa}-ikona" aria-hidden="true">{icon(i)}</span>'
            f'<span class="{klasa}-tekst"><b>{t}</b>{f"<span>{d}</span>" if z_opisem else ""}</span></a>'
            for h, i, t, d, o in lista)

    def piktogram(nazwa, px, klasa=""):
        """Ikona menu jako obraz (assets/img/ikony/menu-*.webp z narzedzia/grafiki.py), ozdobnik bez opisu."""
        atr_klasy = f' class="{klasa}"' if klasa else ""
        plik = f"/assets/img/ikony/menu-{nazwa}"
        return (f'<img{atr_klasy} src="{plik}-44.webp" srcset="{plik}-44.webp 44w, {plik}-66.webp 66w" '
                f'sizes="{px}px" alt="" width="{px}" height="{px}">')

    def rozwijane(href, id_, tresc, klasa=""):
        atr_klasy = f' class="{klasa}"' if klasa else ""
        return (f'<a{atr_klasy} href="{href}" aria-expanded="false" aria-controls="{id_}" '
                f'data-mega="{id_}">{tresc} {icon("chev")}</a>')

    def panel(id_, lista, aside):
        return (f'<div class="mega" id="{id_}"><div class="mega__wnetrze"><div class="mega__siatka">'
                f'{pozycje(lista, "mega__poz")}</div>{aside}</div></div>')

    aside_oferta = f'''<div class="mega__aside">
        <b>Nie wiesz, do kogo się zapisać?</b>
        <p>Rejestracja dobierze specjalistę i najbliższy termin.</p>
        <a class="btn btn--primary btn--sm" href="{TELEFON_LINK}">{icon("phone")}{TELEFON}</a>
      </div>'''
    pacjent = "".join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in MENU_PACJENT)
    *linki, opinie = MENU_LINKI
    drugi_rzad = "".join(
        f'<a class="nav__refundacja" href="{h}"{cur(h)}>{piktogram("refundacja", 18)}{t}</a>' if h == "/refundacja/" else f'<a href="{h}"{cur(h)}>{t}</a>'
        for h, t in linki)
    szuflada = "".join(f'<a class="d-link" href="{h}"{cur(h)}>{t} {icon("chev-right")}</a>' for h, t in linki)
    return f'''
<a class="sr-only" href="#tresc">Przejdź do treści</a>
<div class="topbar">
  <div class="wrap">
    <div class="topbar__places">
      {"".join(f'<a href="{p["strona"]}">{icon("pin")}{p["krotko"]}</a>' for p in PLACOWKI.values())}
    </div>
    <div class="topbar__right">
      <div>Jedna infolinia dla wszystkich placówek: <a href="{TELEFON_LINK}">{TELEFON}</a></div>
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
  <div class="wrap header__rzad">
    <a class="header__logo" href="/" aria-label="Spondylus, strona główna"><img src="/assets/img/logo.webp" alt="Spondylus" width="312" height="97"></a>
    <nav class="nav nav--glowne" aria-label="Menu główne">
      <div class="nav__grupa">
        {rozwijane("/oferta/", "menu-oferta", piktogram("oferta", 20, "nav__piktogram") + "Oferta medyczna", "nav__wyroznione")}
        {panel("menu-oferta", MENU_OFERTA, aside_oferta)}
      </div>
      <div class="nav__grupa">
        {rozwijane("/zaopatrzenie-medyczne/", "menu-wyroby", piktogram("wyroby", 20, "nav__piktogram") + "Wyroby medyczne", "nav__wyroznione")}
        {panel("menu-wyroby", MENU_WYROBY, "")}
      </div>
    </nav>
    <div class="header__actions">
      <a class="header__phone" href="{TELEFON_LINK}"><small>Infolinia</small>{TELEFON}</a>
      <button class="btn btn--primary" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      <button class="a11y-hdr" type="button" aria-label="Ustawienia dostępności" aria-expanded="false" aria-controls="a11y-panel" data-a11y-open>{IKONA_DOSTEPNOSCI}</button>
      <button class="burger" type="button" aria-label="Otwórz menu" data-drawer-open>{icon("menu")}</button>
    </div>
  </div>
  <div class="header__drugi">
    <nav class="wrap nav nav--drugie" aria-label="Menu dodatkowe">
      {drugi_rzad}
      <div class="nav__grupa nav__grupa--mala">
        {rozwijane("/pierwsza-wizyta/", "menu-pacjent", "Dla pacjenta")}
        <div class="mega mega--mala" id="menu-pacjent"><div class="mega__lista">{pacjent}</div></div>
      </div>
      <a href="{opinie[0]}">{opinie[1]}</a>
    </nav>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer__bg" data-drawer-close></div>
  <div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Menu">
    <div class="drawer__top"><a class="drawer__logo" href="/"><img src="/assets/img/logo.webp" alt="Spondylus, strona główna" width="312" height="97"></a><button class="burger burger--zamknij" type="button" aria-label="Zamknij menu" data-drawer-close>{icon("close")}</button></div>
    <div class="drawer__tresc">
      <details class="drawer__grupa" open><summary>{piktogram("oferta", 22, "drawer__piktogram")}Oferta medyczna {icon("chev")}</summary><div class="drawer__pozycje">{pozycje(MENU_OFERTA, "drawer__poz", z_opisem=False)}</div></details>
      <details class="drawer__grupa"><summary>{piktogram("wyroby", 22, "drawer__piktogram")}Wyroby medyczne {icon("chev")}</summary><div class="drawer__pozycje">{pozycje(MENU_WYROBY, "drawer__poz", z_opisem=False)}</div></details>
      <nav class="drawer__nav" aria-label="Menu na telefonie">
        {szuflada}
        <details class="drawer__pacjent"><summary class="d-link">Dla pacjenta {icon("chev")}</summary><div>{pacjent}</div></details>
        <a class="d-link" href="{opinie[0]}">{opinie[1]} {icon("chev-right")}</a>
        <a class="d-link" href="https://spondylus-sklep.pl/" target="_blank" rel="noopener">Sklep internetowy<span class="sr-only"> (otwiera się w nowej karcie)</span> {icon("chev-right")}</a>
      </nav>
      <p class="drawer__info">{godziny_infolinii()}</p>
    </div>
    <div class="drawer__akcje">
      <button class="btn btn--primary" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      <a class="btn btn--ghost" href="{TELEFON_LINK}">{icon("phone")}{TELEFON}</a>
    </div>
  </div>
</div>
'''


def footer():
    """Stopka, okno rejestracji online, panel dostępności, baner cookies, dane placówek dla main.js i skrypt."""
    nazwy_oferty = {h: t for h, i, t, d, o in MENU_OFERTA}
    return f'''
<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__marka">
        <span class="footer__logo"><img src="/assets/img/logo.webp" alt="Spondylus" width="312" height="97" loading="lazy" decoding="async"></span>
        <p>Centrum medyczne w Szczecinie i Koszalinie. Rehabilitacja, diagnostyka i zaopatrzenie medyczne od 1989 roku.</p>
        <div class="footer__kontakt">
          <span class="footer__etykieta">Infolinia dla wszystkich placówek</span>
          <a class="footer__phone" href="{TELEFON_LINK}">{TELEFON}</a>
          <a class="footer__mail" href="mailto:{EMAIL}">{EMAIL}</a>
        </div>
        <button class="btn btn--primary btn--sm" type="button" data-book>{icon("calendar")}Umów wizytę</button>
      </div>
      <div class="footer__kol">
        <details class="f-sekcja" open><summary><h2 class="f-title">Oferta</h2>{icon("chev")}</summary>
        <ul>{"".join(f'<li><a href="{h}">{nazwy_oferty[h]}</a></li>' for h in STOPKA_OFERTA)}<li><a href="/zaopatrzenie-medyczne/">Zaopatrzenie medyczne</a></li></ul></details>
        <details class="f-sekcja" open><summary><h2 class="f-title">Programy</h2>{icon("chev")}</summary>
        <ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in PROGRAMY)}</ul></details>
      </div>
      <div class="footer__kol">
        <details class="f-sekcja" open><summary><h2 class="f-title">Dla pacjenta</h2>{icon("chev")}</summary>
        <ul>
          <li><a href="/pierwsza-wizyta/">Pierwsza wizyta</a></li>
          <li><a href="/kadra/">Nasza kadra</a></li>
          <li><a href="/cennik/">Cennik</a></li>
          <li><a href="/dobierz-sprzet/">Dobierz sprzęt</a></li>
          <li><a href="/refundacja/">Refundacja NFZ</a></li>
          <li><a href="/#opinie">Opinie pacjentów</a></li>
          <li><a href="/o-nas/">O nas</a></li>
          <li><a href="/blog/">Poradniki</a></li>
          <li><a href="https://spondylus-sklep.pl/" target="_blank" rel="noopener">Sklep internetowy<span class="sr-only"> (otwiera się w nowej karcie)</span></a></li>
          <li><a href="/rejestracja-online/">Rejestracja online</a></li>
        </ul></details>
      </div>
      <div>
        <h2 class="f-title">Placówki</h2>
        <ul class="footer__placowki">
          {"".join(placowka_w_stopce(p) for p in PLACOWKI.values())}
        </ul>
        <a class="f-wszystkie" href="/placowki/">Godziny i dojazd do placówek</a>
      </div>
    </div>
    <div class="footer__nfz"><img src="/assets/img/nfz.webp" alt="Narodowy Fundusz Zdrowia" width="142" height="57" loading="lazy" decoding="async"><span>Mamy umowę z NFZ na zaopatrzenie w wyroby medyczne: wózki, wkładki, obuwie i sprzęt na zlecenie.</span></div>
    <div class="footer__bottom">
      <span class="footer__prawa"><span>© 2026 Spondylus Wojciech Wetoszka sp.k., <span class="nowrap">NIP 852-182-32-11</span></span><span>Projekt i wykonanie: <a href="https://codingmaks.com">codingmaks.com</a></span></span>
      <span class="footer__linki"><a href="/polityka-prywatnosci-i-plikow-cookies/">Polityka prywatności i cookies</a><a href="/regulamin-kart-podarunkowych/">Regulamin kart podarunkowych</a><a href="/regulamin-sportowych-pakietow-medycznych/">Regulamin pakietów sportowych</a><button class="footer__cookies" type="button" data-cookies-open>Ustawienia cookies</button><a class="footer__fb" href="https://www.facebook.com/doktor.spondylus/" target="_blank" rel="noopener" aria-label="Spondylus na Facebooku">{icon("fb")}</a></span>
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
      <p class="booking__lead">Wybierz placówkę. Pokażemy kalendarz wolnych terminów tej placówki.</p>
      <div class="options">
        {"".join(f'<button class="option" type="button" data-place="{k}">{icon("pin")}<span class="option__txt"><b>{p["krotko"]}</b><span>Usługi i specjaliści</span></span>{icon("chev-right", "chev")}</button>' for k, p in PLACOWKI.items())}
      </div>
    </div>
    <div data-step="2" hidden>
      <button class="booking__back" type="button" data-back="1">{icon("arrow-left")}Zmień placówkę</button>
      <p class="booking__pytanie" data-rodzaj-tytul>Czego szukasz?</p>
      <div class="options">
        <button class="option" type="button" data-rodzaj="uslugi" data-place="koszalin-uslugi">{icon("sparkle")}<span class="option__txt"><b>Usługa</b><span>Wybierz usługę, np. fizjoterapię, badanie lub zabieg, i wolny termin</span></span>{icon("chev-right", "chev")}</button>
        <button class="option" type="button" data-rodzaj="spec" data-place="koszalin-spec">{icon("stethoscope")}<span class="option__txt"><b>Specjalista</b><span>Wybierz konkretną osobę: fizjoterapeutę lub lekarza</span></span>{icon("chev-right", "chev")}</button>
      </div>
    </div>
    <div data-step="3" hidden>
      <button class="booking__back" type="button" data-back="2" data-back-rodzaj>{icon("arrow-left")}Zmień: usługa czy specjalista</button>
      <p class="booking__miejsce" data-place-name></p>
      <div class="booking__widget"><iframe title="Kalendarz wolnych terminów" loading="lazy" data-widget></iframe></div>
      <div class="booking__alt">Wolisz telefonicznie? <a class="link-arrow" href="{TELEFON_LINK}" data-place-tel>{TELEFON}</a></div>
    </div>
  </div>
</div>
<section class="a11y-panel" id="a11y-panel" role="dialog" aria-modal="false" aria-labelledby="a11y-title">
  <div class="a11y-panel__gora"><h2 id="a11y-title">Dostępność</h2><button type="button" aria-label="Zamknij ustawienia dostępności" data-a11y-close>{icon("close")}</button></div>
  <p>Dostosuj stronę do swoich potrzeb. Ustawienia zapamiętamy na tym urządzeniu.</p>
  <div class="a11y-size" role="group" aria-label="Wielkość tekstu">
    <button class="a11y-opt" type="button" aria-pressed="true" data-a11y-size="0">A</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y-size="1">A+</button>
    <button class="a11y-opt" type="button" aria-pressed="false" data-a11y-size="2">A++</button>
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
<a class="tel-btn" href="{TELEFON_LINK}" aria-label="Zadzwoń na infolinię {TELEFON}">{IKONA_TELEFONU}</a>
<div class="cookies" id="cookies" role="region" aria-label="Zgoda na pliki cookies" hidden>
  <p>Za Twoją zgodą używamy Google Analytics do statystyk odwiedzin i łączymy wyświetlenia jednej wizyty w naszym pomiarze, bez reklam. Bez zgody liczymy tylko anonimowo, bez cookies, które części strony są oglądane i klikane. Niezbędne ustawienia zapisujemy zawsze. Wybór obowiązuje {ZGODA_DNI} dni, zmienisz go w stopce: „Ustawienia cookies”. <a href="/polityka-prywatnosci-i-plikow-cookies/#privacy-cookies">Polityka prywatności</a></p>
  <p class="cookies__stan" data-cookies-stan hidden></p>
  <div class="cookies__akcje"><button class="btn btn--primary btn--sm" type="button" data-cookies-tak>Akceptuję statystyki</button><button class="btn btn--ghost btn--sm" type="button" data-cookies-nie>Tylko niezbędne</button></div>
</div>
<script type="application/json" id="dane-placowek">{dane_dla_js()}</script>
{dane_pomiaru()}
<script src="/assets/js/main.js?v={WERSJA}" defer></script>
{skrypt_pomiaru_skutecznosci()}
'''


def head(m, url, jsonld):
    """<head> strony: tytuł, opis, adres kanoniczny, Open Graph, dane strukturalne, zgody i pomiar (jak na starej stronie)."""
    kan = SITE + url
    og = m.get("og") or OG_DOMYSLNY
    if not og.startswith("http") and not (ROOT / og.lstrip("/")).exists():
        raise FileNotFoundError(f"{url}: brak obrazu og {og}")
    og = og if og.startswith("http") else SITE + og
    indeksowanie = "noindex, follow" if m.get("noindex") else "index, follow, max-image-preview:large"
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
<meta name="robots" content="{indeksowanie}">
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
{ld}</head>
<body>'''


def okruszki_html(okruszki, url):
    """Okruszki nad nagłówkiem strony (ostatnia pozycja to bieżąca strona)."""
    czesci = []
    for i, (n, u) in enumerate(okruszki):
        if i == len(okruszki) - 1:
            czesci.append(f'<span aria-current="page">{n}</span>')
        else:
            czesci.append(f'<a href="{u}">{n}</a>')
    return ('<nav class="crumbs" aria-label="Okruszki">'
            + '<span class="crumbs__sep" aria-hidden="true">/</span>'.join(czesci) + "</nav>")


def strona(m, url, body):
    """Pełny dokument HTML strony z treścią body i końcowym przetwarzaniem (nowe karty, typografia, adresy, wersje zasobów)."""
    jsonld = dane_strukturalne(m, url, body)
    html = head(m, url, jsonld) + header(url) + '<main id="tresc">' + body + "</main>" + footer() + "\n</body>\n</html>\n"
    html = twarde_spacje(nowa_karta(html))
    return odciski_zasobow(html)


def szablon_artykulu(m, body):
    """Wpis bloga: okruszki, H1, data, zdjęcie, treść bez zmian (treść = pozycje w Google), zachęta do wizyty."""
    zdjecie = (f'<img class="post__img" src="{m["og"]}" alt="{esc(m.get("og_alt") or m["h1"])}" width="{m.get("og_w", 1200)}" '
             f'height="{m.get("og_h", 630)}" fetchpriority="high">') if m.get("og") else ""
    return f'''
<section class="page-hero page-hero--wpis">
  <div class="wrap wrap--tekst">
    {okruszki_html(m["okruszki"], None)}
    <h1>{esc(m["h1"])}</h1>
    <p class="post__meta"><time datetime="{m["data"][:10]}">{data_pl(m["data"])}</time> · Spondylus, poradnik</p>
  </div>
</section>
<article class="section wpis">
  <div class="wrap wrap--tekst">
    {zdjecie}
    <div class="prose">{body}</div>
    <aside class="wpis__cta">
      <b>{esc(m.get("cta_tytul", "Potrzebujesz porady specjalisty?"))}</b>
      <p>{esc(m.get("cta_tekst", "Zadzwoń na infolinię albo zapisz się online do placówki w Szczecinie lub Koszalinie."))}</p>
      <div class="cta-band__actions"><button class="btn btn--primary" type="button" data-book>Umów wizytę</button><a class="btn btn--ghost" href="{TELEFON_LINK}">{TELEFON}</a></div>
    </aside>
  </div>
</article>'''


def lista_wpisow(wpisy):
    """Karty wpisów na /blog/: zdjęcie, data, tytuł i zajawka (zajawka zamiast opisu meta, który bywa pod wyszukiwarkę)."""
    karty = []
    for url, m in wpisy:
        img = (f'<span class="post__img"><img src="{m["og"]}" alt="{esc(m.get("og_alt") or m["h1"])}" width="{m.get("og_w", 1200)}" height="{m.get("og_h", 630)}" loading="lazy"></span>'
               if m.get("og") else "")
        karty.append(f'<a class="post" href="{url}">{img}<span class="post__meta">{data_pl(m["data"])}</span><h2>{esc(m["h1"])}</h2><p>{esc(m.get("zajawka") or m["desc"])}</p></a>')
    return '<div class="posts">' + "".join(karty) + "</div>"


def godzina(hhmm):
    """„09:00” → „9:00”."""
    return hhmm.lstrip("0")


def placowka_w_stopce(p):
    """Pozycja placówki w stopce: nazwa, stan „otwarte”, adres, godziny, numer wewnętrzny, dojazd."""
    od, do = godzina(p["od"]), godzina(p["do"])
    return (f'<li><b><a href="{p["strona"]}">{p["etykieta"]}</a></b>'
            f'<span class="otwarte" data-dni="1-5" data-od="{od.split(":")[0]}" data-do="{do.split(":")[0]}" hidden></span>'
            f'<span>{p["ulica"]}</span><span class="f-godz">pon. do pt. {od} do {do}, wew. {p["wew"]}</span>'
            f'<a class="f-dojazd" href="{esc(p["mapa"])}" target="_blank" rel="noopener">Dojazd</a></li>')


@functools.cache
def osoby():
    """Specjaliści z kalendarzem ProAssist: imię i placówka z metadanych profilu („osoba: Imię | rola | placówka”).
    Pomija wpisy bez profilu albo z nieznaną placówką; zgłasza je kontrola sprawdz_rezerwacje przy budowaniu."""
    wynik = {}
    for adres_profilu, kalendarz in KALENDARZE_OSOB.items():
        plik = SRC / f"{adres_profilu}.html"
        if not plik.exists():
            continue
        czesci = [x.strip() for x in wczytaj(plik)[0].get("osoba", "").split("|")]
        if len(czesci) == 3 and czesci[2] in PLACOWKI:
            wynik[adres_profilu] = {"nazwa": czesci[0], "placowka": czesci[2], "kalendarz": kalendarz}
    return wynik


def dane_dla_js():
    """Placówki i specjaliści dla okna rejestracji w main.js (nazwa, numer wewnętrzny, kalendarz ProAssist)."""
    dane = {"firma": PROASSIST_FIRMA,
            "placowki": {k: {"nazwa": p["krotko"], "wew": f'wew. {p["wew"]}', "v": p["proassist"]} for k, p in PLACOWKI.items()},
            "osoby": osoby()}
    return json.dumps(dane, ensure_ascii=False, separators=(",", ":"))


def skrypt_pomiaru_skutecznosci():
    """Anonimowy pomiar treści (bez cookies); łączenie wyświetleń jednej wizyty dopiero po zgodzie na statystyki (main.js).
    W podglądzie bez skryptu: GitHub Pages nie ma odbioru PHP."""
    if USTAWIENIA.podglad or not USTAWIENIA.pomiar_skutecznosci:
        return ""
    wersja = hashlib.md5((POMIAR_SKUTECZNOSCI / "skutecznosc.min.js").read_bytes()).hexdigest()[:8]
    return (f'<script src="/assets/js/skutecznosc.js?v={wersja}" data-adres="/api/skutecznosc.php" '
            'data-zgoda="funkcja:spondylusZgodaStatystyki" data-zgoda-zdarzenie="spondylus:zgoda" defer></script>')


def dane_pomiaru():
    """Parametry zgody i identyfikator GA4 dla main.js; w podglądzie (--podglad, np. /new) bez GA4: bez pomiaru produkcyjnego."""
    dane = {"wersja": ZGODA_WERSJA, "dni": ZGODA_DNI} | ({} if USTAWIENIA.podglad else {"ga4": GA4})
    return f'<script type="application/json" id="pomiar">{json.dumps(dane, separators=(",", ":"))}</script>'


def godziny_infolinii():
    """Zdanie o godzinach infolinii w szufladzie menu, z danych placówek (placówki o tych samych godzinach razem)."""
    grupy = {}
    for p in PLACOWKI.values():
        grupy.setdefault((godzina(p["od"]), godzina(p["do"])), []).append(p["etykieta"].replace("Szczecin, Pogodno", "Pogodno"))
    czesci = [f"{' i '.join(nazwy)} {od} do {do}" for (od, do), nazwy in grupy.items()]
    return "Infolinia dla wszystkich placówek, od poniedziałku do piątku: " + ", ".join(czesci) + "."
