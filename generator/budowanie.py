"""Składanie całego serwisu do dist/: strony, wpisy, Markdown, pliki serwisowe i kontrole jakości."""
import datetime
import functools
import json
import os
import re
import shutil
import subprocess
import sys

from .konfiguracja import BLOG, DIST, KALENDARZE_OSOB, KLUCZE_POMIARU, POMIAR_SKUTECZNOSCI, PRZEKIEROWANIA, ROOT, SITE, SRC, STRONY_OSOBNE, USTAWIENIA, USUNIETE
from .markdown import adres_md, mapa_tresci, strona_md
from .seo import htaccess, konfiguracja_formularza, robots, rss, sitemap
from .szablony import lista_wpisow, okruszki_html, osoby, strona, szablon_artykulu
from .tresc import adres, bez_lamania, na_podglad, przetworz, wczytaj


# Reguła klienta w .htaccess, która musi zostać dosłownie (Booksy podologa w Koszalinie).
WYMAGANE_W_HTACCESS = (
    "RewriteEngine On",
    "RewriteRule ^podolog-koszalin/?$ https://booksy.com/pl-pl/358403_spondylus-podolog_podologia_19501_koszalin [R=302,L,QSD]",
    '<IfModule mod_headers.c>\n    Header always set Cache-Control "no-store" "expr=%{REQUEST_URI} =~ m#^/podolog-koszalin/?$#"\n</IfModule>',
)


# Blok hostingu (cyber_Folks, 22.12.2026): wyjątki ModSecurity dla OAI-SearchBot i PerplexityBot. Ma stać na samym
# początku .htaccess przy każdym wdrożeniu. Kopia 1:1 z produkcji, tylko lokalnie (poza gitem: repozytorium jest
# publiczne, a to konfiguracja zabezpieczeń hostingu). Gdy hosting zmieni blok, podmień plik nową kopią z serwera.
# Kontrole w CI nie mają pliku: zmienna KONTROLE_BEZ_BLOKU_HOSTINGU=1 daje tam pusty blok (CI niczego nie wdraża).
BLOK_HOSTINGU = ROOT / "generator" / "htaccess-hosting.conf"
POCZATEK_BLOKU, KONIEC_BLOKU = "# BEGIN SPONDYLUS CRAWLER TRIAL", "# END SPONDYLUS CRAWLER TRIAL"


class BladBudowania(Exception):
    """Wynik budowania nie spełnia kontroli jakości (zepsuty link, nieprzetworzony znacznik, brak reguły)."""


@functools.cache
def data_zmiany(plik):
    """Data ostatniej zmiany pliku z historii git (stała między budowaniami); bez gita: data modyfikacji pliku."""
    try:
        wynik = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(plik)], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        wynik = ""
    return wynik or datetime.date.fromtimestamp(plik.stat().st_mtime).isoformat()


def przygotuj_katalog():
    """Czyści dist/ (zawartość, nie folder: lokalny serwer podglądu działa dalej) i kopiuje zasoby oraz pliki statyczne."""
    DIST.mkdir(exist_ok=True)
    for f in DIST.iterdir():
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    shutil.copytree(ROOT / "assets", DIST / "assets", ignore=shutil.ignore_patterns("src", ".DS_Store"))
    for f in (ROOT / "static").iterdir():
        if USTAWIENIA.podglad and f.name == "api":
            continue  # GitHub Pages nie wykonuje PHP: źródło formularza nie trafia do publicznego podglądu
        (shutil.copytree if f.is_dir() else shutil.copy2)(f, DIST / f.name)


def kopiuj_pomiar_skutecznosci():
    """Anonimowy pomiar treści (firma/system/skutecznosc): skrypt, odbiór zgłoszeń i klucz raportu dla panelu projektów.
    Klucz leży poza repozytorium (firma/.sekrety); dane zbierają się na serwerze w api/dane-pomiaru/."""
    shutil.copy2(POMIAR_SKUTECZNOSCI / "skutecznosc.min.js", DIST / "assets/js/skutecznosc.js")
    shutil.copy2(POMIAR_SKUTECZNOSCI / "skutecznosc.php", DIST / "api/skutecznosc.php")
    klucz = json.loads(KLUCZE_POMIARU.read_text(encoding="utf-8"))["spondylus"]
    (DIST / "api/skutecznosc-klucz.php").write_text("<?php return " + json.dumps(klucz) + ";\n", encoding="utf-8")


