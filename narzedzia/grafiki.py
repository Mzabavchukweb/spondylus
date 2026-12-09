#!/usr/bin/env python3
"""Konwersja grafik źródłowych (assets/src/, poza repozytorium: duże pliki z sesji) do WebP w assets/img/.

Uruchamiane ręcznie po dodaniu nowych zdjęć lub ilustracji; wynik (assets/img/) jest w repozytorium,
więc build nie potrzebuje plików źródłowych.
    python3 narzedzia/grafiki.py
"""
import pathlib

from PIL import Image, ImageChops

ROOT = pathlib.Path(__file__).resolve().parent.parent
IKONY_MENU = ("oferta", "wyroby", "refundacja")   # kolejność ikon na arkuszu, od lewej
KOLOR_IKON = (21, 128, 61)                        # --brand-600 ze style.css


def przygotuj_zdjecia_objawow():
    """Zdjęcia z assets/src/objawy/ zamienia na WebP 768x512 w assets/img/objawy/."""
    src, dst = ROOT / "assets/src/objawy", ROOT / "assets/img/objawy"
    if not src.exists():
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
            nw = int(h * cel)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / cel)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im.resize((768, 512), Image.LANCZOS).save(out, quality=80)
        print("zdjęcie:", out.name)


def przygotuj_ilustracje():
    """PNG z przezroczystym tłem z assets/src/ilustracje/ przycina do treści, wyrównuje margines i zapisuje jako WebP 256x256."""
    src, dst = ROOT / "assets/src/ilustracje", ROOT / "assets/img/ilu"
    if not src.exists():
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


def przygotuj_ikony_menu():
    """Arkusz ikon menu (assets/src/ikony-menu/arkusz.png: wygenerowane zielone ikony liniowe w rzędzie na białym tle)
    tnie na osobne ikony: przezroczyste tło, kolor marki, wspólna skala (te same grubości linii), WebP 44 i 66 px
    w assets/img/ikony/menu-*.webp (ikona ma na stronie 18 do 22 px, pliki są na ekrany 2x i 3x)."""
    arkusz = ROOT / "assets/src/ikony-menu/arkusz.png"
    if not arkusz.exists():
        return
    r, _, b = Image.open(arkusz).convert("RGB").split()
    # linia jest zielona, więc ma mało czerwieni i niebieskiego: im ciemniej w tych kanałach, tym mniej przezroczysty piksel
    krycie = ImageChops.add(r, b, scale=2).point(lambda v: max(0, min(255, round((250 - v) * 255 / 225))))
    kolumny = krycie.resize((krycie.width, 1), Image.BOX).point(lambda v: 255 if v else 0).tobytes()
    zakresy, start = [], None
    for x, zajeta in enumerate(kolumny + b"\x00"):
        if zajeta and start is None:
            start = x
        elif not zajeta and start is not None:
            zakresy.append((start, x))
            start = None
    if len(zakresy) != len(IKONY_MENU):
        raise SystemExit(f"ikony menu: na arkuszu jest {len(zakresy)} ikon, a ma być {len(IKONY_MENU)}")
    wyciete = [krycie.crop((x0, 0, x1, krycie.height)) for x0, x1 in zakresy]
    wyciete = [w.crop(w.getbbox()) for w in wyciete]
    bok = round(max(max(w.size) for w in wyciete) * 1.04)
    for nazwa, w in zip(IKONY_MENU, wyciete):
        plotno = Image.new("L", (bok, bok), 0)
        plotno.paste(w, ((bok - w.width) // 2, (bok - w.height) // 2))
        ikona = Image.new("RGBA", (bok, bok), KOLOR_IKON + (0,))
        ikona.putalpha(plotno)
        for px in (44, 66):
            out = ROOT / f"assets/img/ikony/menu-{nazwa}-{px}.webp"
            ikona.resize((px, px), Image.LANCZOS).save(out, lossless=True)
            print("ikona menu:", out.name)


if __name__ == "__main__":
    przygotuj_zdjecia_objawow()
    przygotuj_ilustracje()
    przygotuj_ikony_menu()
