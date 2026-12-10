# spondylus.pl

Statyczna strona centrum medycznego Spondylus (Szczecin, Koszalin). Źródła w `src/`, generator w Pythonie, wynik w `dist/`
(czysty HTML, CSS i JS, bez frameworka i bez WordPressa). Adresy 1:1 ze starej strony: `/slug/` = `dist/slug/index.html`.

## Wymagania

- Python 3.11+ i `pip install -r requirements.txt` (Pillow: wymiary ilustracji).
- Do kontroli dostępności: Node 22, `npm ci` i `npx playwright install chromium`; do `npm run odbior` zainstalowany Google Chrome (odtwarza H.264).

## Polecenia

```
python3 build.py                     # buduje dist/ (strony, sitemap.xml, robots.txt, .htaccess, feed.xml, llms.txt)
python3 build.py --podglad /spondylus # podgląd na GitHub Pages: adresy z prefiksem, noindex, bez .htaccess i PHP
npm test                             # testy jednostkowe generatora (tests/)
npm run seo                          # tytuły, opisy, H1, canonical, JSON-LD, alt i wymiary obrazów
npm run wcag                         # WCAG 2.2 AA (axe-core) na wszystkich stronach, telefon i komputer
npm run check                        # wszystko powyżej po kolei
npm run odbior                       # zgoda na cookies i film na /wkladki-ortopedyczne/ w Google Chrome (sieć Google przechwycona)
python3 -m http.server 8790 --directory dist   # podgląd lokalny
```

Każda kontrola kończy się kodem 1 przy błędzie. Build przerywa się przy linku do nieistniejącej strony,
nieprzetworzonym znaczniku `{{…}}`, braku pliku grafiki lub obrazu udostępniania i braku wymaganej reguły w `.htaccess`.

## Struktura

| Ścieżka | Co zawiera |
|---|---|
| `src/pages/<slug>.html` | Treść podstron. `a__b.html` = adres `/a/b/`. |
| `src/blog/<slug>.html` | Wpisy bloga (treść 1:1 ze starej strony; lista na /blog/ i RSS składają się same). |
| `generator/konfiguracja.py` | Jedno źródło danych: placówki, kontakt, menu, przekierowania 301 i adresy 410. |
| `generator/szablony.py` | `<head>`, nagłówek, stopka, okno rejestracji, panel dostępności, wpis bloga. |
| `generator/tresc.py` | Wczytywanie stron, znaczniki, typografia (twarde spacje), alty, adresy, wersje zasobów. |
| `generator/seo.py` | JSON-LD (schema.org), `.htaccess`, `sitemap.xml`, `robots.txt`, RSS. |
| `generator/markdown.py` | Wersje Markdown stron i `llms.txt` / `llms-full.txt` dla wyszukiwarek. |
| `generator/obrazy.py` | Znaczniki grafik w treści (brak pliku = błąd budowania). |
| `generator/budowanie.py` | Kolejność kroków budowania i kontrole wyniku. |
| `assets/` | CSS (jeden plik, opis układu w nagłówku), JS, fonty (lokalnie), obrazy WebP, filmy (`video/`). |
| `static/` | Pliki kopiowane bez zmian: formularz `api/kontakt.php`, favicon, plik weryfikacji Search Console. |
| `narzedzia/` | `kontrola_seo.py`, `wcag.mjs`, `odbior.mjs` (zgoda na cookies i film w Google Chrome), `grafiki.py` (konwersja nowych zdjęć do WebP), `portrety.py` i `wytnij.swift` (wycinanie portretów, macOS). |
| `tests/` | Testy generatora (`unittest`, bez zależności). |

### Metadane strony

Na początku pliku w `src/pages` komentarze `<!-- klucz: wartość -->`:
`title`, `desc`, `nav` (grupa strony w llms.txt: `oferta`, `nfz`, `kadra`), `okruszki` (`Oferta=/oferta/ > Podologia`), `noindex`,
`osoba` (`Imię | rola | klucz placówki` → schema Person/Physician), `placowka`, `og` (obraz udostępniania).
Wpisy bloga dodatkowo: `h1`, `data`, `zmiana`, `zajawka` (tekst karty na liście wpisów).

Znaczniki w treści: `{{okruszki}}`, `{{wpisy}}`, `{{icon:nazwa}}`, `{{ilu:nazwa}}`, `{{portret:slug}}`, `{{obraz:ścieżka}}`, `{{fotka:ścieżka|ikona}}`.

