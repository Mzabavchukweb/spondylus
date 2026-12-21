#!/usr/bin/env python3
"""Buduje stronę spondylus.pl ze źródeł w src/ do katalogu dist/.

Użycie:
    python3 build.py                      # wersja produkcyjna
    python3 build.py --podglad /spondylus # podgląd na GitHub Pages (adresy z prefiksem, noindex)
    python3 build.py --bez-pomiaru        # kontrole w CI: produkcja bez pomiaru treści (pliki spoza repo)
"""
import argparse

from generator.budowanie import main as zbuduj
from generator.konfiguracja import USTAWIENIA


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--podglad", metavar="PREFIKS", default="",
                        help="zbuduj podgląd z adresami pod prefiksem, np. /spondylus")
    parser.add_argument("--bez-pomiaru", action="store_true",
                        help="bez anonimowego pomiaru treści (kontrole w CI, gdzie nie ma firma/system/skutecznosc)")
    argumenty = parser.parse_args()
    USTAWIENIA.podglad = argumenty.podglad
    USTAWIENIA.pomiar_skutecznosci = not argumenty.bez_pomiaru
    zbuduj()


if __name__ == "__main__":
    main()
