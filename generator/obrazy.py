"""Znaczniki grafik w treści: {{ilu:nazwa}}, {{portret:slug|alt}}, {{fotka:ścieżka|alt}}, {{obraz:ścieżka}}.

Tekst alternatywny po „|” (bez niego obraz jest ozdobnikiem z pustym alt).

Każdy znacznik wymaga istniejącego pliku w assets/img/; brak pliku przerywa budowanie (bez cichych zamienników).
Nowe grafiki z plików źródłowych przygotowuje narzedzia/grafiki.py.
"""
import functools
from PIL import Image

from .konfiguracja import ROOT
from .tekst import esc


class BrakGrafiki(FileNotFoundError):
    """Znacznik w treści wskazuje plik, którego nie ma w assets/img/."""


def wymagaj(sciezka):
    """Ścieżka pliku w projekcie; brak pliku przerywa budowanie."""
    plik = ROOT / sciezka
    if not plik.exists():
        raise BrakGrafiki(f"brak pliku {sciezka}")
    return plik


@functools.cache
def rozmiar(sciezka):
    """Szerokość i wysokość obrazu (do atrybutów width/height, bez przesunięć układu)."""
    with Image.open(wymagaj(sciezka)) as im:
        return im.size


def alt(m):
    """Tekst alternatywny z drugiego parametru znacznika (pusty = ozdobnik)."""
    return esc(m.group(2) or "")


def ilu(m):
    """{{ilu:nazwa|alt}}: ilustracja 3D, zwykle ozdobnik. Sceny (scena-*, hist3-*) mają własne proporcje."""
    nazwa = m.group(1)
    sciezka = f"assets/img/ilu/{nazwa}.webp"
    if nazwa.startswith(("scena-", "hist3-")):
        w, h = rozmiar(sciezka)
        return f'<img class="ilu ilu--scena" src="/{sciezka}" alt="{alt(m)}" width="{w}" height="{h}" loading="lazy">'
    wymagaj(sciezka)
    return f'<img class="ilu" src="/{sciezka}" alt="{alt(m)}" width="256" height="256" loading="lazy">'


def obraz(m):
    """{{obraz:ścieżka}}: dowolny obraz z assets/ jako ozdobna ilustracja z wymiarami z pliku."""
    sciezka = m.group(1)
    w, h = rozmiar(sciezka)
    return f'<img class="ilu" src="/{sciezka}" alt="" width="{w}" height="{h}" loading="lazy">'


def portret(m):
    """{{portret:slug|alt}}: portret specjalisty w jednolitym kadrze 4:5."""
    sciezka = f"assets/img/portrety/{m.group(1)}.webp"
    wymagaj(sciezka)
    return f'<img class="is-szablon" src="/{sciezka}" alt="{alt(m)}" loading="lazy" width="600" height="750">'


def fotka(m):
    """{{fotka:ścieżka|alt}}: zdjęcie dolegliwości na stronie głównej."""
    sciezka = m.group(1)
    wymagaj(sciezka)
    return f'<span class="objaw__img"><img src="/{sciezka}" alt="{alt(m)}" loading="lazy" width="768" height="512"></span>'


IKONA_TELEFONU = '<img class="ilu" src="/assets/img/ilu/telefon.webp" alt="" width="256" height="256">'
IKONA_DOSTEPNOSCI = '<img class="ilu" src="/assets/img/ilu/dostepnosc.webp" alt="" width="256" height="256">'
