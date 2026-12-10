"""Wczytywanie stron źródłowych i przetwarzanie HTML: znaczniki, typografia, dostępność, adresy."""
import functools
import hashlib
import re

from .ikony import icon
from .konfiguracja import PLACOWKI, ROOT, TEMATY_FORMULARZA, USTAWIENIA
from .obrazy import fotka, ilu, obraz, portret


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
    body = re.sub(r"\{\{portret:([\w-]+)(?:\|([^}]*))?\}\}", portret, body)
    body = re.sub(r"\{\{ilu:([\w-]+)(?:\|([^}]*))?\}\}", ilu, body)
    body = re.sub(r"\{\{obraz:([\w/.-]+)\}\}", obraz, body)
    body = re.sub(r"\{\{fotka:([\w/.-]+)(?:\|([^}]*))?\}\}", fotka, body)
    body = re.sub(r"\{\{icon:([\w-]+)(?::([\w-]+))?\}\}", lambda m: icon(m.group(1), m.group(2) or ""), body)
    body = body.replace("{{opcje-placowek}}", "".join(f"<option>{adres_formularza(p)}</option>" for p in PLACOWKI.values()))
    body = body.replace("{{opcje-tematow}}", "".join(f"<option>{t}</option>" for t in TEMATY_FORMULARZA))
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


def na_podglad(html):
    """Wersja do podglądu na GitHub Pages: adresy z prefiksem, noindex, znacznik dla formularza."""
    html = re.sub(r'((?:href|src|action|data-src|poster)=")/(?!/)', rf"\1{USTAWIENIA.podglad}/", html)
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


@functools.cache
def odcisk(sciezka):
    """Krótki skrót treści pliku z assets/ (do ?v=): po podmianie zdjęcia zmienia się adres, więc długi cache nie szkodzi."""
    plik = ROOT / sciezka.lstrip("/")
    return hashlib.sha1(plik.read_bytes()).hexdigest()[:8] if plik.is_file() else None


def odciski_zasobow(html):
    """Dopisuje ?v=skrót do adresów obrazów, dokumentów i filmów z /assets/img/ i /assets/video/ (src, srcset, href, content, poster)."""
    def zamien(m):
        v = odcisk(m.group(1))
        return f"{m.group(1)}?v={v}" if v else m.group(1)
    return re.sub(r"(/assets/(?:img|video)/[\w./-]+\.(?:webp|png|jpe?g|svg|gif|pdf|mp4))(?![?\w])", zamien, html)


def adres_formularza(p):
    """Placówka w formularzu kontaktowym i w treści wiadomości: „Szczecin, ul. Unii Lubelskiej 2B”."""
    return f"{p['miasto']}, {p['ulica']}"
