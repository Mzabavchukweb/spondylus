#!/usr/bin/env python3
"""Konwersja grafik źródłowych (assets/src/, poza repozytorium: duże pliki z sesji) do WebP w assets/img/.

Uruchamiane ręcznie po dodaniu nowych zdjęć lub ilustracji; wynik (assets/img/) jest w repozytorium,
więc build nie potrzebuje plików źródłowych.
    python3 narzedzia/grafiki.py
"""
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent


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


if __name__ == "__main__":
    przygotuj_zdjecia_objawow()
    przygotuj_ilustracje()
