"""Wspólne operacje na tekście i HTML (bez zależności od reszty generatora)."""
import datetime
import html as htmlmod
import re


MIESIACE = "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()
PYTANIA_FAQ = re.compile(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", re.S)


def esc(t):
    """Tekst bezpieczny w HTML i atrybutach (encje źródła nie są podwajane)."""
    return htmlmod.escape(htmlmod.unescape(t or ""), quote=True)


def bez_znacznikow(fragment):
    """Czysty tekst fragmentu HTML: bez znaczników i encji, z pojedynczymi spacjami."""
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def pytania_faq(html):
    """Pary (pytanie, odpowiedź) z akordeonów <details>, tylko te, których tytuł kończy się pytajnikiem."""
    return [(bez_znacznikow(q), bez_znacznikow(a)) for q, a in PYTANIA_FAQ.findall(html) if bez_znacznikow(q).endswith("?")]


def data_pl(iso):
    """Data ISO po polsku: 2026-12-07 → 7 grudnia 2026."""
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d.day} {MIESIACE[d.month - 1]} {d.year}"
