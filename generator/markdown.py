"""Wersje Markdown stron i mapa treści llms.txt dla wyszukiwarek."""
from html.parser import HTMLParser
import html as htmlmod
import re

from .konfiguracja import PLACOWKI, SITE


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
    """Adres wersji Markdown strony: /oferta/ → /oferta.md, strona główna → /index.md."""
    return f"{SITE}/index.md" if url == "/" else f"{SITE}{url.rstrip('/')}.md"


def faq_strony_glownej(html):
    """Pytania i odpowiedzi z akordeonów strony głównej jako lista Markdown (do llms.txt)."""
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
