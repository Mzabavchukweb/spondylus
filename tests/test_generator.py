"""Testy jednostkowe generatora: python3 -m unittest discover -s tests"""
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

from PIL import Image

from generator import budowanie, seo, szablony, tresc
from generator.budowanie import WYMAGANE_W_HTACCESS, sprawdz_kotwice, sprawdz_rezerwacje, sprawdz_znaczniki
from generator.konfiguracja import KALENDARZE_OSOB, PLACOWKI, SRC, USUNIETE


def setUpModule():
    # testy nie zależą od plików spoza repozytorium (pomiar treści jest w firma/system); własne testy pomiaru włączają go same
    global _pomiar
    _pomiar = mock.patch.object(szablony.USTAWIENIA, "pomiar_skutecznosci", False)
    _pomiar.start()


def tearDownModule():
    _pomiar.stop()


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

    BLOK = ("# BEGIN SPONDYLUS CRAWLER TRIAL 2026-12-22\n<If \"'%{REQUEST_URI}' =~ m#^/(?:robots[.]txt|index[.]html|(?:kadra|podologia/diagnostyka)(?:/(?:index[.]html)?)?)?#\">\n"
            "    SecRuleRemoveById 8800123\n</If>\n# END SPONDYLUS CRAWLER TRIAL\n")

    def z_blokiem(self, tresc):
        """Testy nie zależą od lokalnej kopii bloku hostingu: każdy dostaje własny plik."""
        katalog = tempfile.TemporaryDirectory()
        self.addCleanup(katalog.cleanup)
        plik = pathlib.Path(katalog.name) / "htaccess-hosting.conf"
        if tresc is not None:
            plik.write_text(tresc, encoding="utf-8")
        return mock.patch.object(budowanie, "BLOK_HOSTINGU", plik)

    def test_htaccess_zaczyna_sie_od_bloku_hostingu_bez_zmian(self):
        with self.z_blokiem(self.BLOK):
            ht = budowanie.htaccess_produkcji()
        self.assertTrue(ht.startswith(self.BLOK.strip("\n") + "\n\n"))
        self.assertEqual(ht.count(budowanie.POCZATEK_BLOKU), 1)
        for regula in WYMAGANE_W_HTACCESS:
            self.assertIn(regula, ht)

    def test_bez_bloku_albo_z_uszkodzonym_build_sie_nie_udaje(self):
        for tresc in (None, "# BEGIN SPONDYLUS CRAWLER TRIAL\nSecRuleRemoveById 1\n", "cokolwiek\n# END SPONDYLUS CRAWLER TRIAL"):
            with self.z_blokiem(tresc), mock.patch.dict("os.environ", {"KONTROLE_BEZ_BLOKU_HOSTINGU": ""}):
                with self.assertRaises(budowanie.BladBudowania):
                    budowanie.htaccess_produkcji()

    def test_kontrole_ci_bez_bloku_dostaja_pusty_blok(self):
        with self.z_blokiem(None), mock.patch.dict("os.environ", {"KONTROLE_BEZ_BLOKU_HOSTINGU": "1"}):
            ht = budowanie.htaccess_produkcji()
            self.assertEqual(budowanie.strony_poza_wyjatkami({"/nowa/": None}), [])
        self.assertTrue(ht.startswith(budowanie.POCZATEK_BLOKU))

    def test_nowa_strona_spoza_wyjatkow_hostingu_jest_wykrywana(self):
        with self.z_blokiem(self.BLOK):
            self.assertEqual(budowanie.strony_poza_wyjatkami({"/": None, "/kadra/": None, "/podologia/diagnostyka/": None}), [])
            self.assertEqual(budowanie.strony_poza_wyjatkami({"/kadra/": None, "/rehabilitacja-koszalin/": None}), ["/rehabilitacja-koszalin/"])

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