## Zasady

- Dane placówek (adres, godziny, numer wewnętrzny, kalendarz ProAssist) zmienia się tylko w `generator/konfiguracja.py`;
  szablony, dane strukturalne i `main.js` (JSON w stopce) biorą je stamtąd.
- Tytuły i opisy stron ze starej strony są 1:1 (pozycje w Google); lista w `narzedzia/dane/seo-ze-starej-strony.json`
  zwalnia je z uwag o stylu w `npm run seo`, dopóki się nie zmienią.
- CSS bez efektów `:hover`; kolory i odstępy ze zmiennych w `:root`. Zmiany w miejscu, bez dopisywania warstw na końcu pliku.
- Zasoby mają w adresach `?v=` ze skrótu treści, więc długi cache w `.htaccess` jest bezpieczny.

## Nowy specjalista, wpis albo zdjęcie

1. Skopiuj podobny plik w `src/pages` (profil) lub `src/blog` (wpis), zmień metadane i treść.
2. Profil: dodaj kartę w `src/pages/kadra.html`; portret 600×750 WebP w `assets/img/portrety/<slug>.webp`.
3. Nowe zdjęcia i ilustracje: pliki źródłowe do `assets/src/` (poza repozytorium), potem `python3 narzedzia/grafiki.py`.
4. `npm run check`, potem wgranie zawartości `dist/` na serwer (tylko na polecenie właściciela).

## Formularz kontaktowy

`static/api/kontakt.php` wysyła wiadomość na doktor@spondylus.pl. Przyjmuje tylko POST ze strony spondylus.pl, pola wyboru
z listy dozwolonych wartości, ma ukryte pole na boty i limit 5 wiadomości na godzinę z jednego IP. Bez JavaScriptu
przekierowuje na `/kontakt/wyslano/` albo `/kontakt/nie-wyslano/`.

## Pomiar

Zgodnie z polityką prywatności (punkt 4). W HTML nie ma żadnego skryptu ani `noscript` Google; stopka podaje tylko JSON `#pomiar`
(wersja zgody, liczba dni, identyfikator GA4). `main.js` ładuje GA4 `G-YJRR4EB0F8` (gtag.js) dopiero po kliknięciu „Akceptuję statystyki”.
Zgoda włącza tylko `analytics_storage`; `ad_*` zostają zawsze `denied`, sygnały Google są wyłączone. Cookies `_ga` i `_ga_*` wygasają
razem ze zgodą (`cookie_expires` = czas do jej wygaśnięcia, `cookie_update: false`), więc kolejne wizyty ich nie przedłużają.
Zapis w localStorage to `spondylus-consent` = `{v, wybor, zapisano, wygasa}`. Wygasa po 180 dniach; stary `spondylus-cookies` nie liczy się jako zgoda.
Cofnięcie przyciskiem „Ustawienia cookies” w stopce zatrzymuje GA, usuwa `_ga`/`_ga_*`, zapisuje odmowę i odświeża stronę.
Zdarzenia z kodu: `click_tel` i `click_mail` (nazwy z dawnego kontenera GTM, parametr `miejsce` bez numeru i adresu) oraz `generate_lead`
po udanej wysyłce formularza, bez treści pól. Odsłony, przewinięcie i interakcje z formularzem zbiera pomiar rozszerzony ustawiony w GA4.
Kontener GTM `GTM-PB32PJXN` ze starej strony nie jest ładowany: miał tylko te dwa kliknięcia i `form_send` z formularza Contact Form 7,
więc dublowałby zdarzenia. Polityka prywatności wymienia jeszcze GTM; jej aktualizację uzgadnia właściciel strony.
Podgląd (`--podglad`, np. `/new`) działa bez pomiaru (JSON bez GA4) i zapisuje wybór osobno w `spondylus-consent-preview`.
Odbiór w Google Chrome: `python3 build.py && npm run odbior`. Sieć Google obsługuje lokalna atrapa, a ProAssist jest zablokowany.

## CI

`.github/workflows/podglad.yml`: przy każdym pushu na `main` build, testy, SEO i WCAG; dopiero po ich przejściu podgląd
na GitHub Pages: https://mzabavchukweb.github.io/spondylus/ (ukryty przed Google).
