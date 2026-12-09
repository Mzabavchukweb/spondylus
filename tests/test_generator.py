"""Testy jednostkowe generatora: python3 -m unittest discover -s tests"""
import pathlib
import re
import tempfile
import unittest
from unittest import mock

from generator import seo, szablony, tresc
from generator.budowanie import WYMAGANE_W_HTACCESS, sprawdz_kotwice, sprawdz_rezerwacje, sprawdz_znaczniki
from generator.konfiguracja import KALENDARZE_OSOB, PLACOWKI, USUNIETE


class Adresy(unittest.TestCase):
    def test_plik_na_adres(self):
        self.assertEqual(tresc.adres(pathlib.Path("index.html")), "/")
        self.assertEqual(tresc.adres(pathlib.Path("kadra.html")), "/kadra/")
        self.assertEqual(tresc.adres(pathlib.Path("podologia__diagnostyka.html")), "/podologia/diagnostyka/")

    def test_podglad_dodaje_prefiks_do_adresow_wewnetrznych(self):
        html = ('<head><meta name="robots" content="index, follow"></head><body><a href="/#opinie">x</a>'
                '<a href="https://spondylus-sklep.pl/">s</a><img src="/assets/img/a.webp" srcset="/assets/img/a.webp 1x, /assets/img/b.webp 2x"></body>')
        with mock.patch.object(tresc.USTAWIENIA, "podglad", "/spondylus"):
            wynik = tresc.na_podglad(html)
        self.assertIn('href="/spondylus/#opinie"', wynik)
        self.assertIn('href="https://spondylus-sklep.pl/"', wynik)
        self.assertIn('srcset="/spondylus/assets/img/a.webp 1x, /spondylus/assets/img/b.webp 2x"', wynik)
        self.assertIn('content="noindex, nofollow"', wynik)


class Typografia(unittest.TestCase):
    def test_twarda_spacja_po_jednoliterowym_slowie(self):
        self.assertEqual(tresc.twarde_spacje("<p>w Szczecinie i Koszalinie</p>"), "<p>w&nbsp;Szczecinie i&nbsp;Koszalinie</p>")

    def test_twarda_spacja_nie_w_tytule_i_atrybutach(self):
        html = '<title>O nas i my</title><a title="w domu">x</a>'
        self.assertEqual(tresc.twarde_spacje(html), html)

    def test_numer_infolinii_nie_lamie_sie(self):
        wynik = tresc.bez_lamania("<head></head><body><p>Zadzwoń 665 035 035, wew. 2</p></body>")
        self.assertIn("665 035 035", wynik)
        self.assertIn("wew. 2", wynik)


class Metadane(unittest.TestCase):
    def test_naglowek_strony_i_okruszki(self):
        with tempfile.TemporaryDirectory() as k:
            plik = pathlib.Path(k) / "x.html"
            plik.write_text("<!-- title: T -->\n<!-- desc: D -->\n<!-- okruszki: Oferta=/oferta/ > X -->\n\n<p>treść</p>\n", encoding="utf-8")
            m, body = tresc.wczytaj(plik)
        self.assertEqual((m["title"], m["desc"]), ("T", "D"))
        self.assertEqual(m["okruszki"], [("Strona główna", "/"), ("Oferta", "/oferta/"), ("X", None)])
        self.assertEqual(body.strip(), "<p>treść</p>")


class DaneStrukturalne(unittest.TestCase):
    def test_faq_tylko_z_pytan(self):
        body = ("<details><summary>Jak się zapisać?</summary><p>Online.</p></details>"
                "<details><summary>Ile trwa wizyta?</summary><p>30 minut.</p></details>"
                "<details><summary>§ 1 Regulamin</summary><p>Treść.</p></details>")
        ld = seo.faq_ld(body)
        self.assertEqual([q["name"] for q in ld["mainEntity"]], ["Jak się zapisać?", "Ile trwa wizyta?"])

    def test_placowka_ma_adres_i_godziny(self):
        ld = seo.placowka_ld("koszalin")
        self.assertEqual(ld["address"]["streetAddress"], PLACOWKI["koszalin"]["ulica"])
        self.assertEqual(ld["url"], "https://spondylus.pl/placowka-koszalin/")

    def test_rss_ze_strefa_polska(self):
        rss = seo.rss([("/x/", {"h1": "Zima", "desc": "d", "data": "2026-01-10T10:00:00"}),
                       ("/y/", {"h1": "Lato", "desc": "d", "data": "2026-07-10T10:00:00"})])
        self.assertIn("+0100", rss)
        self.assertIn("+0200", rss)


