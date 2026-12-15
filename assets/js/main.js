/* Spondylus: zachowania interfejsu, bez zależności.
   Moduły: nagłówek, menu, okna modalne (szuflada, rejestracja), opinie, kadra, spis treści, formularz,
   panel dostępności, stopka, akordeony, godziny otwarcia, film z plakatem, zdarzenia kontaktu, zgoda na cookies. */
(() => {
  'use strict';

  const $ = (selektor, korzen = document) => korzen.querySelector(selektor);
  const $$ = (selektor, korzen = document) => [...korzen.querySelectorAll(selektor)];
  const html = document.documentElement;
  const ruchOgraniczony = () => matchMedia('(prefers-reduced-motion: reduce)').matches || html.classList.contains('a11y-still');
  const przewijanie = () => (ruchOgraniczony() ? 'auto' : 'smooth');
  const zdarzenieGA = (...args) => { if (typeof window.gtag === 'function') window.gtag(...args); };
  const celPomiaru = (nazwa) => { if (typeof window.skutecznoscCel === 'function') window.skutecznoscCel(nazwa); };  // anonimowy pomiar treści
  const TELEFON = '665 035 035';

  /* Nagłówek po przewinięciu: linia pod spodem i niższy pierwszy rząd. Niższy nagłówek przesuwa stronę o 12 px, a przeglądarka
     koryguje przewinięcie o tyle samo, więc przy jednym progu klasa przełączała się w kółko (drganie przy powrocie na górę).
     Dwa progi z odstępem większym niż ta zmiana: włączenie po 60 px, wyłączenie poniżej 20 px. */
  const header = $('#header');
  if (header) {
    let przewiniety = null;
    const naPrzewiniecie = () => {
      const teraz = przewiniety ? scrollY > 20 : scrollY > 60;
      if (teraz !== przewiniety) header.classList.toggle('is-scrolled', (przewiniety = teraz));
    };
    addEventListener('scroll', naPrzewiniecie, { passive: true });
    naPrzewiniecie();
  }

  /* Zakładki (strona główna: Oferta medyczna / Wyroby medyczne). Bez JS pasek zakładek jest ukryty i widać obie listy. */
  $$('[role="tablist"]').forEach((lista) => {
    const zakladki = $$('[role="tab"]', lista);
    const pokaz = (wybrana, fokus = false) => zakladki.forEach((zakladka) => {
      const aktywna = zakladka === wybrana;
      zakladka.setAttribute('aria-selected', String(aktywna));
      zakladka.tabIndex = aktywna ? 0 : -1;
      document.getElementById(zakladka.getAttribute('aria-controls')).hidden = !aktywna;
      if (aktywna && fokus) zakladka.focus();
    });
    zakladki.forEach((zakladka, i) => {
      zakladka.addEventListener('click', () => pokaz(zakladka));
      zakladka.addEventListener('keydown', (e) => {
        const ostatnia = zakladki.length - 1;
        const cel = { ArrowRight: i === ostatnia ? 0 : i + 1, ArrowLeft: i === 0 ? ostatnia : i - 1, Home: 0, End: ostatnia }[e.key];
        if (cel === undefined) return;
        e.preventDefault();
        pokaz(zakladki[cel], true);
      });
    });
    pokaz(zakladki.find((z) => z.getAttribute('aria-selected') === 'true') ?? zakladki[0]);
    lista.hidden = false;
  });

  /* Wygląd paneli menu: domyślnie kafle, ?menu=lista włącza listę w jednej kolumnie (zapamiętane w przeglądarce, ?menu=kafle wraca). */
  try {
    const wybor = new URLSearchParams(location.search).get('menu');
    if (wybor === 'lista' || wybor === 'kafle') localStorage.setItem('menu', wybor);
    if (localStorage.getItem('menu') === 'lista') html.dataset.menu = 'lista';
  } catch { /* bez dostępu do pamięci przeglądarki zostaje wygląd domyślny */ }

  /* Menu: rozwijane panele (Oferta medyczna, Wyroby medyczne, Dla pacjenta). Przycisk jest linkiem do strony zbiorczej,
     JS zamienia kliknięcie w rozwinięcie panelu. Panel zamyka się po wyborze pozycji, kliknięciu obok, Esc i wyjściu fokusem. */
  const megaPrzyciski = $$('[data-mega]');
  const zamknijMega = (oprocz) => megaPrzyciski.forEach((przycisk) => {
    if (przycisk === oprocz) return;
    przycisk.setAttribute('aria-expanded', 'false');
    document.getElementById(przycisk.dataset.mega)?.classList.remove('is-open');
  });
  megaPrzyciski.forEach((przycisk) => {
    const panel = document.getElementById(przycisk.dataset.mega);
    if (!panel) return;
    przycisk.addEventListener('click', (e) => {
      e.preventDefault();
      const otworz = !panel.classList.contains('is-open');
      zamknijMega(przycisk);
      panel.classList.toggle('is-open', otworz);
      przycisk.setAttribute('aria-expanded', String(otworz));
    });
    panel.addEventListener('click', (e) => { if (e.target.closest('a')) zamknijMega(); });
    przycisk.parentElement.addEventListener('focusout', (e) => {
      if (e.relatedTarget && !przycisk.parentElement.contains(e.relatedTarget)) zamknijMega();
    });
  });
  if (megaPrzyciski.length) {
    document.addEventListener('click', (e) => { if (!e.target.closest('.mega, [data-mega]')) zamknijMega(); });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      const otwarty = megaPrzyciski.find((p) => p.getAttribute('aria-expanded') === 'true');
      zamknijMega();
      otwarty?.focus();  // fokus wraca do przycisku, który otworzył panel
    });
  }

  /* Menu na telefonie (szuflada) */
  const szuflada = $('#drawer');
  let szufladaOtwartaPrzez = null;
  const ustawSzuflade = (otworz) => {
    if (!szuflada) return;
    szuflada.classList.toggle('is-open', otworz);
    szuflada.setAttribute('aria-hidden', String(!otworz));
    document.body.style.overflow = otworz ? 'hidden' : '';
    if (otworz) {
      szufladaOtwartaPrzez = document.activeElement;
      setTimeout(() => ($('[data-drawer-close].burger', szuflada) || $('a, button', szuflada))?.focus(), 50);
    } else if (szufladaOtwartaPrzez) {
      szufladaOtwartaPrzez.focus();
      szufladaOtwartaPrzez = null;
    }
  };
  $$('[data-drawer-open]').forEach((b) => b.addEventListener('click', () => ustawSzuflade(true)));
  $$('[data-drawer-close]').forEach((b) => b.addEventListener('click', () => ustawSzuflade(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && szuflada?.classList.contains('is-open')) ustawSzuflade(false);
  });

  /* WCAG 2.1.2 i 2.4.3: Tab nie wychodzi z otwartego okna modalnego (szuflada, rejestracja) */
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const okno = $$('.drawer.is-open [role="dialog"], .booking.is-open [role="dialog"]').pop();
    if (!okno) return;
    const elementy = $$('a[href], button:not([disabled]), iframe, input, select, textarea, [tabindex]:not([tabindex="-1"])', okno)
      .filter((el) => el.offsetParent !== null && !el.closest('[hidden]'));
    if (!elementy.length) return;
    const pierwszy = elementy[0];
    const ostatni = elementy[elementy.length - 1];
    if (e.shiftKey && document.activeElement === pierwszy) { e.preventDefault(); ostatni.focus(); }
    else if (!e.shiftKey && document.activeElement === ostatni) { e.preventDefault(); pierwszy.focus(); }
    else if (!okno.contains(document.activeElement)) { e.preventDefault(); pierwszy.focus(); }
  });

  /* Rejestracja online: kalendarze ProAssist placówek. Krok 1 placówka, krok 2 usługa albo specjalista, krok 3 kalendarz.
     Przycisk na profilu (data-person) otwiera od razu kalendarz tej osoby.
     Dane wstawia build (generator/szablony.py: dane_dla_js) z jednego źródła: generator/konfiguracja.py i metadane profili. */
  const rejestracja = $('#booking');
  if (rejestracja) {
    const dane = JSON.parse($('#dane-placowek')?.textContent || '{"placowki":{},"osoby":{}}');
    const WIDGET = 'https://system.proassist.pl/widget/';
    const PARAMETRY = '?layout=extended&embed=static';
    const PLACOWKI = dane.placowki;
    const KALENDARZE = {};
    Object.entries(PLACOWKI).forEach(([id, p]) => {
      KALENDARZE[`${id}-uslugi`] = { placowka: id, nazwa: `${p.nazwa}, usługi`, wew: p.wew, url: `${WIDGET}services/venue/view/${dane.firma}/${p.v}${PARAMETRY}` };
      KALENDARZE[`${id}-spec`] = { placowka: id, nazwa: `${p.nazwa}, specjaliści`, wew: p.wew, url: `${WIDGET}venue/view/${dane.firma}/${p.v}${PARAMETRY}` };
    });
    Object.entries(dane.osoby || {}).forEach(([id, o]) => {
      const p = PLACOWKI[o.placowka];
      KALENDARZE[`osoba:${id}`] = { placowka: o.placowka, nazwa: `${o.nazwa}, ${p.nazwa}`, wew: p.wew, osoba: true,
        url: `${WIDGET}specialist/view/specialist/${o.kalendarz}${PARAMETRY}` };
    });

    const pokazKrok = (n) => {
      $$('[data-step]', rejestracja).forEach((krok) => { krok.hidden = krok.dataset.step !== String(n); });
      $$('.booking__steps i', rejestracja).forEach((kropka, i) => kropka.classList.toggle('is-done', i < n));
    };
    const wybierz = (id) => {
      if (PLACOWKI[id]) {
        $('[data-rodzaj-tytul]', rejestracja).textContent = `${PLACOWKI[id].nazwa}: czego szukasz?`;
        $('[data-rodzaj="uslugi"]', rejestracja).dataset.place = `${id}-uslugi`;
        $('[data-rodzaj="spec"]', rejestracja).dataset.place = `${id}-spec`;
        pokazKrok(2);
        return;
      }
      const kalendarz = KALENDARZE[id];
      if (!kalendarz) return;
      const wstecz = $('[data-back-rodzaj]', rejestracja);
      wstecz.dataset.back = '2';
      wstecz.dataset.baza = kalendarz.placowka;
      const nazwa = $('[data-place-name]', rejestracja);
      const podpowiedz = kalendarz.osoba ? 'Wybierz wolny termin.'
        : `${id.endsWith('-spec') ? 'Wybierz specjalizację, specjalistę' : 'Wybierz usługę'} i wolny termin.`;
      nazwa.replaceChildren(Object.assign(document.createElement('b'), { textContent: kalendarz.nazwa }), `. ${podpowiedz}`);
      const ramka = $('[data-widget]', rejestracja);
      if (ramka.src !== kalendarz.url) ramka.src = kalendarz.url;
      $('[data-place-tel]', rejestracja).textContent = `${TELEFON}, ${kalendarz.wew}`;
      pokazKrok(3);
      zdarzenieGA('event', 'rezerwacja_kalendarz', { placowka: kalendarz.placowka, rodzaj: kalendarz.osoba ? 'specjalista' : id.endsWith('-spec') ? 'specjalizacja' : 'usluga' });
    };

    let otwartaPrzez = null;
    const otworz = (miejsce) => {
      otwartaPrzez = document.activeElement;
      ustawSzuflade(false);
      rejestracja.classList.add('is-open');
      rejestracja.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      zdarzenieGA('event', 'rezerwacja_otwarta', { start: !miejsce ? 'ogolny' : miejsce.startsWith('osoba:') ? 'specjalista' : 'placowka' });
      celPomiaru('rezerwacja');
      if (miejsce && (KALENDARZE[miejsce] || PLACOWKI[miejsce])) wybierz(miejsce); else pokazKrok(1);
      setTimeout(() => $('.booking__close', rejestracja)?.focus(), 50);
    };
    const zamknij = () => {
      rejestracja.classList.remove('is-open');
      rejestracja.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      otwartaPrzez?.focus();
    };

    document.addEventListener('click', (e) => {
      const przycisk = e.target.closest('[data-book], [data-person]');
      if (przycisk) { e.preventDefault(); otworz(przycisk.dataset.person ? `osoba:${przycisk.dataset.person}` : przycisk.dataset.book); }
      if (e.target.closest('[data-book-close]')) zamknij();
      const miejsce = e.target.closest('[data-place]');
      if (miejsce) wybierz(miejsce.dataset.place);
      const wstecz = e.target.closest('[data-back]');
      if (wstecz) {
        if (wstecz.dataset.baza && wstecz.dataset.back === '2') wybierz(wstecz.dataset.baza);
        else pokazKrok(Number(wstecz.dataset.back));
      }
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && rejestracja.classList.contains('is-open')) zamknij(); });
  }

  /* Opinie Google: karuzela, przeciąganie myszą i „Czytaj więcej” */
  const tor = $('#ti-tor');
  if (tor) {
    $$('[data-ti]').forEach((przycisk) => przycisk.addEventListener('click', () => {
      const karta = $('.ti-karta', tor);
      const krok = karta ? karta.getBoundingClientRect().width + 16 : 300;
      const kierunek = Number(przycisk.dataset.ti);
      const max = tor.scrollWidth - tor.clientWidth - 2;
      if (kierunek > 0 && tor.scrollLeft >= max) tor.scrollTo({ left: 0, behavior: przewijanie() });
      else if (kierunek < 0 && tor.scrollLeft <= 2) tor.scrollTo({ left: max + 2, behavior: przewijanie() });
      else tor.scrollBy({ left: krok * kierunek, behavior: przewijanie() });
    }));

    let przeciaganie = null;
    tor.addEventListener('pointerdown', (e) => {
      if (e.pointerType !== 'mouse' || e.target.closest('button')) return;
      przeciaganie = { x: e.clientX, przesuniecie: tor.scrollLeft };
    });
    addEventListener('pointermove', (e) => {
      if (!przeciaganie) return;
      const dx = e.clientX - przeciaganie.x;
      if (Math.abs(dx) > 4) tor.classList.add('is-drag');
      tor.scrollLeft = przeciaganie.przesuniecie - dx;
    });
    addEventListener('pointerup', () => {
      if (!przeciaganie) return;
      przeciaganie = null;
      tor.classList.remove('is-drag');
    });

    $$('.ti-karta', tor).forEach((karta) => {
      const tekst = $('.ti-tekst', karta);
      const wiecej = $('.ti-wiecej', karta);
      if (!tekst || !wiecej) return;
      if (tekst.scrollHeight <= tekst.clientHeight + 2) { wiecej.hidden = true; return; }
      wiecej.addEventListener('click', () => {
        const otwarta = karta.classList.toggle('is-open');
        wiecej.setAttribute('aria-expanded', String(otwarta));
        wiecej.textContent = otwarta ? 'Zwiń' : 'Czytaj więcej';
      });
    });
  }

  /* Kadra: filtry specjalizacji; /kadra/#lekarze od razu pokazuje lekarzy */
  const filtry = $$('[data-filter]');
  filtry.forEach((filtr) => filtr.addEventListener('click', () => {
    filtry.forEach((f) => f.setAttribute('aria-pressed', String(f === filtr)));
    const grupa = filtr.dataset.filter;
    $$('[data-group]').forEach((osoba) => { osoba.hidden = !(grupa === 'wszyscy' || osoba.dataset.group.split(' ').includes(grupa)); });
  }));
  if (location.hash === '#lekarze') filtry.find((f) => f.dataset.filter === 'lekarz')?.click();

  /* Spis treści podstrony: zaznaczona bieżąca sekcja */
  const spis = $$('.toc a[href^="#"]');
  if (spis.length && 'IntersectionObserver' in window) {
    const obserwator = new IntersectionObserver((wpisy) => wpisy.forEach((wpis) => {
      if (!wpis.isIntersecting) return;
      spis.forEach((a) => a.classList.toggle('is-active', a.getAttribute('href') === `#${wpis.target.id}`));
    }), { rootMargin: '-30% 0px -60% 0px' });
    spis.forEach((a) => { const sekcja = $(a.getAttribute('href')); if (sekcja) obserwator.observe(sekcja); });
  }

  /* Formularz kontaktowy: wysyłka do /api/kontakt.php bez przeładowania strony (bez JS formularz działa zwykłym POST) */
  $$('form[data-kontakt]').forEach((formularz) => formularz.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!formularz.reportValidity()) return;
    const blad = $('.form__blad', formularz);
    const wyslij = $('button[type=submit]', formularz);
    if (document.body.dataset.podglad) {
      blad.textContent = 'To podgląd strony: formularz zadziała po wdrożeniu na spondylus.pl.';
      blad.hidden = false;
      return;
    }
    wyslij.disabled = true;
    blad.hidden = true;
    try {
      const odpowiedz = await fetch(formularz.action, { method: 'POST', body: new FormData(formularz), headers: { Accept: 'application/json' } });
      const wynik = await odpowiedz.json();
      if (!odpowiedz.ok || !wynik.ok) throw new Error(wynik.blad || 'błąd wysyłki');
      formularz.classList.add('is-sent');
      formularz.reset();
      zdarzenieGA('event', 'generate_lead', { form: 'kontakt' });
      celPomiaru('formularz');
    } catch {
      blad.textContent = `Nie udało się wysłać wiadomości. Zadzwoń: ${TELEFON} albo napisz na doktor@spondylus.pl.`;
      blad.hidden = false;
    } finally {
      wyslij.disabled = false;
    }
  }));

  /* Panel dostępności (WCAG): wielkość tekstu, kontrast, linki, odstępy, czytelna czcionka, animacje, kursor */
  const A11Y_KLUCZ = 'spondylus-a11y';
  const A11Y_OPCJE = ['contrast', 'links', 'spacing', 'font', 'still', 'cursor'];
  const czytajA11y = () => { try { return JSON.parse(localStorage.getItem(A11Y_KLUCZ)) || {}; } catch { return {}; } };
  const zapiszA11y = (stan) => { try { localStorage.setItem(A11Y_KLUCZ, JSON.stringify(stan)); } catch { /* tryb prywatny */ } };
  const zastosujA11y = (stan) => {
    html.classList.remove('a11y-txt-1', 'a11y-txt-2');
    if (stan.size) html.classList.add(`a11y-txt-${stan.size}`);
    A11Y_OPCJE.forEach((opcja) => html.classList.toggle(`a11y-${opcja}`, Boolean(stan[opcja])));
    $$('[data-a11y-size]').forEach((b) => b.setAttribute('aria-pressed', String(String(stan.size || 0) === b.dataset.a11ySize)));
    $$('[data-a11y]').forEach((b) => b.setAttribute('aria-pressed', String(Boolean(stan[b.dataset.a11y]))));
  };
  let a11y = czytajA11y();
  zastosujA11y(a11y);
  const zmienA11y = (zmiana) => { a11y = zmiana(a11y); zastosujA11y(a11y); zapiszA11y(a11y); };
  $$('[data-a11y-size]').forEach((b) => b.addEventListener('click', () => zmienA11y((s) => ({ ...s, size: Number(b.dataset.a11ySize) }))));

  const a11yPrzyciski = $$('[data-a11y-open]');
  const a11yPanel = $('#a11y-panel');
  if (a11yPrzyciski.length && a11yPanel) {
    let otwartyPrzez = a11yPrzyciski[0];
    const widocznyPrzycisk = () => a11yPrzyciski.find((b) => b.offsetParent !== null) || a11yPrzyciski[0];
    const ustawPanel = (otworz) => {
      if (otworz && header) {  // panel pod nagłówkiem, przy przycisku, którym go otwarto
        const dol = Math.max(header.getBoundingClientRect().bottom, otwartyPrzez.getBoundingClientRect().bottom);
        a11yPanel.style.top = `${dol + 10}px`;
      }
      a11yPanel.classList.toggle('is-open', otworz);
      a11yPrzyciski.forEach((b) => b.setAttribute('aria-expanded', String(otworz && b === otwartyPrzez)));
      if (otworz) setTimeout(() => $('[data-a11y-size]', a11yPanel)?.focus(), 60);
    };
    const zamknijPanel = () => { ustawPanel(false); widocznyPrzycisk().focus(); };
    a11yPrzyciski.forEach((b) => b.addEventListener('click', () => { otwartyPrzez = b; ustawPanel(!a11yPanel.classList.contains('is-open')); }));
    $('[data-a11y-close]', a11yPanel)?.addEventListener('click', zamknijPanel);
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && a11yPanel.classList.contains('is-open')) zamknijPanel(); });
    document.addEventListener('click', (e) => { if (!e.target.closest('#a11y-panel, [data-a11y-open]')) ustawPanel(false); });
    $$('[data-a11y]', a11yPanel).forEach((b) => b.addEventListener('click', () => zmienA11y((s) => ({ ...s, [b.dataset.a11y]: !s[b.dataset.a11y] }))));
    $('[data-a11y-reset]', a11yPanel)?.addEventListener('click', () => zmienA11y(() => ({})));
  }

  /* Stopka: na telefonie sekcje zwinięte, na szerszym ekranie zawsze rozwinięte */
  const sekcjeStopki = $$('.f-sekcja');
  if (sekcjeStopki.length) {
    const telefon = matchMedia('(max-width: 760px)');
    const ustawSekcje = () => sekcjeStopki.forEach((d) => { d.open = !telefon.matches; });
    ustawSekcje();
    telefon.addEventListener('change', ustawSekcje);
    sekcjeStopki.forEach((d) => $('summary', d)?.addEventListener('click', (e) => { if (!telefon.matches) e.preventDefault(); }));
  }

  /* Akordeony: płynne otwieranie i zamykanie (bez animacji przy ograniczonym ruchu) */
  const ANIMACJA = 'cubic-bezier(.22,.8,.24,1)';
  $$('details.acc').forEach((akordeon) => {
    const tytul = $('summary', akordeon);
    const tresc = $('.acc__body', akordeon);
    if (!tytul || !tresc) return;
    tytul.addEventListener('click', (e) => {
      if (ruchOgraniczony()) return;
      e.preventDefault();
      const wyczysc = () => { tresc.style.cssText = ''; };
      if (akordeon.open) {
        tresc.style.height = `${tresc.scrollHeight}px`;
        requestAnimationFrame(() => { tresc.style.transition = `height .35s ${ANIMACJA}`; tresc.style.height = '0px'; });
        tresc.addEventListener('transitionend', () => { akordeon.open = false; wyczysc(); }, { once: true });
      } else {
        akordeon.open = true;
        const wysokosc = tresc.scrollHeight;
        tresc.style.height = '0px';
        requestAnimationFrame(() => { tresc.style.transition = `height .4s ${ANIMACJA}`; tresc.style.height = `${wysokosc}px`; });
        tresc.addEventListener('transitionend', wyczysc, { once: true });
      }
    });
  });

  /* Placówki: „Otwarte teraz” liczone z godzin otwarcia, w czasie polskim */
  const statusy = $$('.otwarte[data-od]');
  if (statusy.length) {
    const DNI = ['w niedzielę', 'w poniedziałek', 'we wtorek', 'w środę', 'w czwartek', 'w piątek', 'w sobotę'];
    const SKROTY = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
    const format = new Intl.DateTimeFormat('pl-PL', { timeZone: 'Europe/Warsaw', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' });
    const terazWPolsce = () => {
      const czesci = Object.fromEntries(format.formatToParts(new Date()).map((c) => [c.type, c.value]));
      return { dzien: SKROTY.indexOf(czesci.weekday), minuta: Number(czesci.hour) * 60 + Number(czesci.minute) };
    };
    const odswiez = () => {
      const { dzien, minuta } = terazWPolsce();
      statusy.forEach((el) => {
        const [pierwszyDzien, ostatniDzien] = el.dataset.dni.split('-').map(Number);
        const od = Number(el.dataset.od);
        const doGodziny = Number(el.dataset.do);
        const czynne = (d) => d >= pierwszyDzien && d <= ostatniDzien;
        const otwarte = czynne(dzien) && minuta >= od * 60 && minuta < doGodziny * 60;
        let tekst;
        if (otwarte) tekst = `Otwarte teraz, do ${doGodziny}:00`;
        else if (czynne(dzien) && minuta < od * 60) tekst = `Zamknięte, otwieramy dziś o ${od}:00`;
        else {
          let za = 1;
          while (!czynne((dzien + za) % 7)) za += 1;
          tekst = `Zamknięte, otwieramy ${za === 1 ? 'jutro' : DNI[(dzien + za) % 7]} o ${od}:00`;
        }
        el.textContent = tekst;
        el.classList.toggle('is-otwarte', otwarte);
        el.hidden = false;
      });
    };
    odswiez();
    setInterval(odswiez, 60000);
  }

  /* Film z plakatem i preload="none" (karta wkładek indywidualnych): Chrome nie startuje go kliknięciem w plakat, dopóki nic
     nie wczytał (działa tylko mały przycisk na pasku). Po domyślnej obsłudze kliknięcia sprawdzamy, czy film nadal stoi:
     przeglądarki, które startują same, nie dostają drugiego przełączenia. Po wczytaniu kliknięcia obsługuje już przeglądarka. */
  $$('video[controls][preload="none"]').forEach((film) => film.addEventListener('click', () => {
    if (film.readyState) return;
    setTimeout(() => { if (film.paused && !film.readyState) film.play().catch(() => {}); });
  }));

  /* Kliknięcia telefonu i e-maila jako zdarzenia statystyk (tylko gdy pomiar działa po zgodzie). Bez numeru, adresu
     i treści: wyłącznie miejsce na stronie. Formularz wysyła wyżej samo generate_lead, bez pól formularza. */
  document.addEventListener('click', (e) => {
    const link = e.target.closest('a[href^="tel:"], a[href^="mailto:"]');
    if (!link) return;
    const miejsce = link.closest('.topbar, header, footer, #booking, .drawer, .tel-btn, main');
    const nazwa = !miejsce ? 'inne' : miejsce.id === 'booking' ? 'rejestracja' : miejsce.classList.contains('drawer') ? 'menu'
      : miejsce.classList.contains('tel-btn') ? 'przycisk' : miejsce.classList.contains('topbar') ? 'pasek' : miejsce.tagName.toLowerCase();
    zdarzenieGA('event', link.href.startsWith('tel:') ? 'click_tel' : 'click_mail', { miejsce: nazwa });
  }, true);

  /* Zgoda na statystyki (polityka prywatności, punkt 4). Przed zgodą, po odmowie, po cofnięciu i bez JS nic nie łączy się
     z Google: gtag.js ładujemy dopiero tutaj. Reklamy zawsze wyłączone (ad_* denied).
     Zapis: localStorage „spondylus-consent” = {v, wybor, zapisano, wygasa}; ważny 180 dni od decyzji, odczyt go nie przedłuża.
     Podgląd (/new, build --podglad): osobny klucz „spondylus-consent-preview”, bez pomiaru i bez ruszania cookies produkcji. */
  const baner = $('#cookies');
  if (baner) {
    const podglad = Boolean(document.body.dataset.podglad) || /^\/new(\/|$)/.test(location.pathname);
    const pomiar = JSON.parse($('#pomiar').textContent);  // {wersja, dni, ga4}; w podglądzie bez ga4 (generator/szablony.py)
    const KLUCZ = podglad ? 'spondylus-consent-preview' : 'spondylus-consent';
    const { wersja: WERSJA_ZGODY, dni: DNI } = pomiar;
    let uruchomiony = false;

    const czytajZgode = () => {
      try {
        const z = JSON.parse(localStorage.getItem(KLUCZ));
        const teraz = Date.now();
        if (z && z.v === WERSJA_ZGODY && ['statystyki', 'niezbedne'].includes(z.wybor)
          && Date.parse(z.zapisano) <= teraz && Date.parse(z.wygasa) > teraz) return z;
      } catch { /* brak dostępu albo uszkodzony zapis = brak decyzji */ }
      return null;
    };
    const zapiszZgode = (wybor) => {
      const teraz = new Date();
      const z = { v: WERSJA_ZGODY, wybor, zapisano: teraz.toISOString(), wygasa: new Date(teraz.getTime() + DNI * 864e5).toISOString() };
      try { localStorage.setItem(KLUCZ, JSON.stringify(z)); } catch { /* tryb prywatny: wybór działa do końca wizyty */ }
      return z;
    };

    /* _ga, _ga_* (i starsze _gid, _gat*) na własnej domenie i domenach nadrzędnych, ścieżka / i ścieżki bieżącego adresu.
       Cookies niezbędnych i cudzych domen nie dotykamy. */
    const usunCookiesPomiaru = () => {
      const nazwy = document.cookie.split(';').map((c) => c.split('=')[0].trim()).filter((n) => /^(_ga(_.+)?|_gid|_gat(_.+)?)$/.test(n));
      if (!nazwy.length) return;
      const czesci = location.hostname.split('.');
      const domeny = [''];
      for (let i = 0; i < czesci.length - 1; i += 1) { const d = czesci.slice(i).join('.'); domeny.push(`; domain=${d}`, `; domain=.${d}`); }
      const sciezki = ['/'];
      location.pathname.split('/').filter(Boolean).reduce((p, s) => { sciezki.push(`${p}/${s}`, `${p}/${s}/`); return `${p}/${s}`; }, '');
      nazwy.forEach((n) => domeny.forEach((d) => sciezki.forEach((s) => {
        document.cookie = `${n}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; max-age=0; path=${s}${d}`;
      })));
    };

    const uruchomPomiar = (zgoda) => {
      if (podglad || uruchomiony || !pomiar.ga4) return;
      uruchomiony = true;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function gtag() { window.dataLayer.push(arguments); };  // gtag wymaga obiektu arguments
      window.gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
      window.gtag('set', 'ads_data_redaction', true);
      window.gtag('js', new Date());
      // jedno wdrożenie GA4 = jeden page_view. Cookies _ga i _ga_* wygasają razem ze zgodą (najpóźniej 180 dni od decyzji):
      // GA przepisuje _ga_* przy każdej wizycie, więc stałe cookie_expires przedłużałoby je o kolejne 180 dni.
      window.gtag('config', pomiar.ga4, { cookie_expires: Math.round((Date.parse(zgoda.wygasa) - Date.now()) / 1000), cookie_update: false,
        allow_google_signals: false, allow_ad_personalization_signals: false });
      const skrypt = document.createElement('script');
      skrypt.async = true;
      skrypt.src = `https://www.googletagmanager.com/gtag/js?id=${pomiar.ga4}`;
      document.head.append(skrypt);
    };
    /* Cofnięcie: GA nie tworzy już zdarzeń, a te, które czekają w paczce GA4 (np. odsłona tej strony, wysyłana z kilkusekundowym
       opóźnieniem), nie wychodzą przy odświeżeniu: do końca życia tej strony odcinamy fetch i sendBeacon do Google Analytics. */
    const zatrzymajPomiar = () => {
      window[`ga-disable-${pomiar.ga4}`] = true;
      window.gtag = undefined;  // zdarzenieGA przestaje cokolwiek wysyłać
      const doAnalityki = (adres) => /(^|\.)(google-analytics\.com|analytics\.google\.com)\//.test(String(adres?.url ?? adres).replace(/^https?:\/\//, ''));
      const fetchStrony = window.fetch;
      window.fetch = (zasob, opcje) => (doAnalityki(zasob) ? Promise.resolve(new Response(null, { status: 204 })) : fetchStrony(zasob, opcje));
      const beaconStrony = navigator.sendBeacon.bind(navigator);
      navigator.sendBeacon = (adres, dane) => doAnalityki(adres) || beaconStrony(adres, dane);
    };

    const stan = $('[data-cookies-stan]', baner);
    const pokaz = (widoczny, zFokusem = false) => {
      const z = czytajZgode();
      if (stan) {
        stan.hidden = !z;
        if (z) stan.textContent = `Obecny wybór: ${z.wybor === 'statystyki' ? 'statystyki włączone' : 'tylko niezbędne'}, `
          + `ważny do ${new Date(z.wygasa).toLocaleDateString('pl-PL')}.`;
      }
      baner.hidden = !widoczny;
      if (widoczny && zFokusem) $('[data-cookies-tak]', baner)?.focus();
    };

    window.spondylusZgodaStatystyki = () => !podglad && czytajZgode()?.wybor === 'statystyki';
    const poczatkowa = czytajZgode();
    if (!podglad) {
      try { localStorage.removeItem('spondylus-cookies'); } catch { /* stary zapis „tak/nie” nie jest ważną zgodą */ }
      if (poczatkowa?.wybor !== 'statystyki') usunCookiesPomiaru();  // np. pozostałości po starej wersji strony
    }
    if (poczatkowa?.wybor === 'statystyki') uruchomPomiar(poczatkowa);
    if (!poczatkowa) pokaz(true);

    $('[data-cookies-tak]', baner)?.addEventListener('click', () => {
      const zgoda = zapiszZgode('statystyki');
      pokaz(false);
      uruchomPomiar(zgoda);
      document.dispatchEvent(new Event('spondylus:zgoda'));
    });
    $('[data-cookies-nie]', baner)?.addEventListener('click', () => {
      const bylaZgoda = uruchomiony || czytajZgode()?.wybor === 'statystyki';
      zapiszZgode('niezbedne');
      if (bylaZgoda && !podglad) {  // cofnięcie: stop, czyszczenie, odświeżenie bez załadowanych skryptów Google
        zatrzymajPomiar();
        usunCookiesPomiaru();
        location.reload();
        return;
      }
      pokaz(false);
    });
    $$('[data-cookies-open]').forEach((b) => b.addEventListener('click', () => pokaz(true, true)));
  }
})();