class Pomiar(unittest.TestCase):
    """Zgoda na statystyki: nic z Google w HTML przed zgodą, bez noscript, podgląd bez pomiaru."""
    M = {"title": "T", "desc": "D"}

    @staticmethod
    def dane_pomiaru(stopka):
        return json.loads(re.search(r'<script type="application/json" id="pomiar">(.*?)</script>', stopka).group(1))

    def test_head_bez_skryptow_google_i_noscript(self):
        html = szablony.head(self.M, "/wkladki-ortopedyczne/", [])
        for zakazane in ("googletagmanager", "gtag(", "dataLayer", "<noscript", "ns.html", "G-YJRR4EB0F8", "GTM-PB32PJXN"):
            self.assertNotIn(zakazane, html)

    def test_stopka_nie_laduje_google_tylko_podaje_konfiguracje(self):
        with mock.patch.object(szablony.USTAWIENIA, "podglad", ""):
            stopka = szablony.footer()
        self.assertNotIn("googletagmanager", stopka)
        self.assertNotIn("<noscript", stopka)
        self.assertEqual(self.dane_pomiaru(stopka), {"ga4": "G-YJRR4EB0F8", "wersja": 3, "dni": 180}, "jedno wdrożenie GA4, bez GTM")

    def test_bez_pomiaru_nie_czyta_plikow_spoza_repo(self):
        # regresja 21.12.2026: kontrole w CI padały, bo build sięgał po firma/system/skutecznosc
        with mock.patch.object(szablony.USTAWIENIA, "podglad", ""), \
             mock.patch.object(szablony.USTAWIENIA, "pomiar_skutecznosci", False), \
             mock.patch.object(szablony, "POMIAR_SKUTECZNOSCI", pathlib.Path("/nie/ma/takiego/katalogu")):
            self.assertEqual(szablony.skrypt_pomiaru_skutecznosci(), "")

    def test_produkcja_z_pomiarem_wymaga_skryptu(self):
        with mock.patch.object(szablony.USTAWIENIA, "podglad", ""), \
             mock.patch.object(szablony.USTAWIENIA, "pomiar_skutecznosci", True), \
             mock.patch.object(szablony, "POMIAR_SKUTECZNOSCI", pathlib.Path("/nie/ma/takiego/katalogu")):
            with self.assertRaises(FileNotFoundError):
                szablony.skrypt_pomiaru_skutecznosci()

    def test_podglad_bez_identyfikatora_ga4(self):
        with mock.patch.object(szablony.USTAWIENIA, "podglad", "/new"):
            stopka = szablony.footer()
        self.assertEqual(self.dane_pomiaru(stopka), {"wersja": 3, "dni": 180})
        self.assertNotIn("G-YJRR4EB0F8", stopka)

    def test_baner_bez_reklam_i_z_przyciskiem_w_stopce(self):
        stopka = szablony.footer()
        self.assertNotIn("statystyk odwiedzin i reklam", stopka)
        self.assertIn("bez reklam", stopka)
        self.assertIn("data-cookies-open", stopka)
        self.assertIn("data-cookies-nie", stopka)

    def test_main_js_zgoda(self):
        js = (pathlib.Path(__file__).resolve().parent.parent / "assets/js/main.js").read_text(encoding="utf-8")
        self.assertIn("'spondylus-consent-preview' : 'spondylus-consent'", js)
        self.assertIn("localStorage.removeItem('spondylus-cookies')", js)
        self.assertNotIn("localStorage.getItem('spondylus-cookies')", js)
        self.assertNotIn("ad_storage: 'granted'", js)
        self.assertNotIn("'granted', ad_", js)
        self.assertIn("cookie_update: false", js)
        self.assertNotIn("gtm.js", js)
        self.assertIn("location.reload()", js)
        self.assertIn("ga-disable-", js)
        self.assertRegex(js, r"_ga\(_\.\+\)\?")


class Film(unittest.TestCase):
    def test_film_w_karcie_wkladek_indywidualnych(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        strona = (root / "src/pages/wkladki-ortopedyczne.html").read_text(encoding="utf-8")
        karta = strona.split('id="wkladki-indywidualne"')[1].split('id="wkladki-seryjne"')[0]
        self.assertIn('src="/assets/video/wkladka-projekt-i-druk.mp4"', karta)
        self.assertIn('poster="/assets/video/wkladka-projekt-i-druk-poster.webp"', karta)
        self.assertRegex(karta, r"<video[^>]* controls[^>]*>")
        self.assertNotRegex(karta, r"<video[^>]* autoplay")
        self.assertNotIn("wyroby/wkladki-ortopedyczne.webp", karta)
        self.assertTrue((root / "assets/video/wkladka-projekt-i-druk.mp4").is_file())
        with Image.open(root / "assets/video/wkladka-projekt-i-druk-poster.webp") as plakat:  # plakat ma wymiary filmu (480×500)
            self.assertIn(f'width="{plakat.width}" height="{plakat.height}"', karta, "wymiary <video> jak plik: miejsce bez przesunięcia układu")

    def test_film_i_plakat_z_odciskiem_tresci(self):
        wynik = tresc.odciski_zasobow('<video src="/assets/video/wkladka-projekt-i-druk.mp4" poster="/assets/video/wkladka-projekt-i-druk-poster.webp">')
        self.assertRegex(wynik, r'src="/assets/video/wkladka-projekt-i-druk\.mp4\?v=[0-9a-f]{8}"')
        self.assertRegex(wynik, r'poster="/assets/video/wkladka-projekt-i-druk-poster\.webp\?v=[0-9a-f]{8}"')

    def test_podglad_prefiksuje_poster(self):
        with mock.patch.object(tresc.USTAWIENIA, "podglad", "/new"):
            wynik = tresc.na_podglad('<head></head><body><video src="/assets/video/a.mp4" poster="/assets/video/a.webp"></video></body>')
        self.assertIn('poster="/new/assets/video/a.webp"', wynik)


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


class Cennik(unittest.TestCase):
    def test_ceny_na_stronach_uslug_zgodne_z_cennikiem(self):
        # Pozycje cennika powtórzone na stronach usług (np. rehabilitacja) muszą być identyczne jak w cennik.html,
        # inaczej zmiana ceny w cenniku zostawi starą cenę na stronie usługi.
        pozycja = re.compile(r'<div class="cennik2__poz">.*?</div>', re.S)
        wzorzec = set(pozycja.findall((SRC / "cennik.html").read_text(encoding="utf-8")))
        self.assertTrue(wzorzec)
        for plik in SRC.glob("*.html"):
            if plik.name == "cennik.html":
                continue
            for poz in pozycja.findall(plik.read_text(encoding="utf-8")):
                self.assertIn(poz, wzorzec, f"{plik.name}: pozycja spoza cennika: {poz}")