def minifikuj_css():
    """Lżejszy CSS w dist/: bez komentarzy i zbędnych odstępów (źródło w assets/ zostaje czytelne)."""
    plik = DIST / "assets/css/style.css"
    css = re.sub(r"/\*.*?\*/", "", plik.read_text(encoding="utf-8"), flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css).replace(";}", "}")
    plik.write_text(css.strip(), encoding="utf-8")


def wczytaj_wpisy():
    """Wpisy bloga posortowane od najnowszego: lista (adres, metadane z treścią w kluczu „_body”)."""
    wpisy = []
    for plik in sorted(BLOG.glob("*.html")):
        m, body = wczytaj(plik)
        m["typ"] = "wpis"
        m.setdefault("okruszki", [("Strona główna", "/"), ("Poradniki", "/blog/"), (m["h1"], None)])
        m["_body"] = body
        wpisy.append((f"/{plik.stem}/", m))
    return sorted(wpisy, key=lambda w: w[1]["data"], reverse=True)


def zbuduj_wpisy(wpisy, wyniki, mapa):
    """Wpisy bloga w szablonie artykułu; data zmiany wpisu trafia do mapy strony."""
    for url, m in wpisy:
        wyniki[url] = strona(m, url, szablon_artykulu(m, przetworz(m.pop("_body"))))
        mapa[url] = (m.get("zmiana") or m["data"])[:10]


def zbuduj_strony(wpisy, wyniki, mapa):
    """Podstrony z src/pages; zwraca listę (adres, metadane)."""
    opisy = []
    for plik in sorted(SRC.glob("*.html")):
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
            mapa[url] = m.get("zmiana") or data_zmiany(plik)
    return opisy


def dodaj_markdown(wyniki, metadane):
    """Wersja Markdown każdej indeksowanej strony (dla wyszukiwarek) i link do niej w <head>; zwraca treści do llms-full.txt."""
    pelny = []
    for url, html in list(wyniki.items()):
        m = metadane.get(url)
        if not m or m.get("noindex") or url == "/404/":
            continue
        md = strona_md(html, url, m)
        plik = DIST / ("index.md" if url == "/" else url.strip("/") + ".md")
        plik.parent.mkdir(parents=True, exist_ok=True)
        plik.write_text(md, encoding="utf-8")
        pelny.append(md)
        wyniki[url] = html.replace("</head>", f'<link rel="alternate" type="text/markdown" href="{adres_md(url)}">\n</head>', 1)
    return pelny


def zapisz(url, html):
    """Zapisuje stronę jako dist/<adres>/index.html (w podglądzie: adresy z prefiksem i noindex)."""
    html = bez_lamania(html)
    if USTAWIENIA.podglad:
        html = na_podglad(html)
    cel = DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html"
    cel.parent.mkdir(parents=True, exist_ok=True)
    cel.write_text(html, encoding="utf-8")


def blok_hostingu():
    """Blok SPONDYLUS CRAWLER TRIAL z pliku; bez niego (albo uszkodzony) produkcyjny build się nie uda."""
    try:
        blok = BLOK_HOSTINGU.read_text(encoding="utf-8").strip("\n")
    except OSError:
        if os.environ.get("KONTROLE_BEZ_BLOKU_HOSTINGU") == "1":
            return POCZATEK_BLOKU + "\n# kontrole CI: prawdziwy blok jest tylko w kopii lokalnej\n" + KONIEC_BLOKU
        raise BladBudowania(f"brak {BLOK_HOSTINGU.name}: blok hostingu musi zostać na początku .htaccess") from None
    if not blok.startswith(POCZATEK_BLOKU) or not blok.endswith(KONIEC_BLOKU):
        raise BladBudowania(f"{BLOK_HOSTINGU.name} nie zaczyna się od {POCZATEK_BLOKU} albo nie kończy na {KONIEC_BLOKU}")
    return blok


