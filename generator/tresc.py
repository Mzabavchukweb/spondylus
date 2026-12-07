"""Wczytywanie stron źródłowych i przetwarzanie HTML: znaczniki, typografia, dostępność, adresy."""
import datetime
import functools
import hashlib
import html as htmlmod
import re

from .ikony import icon
from .konfiguracja import MIESIACE, ROOT, USTAWIENIA
from .obrazy import fotka, ilu, obraz, portret


def esc(t):
    """Tekst bezpieczny w HTML i atrybutach (encje źródła nie są podwajane)."""
    return htmlmod.escape(htmlmod.unescape(t or ""), quote=True)


def etykiety_placowek(html):
    """Linki „Nawiguj” i „Szczegóły placówki” w kartach placówek dostają nazwę placówki (czytniki ekranu, audyt UI)."""
    czesci = re.split(r'(?=<div class="place">)', html)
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


def wczytaj(plik):
    """Strona źródłowa: metadane z komentarzy <!-- klucz: wartość --> na początku pliku i treść."""
    raw = plik.read_text(encoding="utf-8")
    m = dict(re.findall(r"<!--\s*(\w+):\s*(.*?)\s*-->", raw[:3000], re.S))
    body = re.sub(r"^(\s*<!--.*?-->\s*)+", "", raw, flags=re.S)
    if "okruszki" in m:  # „Nasza kadra=/kadra/ > Tomasz Gnus”
        kroki = [x.strip() for x in m["okruszki"].split(">")]
        m["okruszki"] = [("Strona główna", "/")] + [tuple(k.split("=")) if "=" in k else (k, None) for k in kroki]
    return m, body


def adres(plik):
    """Adres strony z nazwy pliku: kadra.html → /kadra/, podologia__diagnostyka.html → /podologia/diagnostyka/."""
    nazwa = plik.stem.replace("__", "/")  # podologia__diagnostyka.html → /podologia/diagnostyka/
    return "/" if nazwa == "index" else f"/{nazwa}/"


def przetworz(body):
    """Rozwija znaczniki treści ({{portret}}, {{ilu}}, {{obraz}}, {{fotka}}, {{icon}})."""
    body = re.sub(r"\{\{portret:([\w-]+)\}\}", portret, body)
    body = re.sub(r"\{\{ilu:([\w-]+)\}\}", ilu, body)
    body = re.sub(r"\{\{obraz:([\w/.-]+)\}\}", obraz, body)
    body = re.sub(r"\{\{fotka:([\w/.-]+)\|([\w-]+)\}\}", fotka, body)
    body = re.sub(r"\{\{icon:([\w-]+)(?::([\w-]+))?\}\}", lambda m: icon(m.group(1), m.group(2) or ""), body)
    # zdjęcie w karcie profilu to główny element ekranu: ładowane od razu, nie leniwie
    body = re.sub(r'(<div class="profile__foto">\s*<img[^>]*?) loading="lazy"', r'\1 fetchpriority="high"', body)
    return body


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
        return f'href="/{kotwica}"' if nazwa == "index" else f'href="/{nazwa.replace("__", "/")}/{kotwica}"'
    html = re.sub(r'href="([\w-]+)\.html(#[\w-]+)?"', link, html)
    html = re.sub(r'(src|href|srcset|data-src)="assets/', r'\1="/assets/', html)
    html = re.sub(r"url\((['\"]?)assets/", r"url(\1/assets/", html)
    # każdy kandydat w srcset, nie tylko pierwszy
    html = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)assets/', r'\1/assets/', m.group(1)) + '"', html)
    return html


def na_podglad(html):
    """Wersja do podglądu na GitHub Pages: adresy z prefiksem, noindex, znacznik dla formularza."""
    html = re.sub(r'((?:href|src|action|data-src)=")/(?!/)', rf"\1{USTAWIENIA.podglad}/", html)
    html = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)/(?!/)', rf"\1{USTAWIENIA.podglad}/", m.group(1)) + '"', html)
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


def data_pl(iso):
    """Data ISO po polsku: 2026-12-07 → 7 grudnia 2026."""
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d.day} {MIESIACE[d.month - 1]} {d.year}"


@functools.cache
def odcisk(sciezka):
    """Krótki skrót treści pliku z assets/ (do ?v=): po podmianie zdjęcia zmienia się adres, więc długi cache nie szkodzi."""
    plik = ROOT / sciezka.lstrip("/")
    return hashlib.sha1(plik.read_bytes()).hexdigest()[:8] if plik.is_file() else None


def odciski_zasobow(html):
    """Dopisuje ?v=skrót do adresów obrazów i dokumentów z /assets/img/ (src, srcset, href, content)."""
    def zamien(m):
        v = odcisk(m.group(1))
        return f"{m.group(1)}?v={v}" if v else m.group(1)
    return re.sub(r"(/assets/img/[\w./-]+\.(?:webp|png|jpe?g|svg|gif|pdf))(?![?\w])", zamien, html)
