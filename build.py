#!/usr/bin/env python3
"""Buduje stronę spondylus.pl ze źródeł w src/ do katalogu dist/.

Użycie:
    python3 build.py                      # wersja produkcyjna
    python3 build.py --podglad /spondylus # podgląd na GitHub Pages (adresy z prefiksem, noindex)
"""
import argparse

from generator.budowanie import main as zbuduj
from generator.konfiguracja import USTAWIENIA


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--podglad", metavar="PREFIKS", default="",
                        help="zbuduj podgląd z adresami pod prefiksem, np. /spondylus")
    USTAWIENIA.podglad = parser.parse_args().podglad
    zbuduj()


if __name__ == "__main__":
    main()