def htaccess_produkcji():
    """Pełny .htaccess: najpierw blok hostingu bez zmian, potem nasze reguły (kontrola reguły klienta)."""
    ht = htaccess()
    brak = [r for r in WYMAGANE_W_HTACCESS if r not in ht]
    if brak:
        raise BladBudowania("w .htaccess brakuje wymaganej reguły klienta: " + brak[0].splitlines()[0])
    return blok_hostingu() + "\n\n" + ht


def strony_poza_wyjatkami(adresy):
    """Adresy z mapy witryny, których nie ma na liście stron w bloku hostingu (boty AI dostaną tam 429).
    Takie strony trzeba zgłosić Sebastianowi przed wdrożeniem, żeby hosting dopisał je do wyjątków."""
    m = re.search(r"index\[\.\]html\|\(\?:([^()]*)\)\(\?:/", blok_hostingu())
    if not m:
        return []   # blok bez listy stron (kontrole CI): nie ma z czym porównać
    znane = set(m.group(1).split("|"))
    return sorted(u for u in adresy if u.strip("/") and u.strip("/") not in znane)


def zapisz_pliki_serwisu(mapa, wpisy, opisy, wyniki, pelny):
    """.htaccess, sitemap.xml, robots.txt, feed.xml, llms.txt i llms-full.txt."""
    if USTAWIENIA.podglad:  # GitHub Pages: nic do indeksowania, bez .htaccess (serwer go nie czyta)
        (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (DIST / ".nojekyll").write_text("", encoding="utf-8")
    else:
        (DIST / ".htaccess").write_text(htaccess_produkcji(), encoding="utf-8")
        nowe = strony_poza_wyjatkami({**mapa, **dict.fromkeys(STRONY_OSOBNE)})
        if nowe:
            print("UWAGA: strony spoza wyjątków hostingu dla botów AI (zgłosić Sebastianowi przed wdrożeniem): " + ", ".join(nowe), file=sys.stderr)
        (DIST / "robots.txt").write_text(robots(), encoding="utf-8")
        (DIST / "api/konfiguracja.php").write_text(konfiguracja_formularza(), encoding="utf-8")
        if USTAWIENIA.pomiar_skutecznosci:
            kopiuj_pomiar_skutecznosci()
    (DIST / "sitemap.xml").write_text(sitemap({**mapa, **dict.fromkeys(STRONY_OSOBNE)}), encoding="utf-8")
    (DIST / "feed.xml").write_text(rss(wpisy), encoding="utf-8")
    (DIST / "llms.txt").write_text(mapa_tresci(sorted(opisy), wpisy, wyniki.get("/", "")), encoding="utf-8")
    (DIST / "llms-full.txt").write_text(
        f"# Spondylus: pełna treść serwisu {SITE}\n\nWszystkie strony i poradniki w Markdown, "
        f"w kolejności mapy treści ({SITE}/llms.txt).\n\n" + "\n\n".join(pelny), encoding="utf-8")


def sprawdz_linki(wyniki, znane):
    """Linki wewnętrzne prowadzące donikąd (ani do strony z tej budowy, ani do pliku w dist/)."""
    bledy = set()
    for url, html in wyniki.items():
        for h in re.findall(r'href="(/[^"#?]*)', html):
            if h.startswith(("/assets/", "/feed/", "/wp-content/")) or h in znane:
                continue
            if not (DIST / h.lstrip("/")).exists():
                bledy.add(f"{url} -> {h}")
    return sorted(bledy)


def sprawdz_kotwice(wyniki):
    """Kotwice (#id) bez celu: na tej samej stronie albo na innej stronie z tej budowy (np. spis treści wpisu, /#programy)."""
    identyfikatory = {url: set(re.findall(r'\sid="([^"]+)"', html)) for url, html in wyniki.items()}
    bledy = set()
    for url, html in wyniki.items():
        for sciezka, kotwica in re.findall(r'href="(/[^"#?]*)?#([^"]+)"', html):
            cel = sciezka or url
            if cel in identyfikatory and kotwica not in identyfikatory[cel]:
                bledy.add(f"{url} -> {sciezka}#{kotwica}")
    return sorted(bledy)


def sprawdz_przekierowania(adresy):
    """Reguły 301/410 nie mogą zasłaniać stron z tej budowy, a cel 301 musi być stroną (bez łańcuchów przekierowań)."""
    bledy = []
    for wzor in [stary for stary, _ in PRZEKIEROWANIA] + USUNIETE:
        for url in adresy:
            if url != "/" and re.fullmatch(wzor, url.strip("/")):
                bledy.append(f"reguła ^{wzor}/?$ zasłania stronę {url}")
    for stary, cel in PRZEKIEROWANIA:
        if cel.split("#")[0] not in adresy and not cel.startswith("/sitemap.xml"):
            bledy.append(f"przekierowanie {stary} → {cel}: cel nie jest stroną z tej budowy")
    return bledy


def sprawdz_rezerwacje(wyniki):
    """Każdy przycisk zapisu do osoby (data-person) ma jej kalendarz, a każdy kalendarz ma profil z placówką z listy."""
    bledy = sorted(f"{url}: data-person=\"{o}\" bez kalendarza w KALENDARZE_OSOB"
                   for url, html in wyniki.items() for o in set(re.findall(r'data-person="([^"]+)"', html)) if o not in osoby())
    bledy += [f"kalendarz {o}: brak profilu src/pages/{o}.html z metadanymi „osoba” i placówką z listy"
              for o in KALENDARZE_OSOB if o not in osoby()]
    return bledy


def sprawdz_znaczniki(wyniki):
    """Znaczniki szablonu ({{…}}), których żaden etap nie przetworzył."""
    return sorted(f"{url}: {z}" for url, html in wyniki.items() for z in set(re.findall(r"\{\{[^}]{0,60}\}\}", html)))


def build():
    """Buduje cały serwis do dist/; przy błędzie kontroli przerywa przed zapisem stron."""
    przygotuj_katalog()
    minifikuj_css()
    wyniki, mapa = {}, {}
    wpisy = wczytaj_wpisy()
    znane = {url for url, _ in wpisy} | {adres(p) for p in SRC.glob("*.html")} | set(STRONY_OSOBNE)
    zbuduj_wpisy(wpisy, wyniki, mapa)
    opisy = zbuduj_strony(wpisy, wyniki, mapa)
    pelny = dodaj_markdown(wyniki, {**dict(opisy), **dict(wpisy)})

    bledy = [f"link do nieistniejącej strony: {b}" for b in sprawdz_linki(wyniki, znane)]
    bledy += [f"kotwica bez celu: {b}" for b in sprawdz_kotwice(wyniki)]
    bledy += [f"nieprzetworzony znacznik: {b}" for b in sprawdz_znaczniki(wyniki)]
    bledy += sprawdz_przekierowania(set(wyniki))
    bledy += sprawdz_rezerwacje(wyniki)
    if bledy:
        raise BladBudowania("\n  " + "\n  ".join(bledy))

    for url, html in wyniki.items():
        zapisz(url, html)
    # strona 404 jako plik w katalogu głównym (ErrorDocument w .htaccess)
    if (DIST / "404" / "index.html").exists():
        (DIST / "404" / "index.html").rename(DIST / "404.html")
        (DIST / "404").rmdir()
        mapa.pop("/404/", None)
    zapisz_pliki_serwisu(mapa, wpisy, opisy, wyniki, pelny)
    print(f"zbudowano {len(wyniki)} stron ({len(wpisy)} wpisów), mapa strony: {len(mapa)} adresów")


def main():
    """Punkt wejścia build.py: błąd budowania kończy proces kodem 1 (CI przerywa wdrożenie)."""
    try:
        build()
    except (BladBudowania, FileNotFoundError) as e:
        sys.exit(f"BŁĄD: {e}")