class PlikiSerwisu(unittest.TestCase):
    def test_htaccess_ma_regule_klienta_i_przekierowania(self):
        ht = seo.htaccess()
        for regula in WYMAGANE_W_HTACCESS:
            self.assertIn(regula, ht)
        self.assertIn("RewriteRule ^rejestracja/?$ /rejestracja-online/ [R=301,L]", ht)

    def test_pliki_starego_wordpressa_sa_usuniete_a_formularze_i_zdjecia_nie(self):
        def usuniety(adres):
            return any(re.fullmatch(wzor + "/?", adres) for wzor in USUNIETE)
        for adres in ["index.php", "index.php/blog/", "wp-cron.php", "wp-load.php", "wp-login.php", "xmlrpc.php", "wp-includes/version.php",
                      "wp-content/plugins/wtyczka/plik.php", "readme.html", "license.txt"]:
            self.assertTrue(usuniety(adres), adres)
        for adres in ["api/kontakt.php", "wozki-na-nfz/api/lead.php", "wp-content/uploads/2024/05/zdjecie.jpg", "wp-includes/js/jquery/jquery.min.js", "blog/"]:
            self.assertFalse(usuniety(adres), adres)

    def test_robots_wskazuje_mape(self):
        self.assertIn("Sitemap: https://spondylus.pl/sitemap.xml", seo.robots())


class Szablony(unittest.TestCase):
    def test_stopka_z_danych_placowki(self):
        li = szablony.placowka_w_stopce(PLACOWKI["szczecin-ul"])
        self.assertIn("pon. do pt. 8:00 do 19:00, wew. 2", li)
        self.assertIn('data-od="8" data-do="19"', li)

    def test_dane_dla_js_to_json(self):
        import json
        dane = json.loads(szablony.dane_dla_js())
        self.assertEqual(set(dane["placowki"]), set(PLACOWKI))

    def test_kazdy_kalendarz_osoby_ma_profil_i_placowke(self):
        osoby = szablony.osoby()
        self.assertEqual(set(osoby), set(KALENDARZE_OSOB))
        self.assertTrue(all(o["placowka"] in PLACOWKI and o["nazwa"] for o in osoby.values()))

    def test_przyciski_okna_bez_blokow_w_srodku(self):
        self.assertNotRegex(szablony.footer(), r"<button[^>]*>(?:(?!</button>).)*<div", "w <button> nie może być <div>")


class Kontrole(unittest.TestCase):
    def test_wykrywa_nieprzetworzone_znaczniki(self):
        self.assertEqual(sprawdz_znaczniki({"/a/": "<p>{{icon:x}}</p>", "/b/": "<p>ok</p>"}), ["/a/: {{icon:x}}"])

    def test_wykrywa_kotwice_bez_celu(self):
        wyniki = {"/": '<section id="programy"></section><a href="#programy">ok</a><a href="#brak">zła</a>',
                  "/a/": '<h2 id="podsumowanie">P</h2><a href="/#programy">ok</a><a href="/#opinie">zła</a><a href="/x/#y">inna budowa</a>'}
        self.assertEqual(sprawdz_kotwice(wyniki), ["/ -> #brak", "/a/ -> /#opinie"])

    def test_wykrywa_przycisk_zapisu_do_osoby_bez_kalendarza(self):
        wyniki = {"/kadra/": '<button data-person="tomasz-gnus">ok</button><button data-person="nowa-osoba">zła</button>'}
        self.assertEqual(sprawdz_rezerwacje(wyniki), ['/kadra/: data-person="nowa-osoba" bez kalendarza w KALENDARZE_OSOB'])


if __name__ == "__main__":
    unittest.main()
