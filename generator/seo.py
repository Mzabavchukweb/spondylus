"""Dane strukturalne (schema.org), .htaccess, mapa strony i kanał RSS."""
import datetime
import email.utils
import re
from zoneinfo import ZoneInfo

from .konfiguracja import (EMAIL, PLACOWKI, PRZEKIEROWANIA, SITE, TELEFON, TELEFON_MIEDZYNARODOWY, TEMATY_FORMULARZA,
                           USUNIETE)
from .tekst import esc, pytania_faq
from .tresc import adres_formularza


def placowka_ld(k):
    """Placówka jako MedicalClinic (schema.org): adres, godziny, współrzędne, strona placówki."""
    p = PLACOWKI[k]
    adres_pocztowy = {"@type": "PostalAddress", "streetAddress": p["ulica"], "addressLocality": p["miasto"],
             "addressRegion": "zachodniopomorskie", "addressCountry": "PL"}
    if p["kod"]:
        adres_pocztowy["postalCode"] = p["kod"]
    return {"@type": "MedicalClinic", "@id": f"{SITE}/#{k}", "name": p["nazwa"], "alternateName": p["wizytowka"], "address": adres_pocztowy,
            "telephone": TELEFON_MIEDZYNARODOWY, "email": EMAIL, "url": f"{SITE}{p['strona']}",
            "parentOrganization": {"@id": f"{SITE}/#organizacja"},
            # współrzędne budynków z OpenStreetMap (Nominatim, 4.11.2026)
            "geo": {"@type": "GeoCoordinates", "latitude": p["geo"][0], "longitude": p["geo"][1]}, "hasMap": p["mapa"],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                           "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                           "opens": p["od"], "closes": p["do"]}]}


ORGANIZACJA = {"@type": "MedicalOrganization", "@id": f"{SITE}/#organizacja", "name": "Spondylus",
               "legalName": "Spondylus Wojciech Wetoszka sp.k.", "url": SITE + "/", "logo": f"{SITE}/assets/img/logo.png",
               "foundingDate": "1989", "telephone": TELEFON_MIEDZYNARODOWY, "email": EMAIL,
               "sameAs": ["https://www.facebook.com/doktor.spondylus/"],
               "founder": {"@type": "Person", "name": "Ryszard Wetoszka", "honorificPrefix": "dr"},
               "areaServed": [{"@type": "City", "name": "Szczecin"}, {"@type": "City", "name": "Koszalin"}],
               "department": [{"@id": f"{SITE}/#{k}"} for k in ("szczecin-jp", "szczecin-ul", "koszalin")]}


def okruszki_ld(okruszki, url):
    """Okruszki strony jako BreadcrumbList (schema.org)."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or url)} for i, (n, u) in enumerate(okruszki)]}


def faq_ld(body):
    """Pytania i odpowiedzi z <details><summary> na stronie (to samo, co widzi pacjent); paragrafy regulaminu to nie FAQ."""
    pary = pytania_faq(body)
    if len(pary) < 2:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pary]}


def dane_strukturalne(m, url, body):
    """Bloki JSON-LD strony: organizacja i placówki, okruszki, specjalista, wpis bloga, FAQ."""
    ld = []
    if url in ("/", "/kontakt/", "/o-nas/", "/placowki/"):
        ld.append({"@context": "https://schema.org", "@graph": [ORGANIZACJA] + [placowka_ld(k) for k in PLACOWKI]})
    elif m.get("placowka") in PLACOWKI:
        ld.append({"@context": "https://schema.org", "@graph": [ORGANIZACJA, placowka_ld(m["placowka"])]})
    if m.get("okruszki"):
        ld.append(okruszki_ld(m["okruszki"], url))
    if m.get("osoba"):  # „Imię Nazwisko | rola | klucz placówki”
        imie, rola, pl = [x.strip() for x in m["osoba"].split("|")]
        # Person także dla lekarzy: Physician w schema.org to placówka (MedicalBusiness), bez jobTitle i worksFor
        osoba = {"@context": "https://schema.org", "@type": "Person",
                 "name": imie, "jobTitle": rola, "url": SITE + url, "worksFor": {"@id": f"{SITE}/#organizacja"}}
        if pl in PLACOWKI:
            osoba["workLocation"] = {"@id": f"{SITE}/#{pl}"}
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


def htaccess():
    """.htaccess serwera: https bez www, ukośnik na końcu, 301 ze starych adresów, 410 usuniętych, cache, nagłówki."""
    linie = ["# Wygenerowane przez build.py. Nie edytować ręcznie.",
             # serwer cyber_Folks: PHP 8.4 dla formularza (api/) i ochrona plików WordPressa, który zostaje na serwerze (wp-config.php z hasłami bazy)
             "AddHandler application/x-httpd-php84 php",
             "<Files wp-config.php>", "    Require all denied", "</Files>",
             '<FilesMatch "^\\.(ht|user\\.ini)|^debug\\.log$">', "    Require all denied", "</FilesMatch>", "",
             "Options -Indexes", "DirectoryIndex index.html",
             "ErrorDocument 404 /404.html", "AddDefaultCharset utf-8", "AddType text/markdown;charset=utf-8 .md", "AddType text/plain;charset=utf-8 .txt", "", "RewriteEngine On",
             "# Booksy podologa w Koszalinie (reguła klienta, 302 bez parametrów, bez cache)",
             "RewriteRule ^podolog-koszalin/?$ https://booksy.com/pl-pl/358403_spondylus-podolog_podologia_19501_koszalin [R=302,L,QSD]",
             "<IfModule mod_headers.c>",
             '    Header always set Cache-Control "no-store" "expr=%{REQUEST_URI} =~ m#^/podolog-koszalin/?$#"',
             "</IfModule>", "",
             "# jeden adres: https i bez www",
             "RewriteCond %{HTTPS} off [OR]", "RewriteCond %{HTTP_HOST} ^www\\. [NC]",
             "RewriteRule ^(.*)$ https://spondylus.pl/$1 [R=301,L]",
             "# kanał RSS bloga", "RewriteRule ^feed/?$ /feed.xml [L,T=application/rss+xml]",
             "# ?p=ID i podobne adresy WordPressa", "RewriteCond %{QUERY_STRING} (^|&)(p|page_id)=\\d+ [NC]",
             "RewriteRule ^$ /? [R=301,L]", "", "# przekierowania 301 ze starych adresów"]
    for stary, nowy in PRZEKIEROWANIA:
        linie.append(f"RewriteRule ^{stary}/?$ {nowy} [R=301,L]")
    linie += ["", "# sklep, członkostwo i pliki starego WordPressa: usunięte na stałe"]
    for u in USUNIETE:
        linie.append(f"RewriteRule ^{u}/?$ - [G,L]")
    # ukośnik na końcu jak w WordPressie: po przekierowaniach, żeby stary adres bez ukośnika miał jeden skok, nie dwa
    linie += ["", "# ukośnik na końcu jak w WordPressie",
              "RewriteCond %{REQUEST_FILENAME} !-f", "RewriteCond %{REQUEST_URI} !(\\.[a-z0-9]+|/)$ [NC]",
              "RewriteRule ^(.*)$ /$1/ [R=301,L]"]
    linie += ["", "<IfModule mod_deflate.c>",
              "AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml application/xml application/rss+xml text/plain",
              "</IfModule>", "<IfModule mod_expires.c>", "ExpiresActive On", 'ExpiresByType text/html "access plus 0 seconds"',
              'ExpiresByType text/css "access plus 1 year"', 'ExpiresByType application/javascript "access plus 1 year"',
              'ExpiresByType image/webp "access plus 1 year"', 'ExpiresByType image/png "access plus 1 year"',
              'ExpiresByType image/jpeg "access plus 1 year"', 'ExpiresByType font/woff2 "access plus 1 year"', "</IfModule>",
              "<IfModule mod_headers.c>", 'Header always set X-Content-Type-Options "nosniff"',
              'Header always set Referrer-Policy "strict-origin-when-cross-origin"',
              'Header always set X-Frame-Options "SAMEORIGIN"',
              'Header always set Strict-Transport-Security "max-age=31536000"',
              # strona nie używa kamery, mikrofonu, lokalizacji ani płatności; kalendarz ProAssist działa w iframe bez nich
              'Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()"',
              "</IfModule>", ""]
    return "\n".join(linie)


def sitemap(adresy):
    """sitemap.xml z datami ostatniej zmiany (None: adres bez daty, np. strona wdrażana osobno)."""
    w = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in sorted(adresy.items()):
        data = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        w.append(f"<url><loc>{SITE}{url}</loc>{data}</url>")
    w.append("</urlset>")
    return "\n".join(w) + "\n"


def rss(wpisy):
    """Kanał RSS 2.0 poradników (feed.xml, pod adresem /feed/)."""
    def rfc(data):
        """Data wpisu (czas polski) w formacie RFC 822 z właściwą strefą: +0100 zimą, +0200 latem."""
        return email.utils.format_datetime(datetime.datetime.fromisoformat(data).replace(tzinfo=ZoneInfo("Europe/Warsaw")))
    items = "".join(
        f"<item><title>{esc(m['h1'])}</title><link>{SITE}{u}</link><guid>{SITE}{u}</guid>"
        f"<pubDate>{rfc(m['data'])}</pubDate><description>{esc(m['desc'])}</description></item>\n"
        for u, m in wpisy)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Spondylus: poradniki</title>'
            f"<link>{SITE}/blog/</link><description>Poradniki specjalistów Spondylus</description><language>pl</language>\n"
            f"{items}</channel></rss>\n")


def robots():
    """robots.txt: wszystko poza /api/ (formularz) dozwolone dla wszystkich robotów."""
    return ("User-agent: *\nDisallow: /api/\n\n"
            + f"# Mapa treści: {SITE}/llms.txt (pełna treść: {SITE}/llms-full.txt)\n"
            + f"Sitemap: {SITE}/sitemap.xml\n")


def konfiguracja_formularza():
    """api/konfiguracja.php dla formularza kontaktowego: odbiorca, telefon, dozwolone placówki i tematy."""
    def napis(tekst):  # literał PHP w apostrofach: bez interpolacji zmiennych
        return "'" + tekst.replace("\\", "\\\\").replace("'", "\\'") + "'"

    def lista(wartosci):
        return "[" + ", ".join(napis(x) for x in wartosci) + "]"
    return ("<?php\n// Wygenerowane przez build.py z generator/konfiguracja.py. Nie edytować ręcznie.\n"
            f"const ODBIORCA = {napis(EMAIL)};\n"
            f"const TELEFON = {napis(TELEFON)};\n"
            f"const PLACOWKI = {lista(adres_formularza(p) for p in PLACOWKI.values())};\n"
            f"const TEMATY = {lista(TEMATY_FORMULARZA)};\n")
