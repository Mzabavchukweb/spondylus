/* Spondylus: zachowania interfejsu bez zależności. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ruchOgr = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Nagłówek: linia pod spodem po przewinięciu */
  const header = $('#header');
  const onScroll = () => header && header.classList.toggle('is-scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* Menu: rozwijane panele (Oferta medyczna, Wyroby medyczne, Dla pacjenta) */
  const megaBtns = document.querySelectorAll('[data-mega]');
  if (megaBtns.length) {
    const zamknij = (oprocz) => megaBtns.forEach((b) => { if (b === oprocz) return; b.setAttribute('aria-expanded', 'false'); const p = document.getElementById(b.dataset.mega); if (p) p.classList.remove('is-open'); });
    megaBtns.forEach((b) => b.addEventListener('click', () => {
      const p = document.getElementById(b.dataset.mega); const o = !p.classList.contains('is-open');
      zamknij(b); p.classList.toggle('is-open', o); b.setAttribute('aria-expanded', String(o));
    }));
    document.addEventListener('click', (e) => { if (!e.target.closest('.mega, [data-mega]')) zamknij(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') zamknij(); });
  }

  /* Menu mobilne */
  const drawer = $('#drawer');
  let drawerOd = null;
  const drawerSet = (o) => {
    drawer.classList.toggle('is-open', o); drawer.setAttribute('aria-hidden', String(!o)); document.body.style.overflow = o ? 'hidden' : '';
    if (o) { drawerOd = document.activeElement; setTimeout(() => { const z = $('[data-drawer-close].burger', drawer) || $('a, button', drawer); z && z.focus(); }, 50); }
    else if (drawerOd) { drawerOd.focus(); drawerOd = null; }
  };
  $$('[data-drawer-open]').forEach(b => b.addEventListener('click', () => drawerSet(true)));
  $$('[data-drawer-close]').forEach(b => b.addEventListener('click', () => drawerSet(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && drawer.classList.contains('is-open')) drawerSet(false); });

  /* WCAG 2.1.2 / 2.4.3: Tab nie wychodzi z otwartego okna modalnego (menu na telefonie, rejestracja) */
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const okno = [...document.querySelectorAll('.drawer.is-open [role="dialog"], .booking.is-open [role="dialog"]')].pop();
    if (!okno) return;
    const el = [...okno.querySelectorAll('a[href], button:not([disabled]), iframe, input, select, textarea, [tabindex]:not([tabindex="-1"])')]
      .filter(x => x.offsetParent !== null && !x.closest('[hidden]'));
    if (!el.length) return;
    const [pierwszy, ostatni] = [el[0], el[el.length - 1]];
    if (e.shiftKey && document.activeElement === pierwszy) { e.preventDefault(); ostatni.focus(); }
    else if (!e.shiftKey && document.activeElement === ostatni) { e.preventDefault(); pierwszy.focus(); }
    else if (!okno.contains(document.activeElement)) { e.preventDefault(); pierwszy.focus(); }
  });

  /* Rejestracja online: prawdziwe kalendarze ProAssist dla każdej placówki */
  // Rejestracja jak w Koszalinie we wszystkich placówkach: najpierw wybór „usługa” albo „specjalista” (ustalenia z klientem, 12.2026)
  const W = 'https://system.proassist.pl/widget/', F = 'ps-c618-rtj24', E = '?layout=extended&embed=static';
  const BAZY = {
    'szczecin-jp': { nazwa: 'Szczecin, al. Jana Pawła II 36', wew: 'wew. 1', v: 'ps-v1212-y3d5s' },
    'szczecin-ul': { nazwa: 'Szczecin Pogodno, ul. Unii Lubelskiej 2B', wew: 'wew. 2', v: 'ps-v2043-5gi56' },
    'koszalin': { nazwa: 'Koszalin, ul. Jana Pawła II 21', wew: 'wew. 4', v: 'ps-v1322-4ojyp' },
  };
  const PLACOWKI = {};
  Object.entries(BAZY).forEach(([id, b]) => {
    PLACOWKI[id + '-uslugi'] = { baza: id, nazwa: b.nazwa + ', usługi', wew: b.wew, url: `${W}services/venue/view/${F}/${b.v}${E}` };
    PLACOWKI[id + '-spec'] = { baza: id, nazwa: b.nazwa + ', specjaliści', wew: b.wew, url: `${W}venue/view/${F}/${b.v}${E}` };
  });
  const booking = $('#booking');
  if (booking) {
    const krok = (n) => {
      $$('[data-step]', booking).forEach(s => { s.hidden = s.dataset.step !== String(n); });
      $$('.booking__steps i', booking).forEach((i, k) => i.classList.toggle('is-done', k < n));
    };
    let poprzedni;
    const otworz = (miejsce) => {
      poprzedni = document.activeElement;
      drawerSet(false);
      booking.classList.add('is-open'); booking.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden';
      if (miejsce && (PLACOWKI[miejsce] || BAZY[miejsce])) wybierz(miejsce); else krok(1);
      setTimeout(() => $('.booking__close', booking).focus(), 50);
    };
    const zamknij = () => { booking.classList.remove('is-open'); booking.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; poprzedni && poprzedni.focus(); };
    const wybierz = (id) => {
      if (BAZY[id]) {
        $('[data-rodzaj-tytul]', booking).textContent = `${BAZY[id].nazwa}: czego szukasz?`;
        $('[data-rodzaj="uslugi"]', booking).dataset.place = id + '-uslugi';
        $('[data-rodzaj="spec"]', booking).dataset.place = id + '-spec';
        return krok(2);
      }
      const p = PLACOWKI[id];
      $('[data-back-rodzaj]', booking).dataset.back = '2'; $('[data-back-rodzaj]', booking).dataset.baza = p.baza;
      $('[data-place-name]', booking).innerHTML = `<b>${p.nazwa}</b>. ${id.endsWith('-spec') ? 'Wybierz specjalizację, specjalistę' : 'Wybierz usługę'} i wolny termin.`;
      const f = $('[data-widget]', booking); if (f.src !== p.url) f.src = p.url;
      const tel = $('[data-place-tel]', booking); tel.textContent = `665 035 035, ${p.wew}`;
      krok(3);
    };
    document.addEventListener('click', (e) => {
      const b = e.target.closest('[data-book]'); if (b) { e.preventDefault(); otworz(b.dataset.book); }
      if (e.target.closest('[data-book-close]')) zamknij();
      const pl = e.target.closest('[data-place]'); if (pl) wybierz(pl.dataset.place);
      const back = e.target.closest('[data-back]'); if (back) { if (back.dataset.baza && back.dataset.back === '2') wybierz(back.dataset.baza); else krok(Number(back.dataset.back)); }
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && booking.classList.contains('is-open')) zamknij(); });
  }

  /* Kręgi w hero: po wejściu na stronę przesunięte warstwy układają się w jedną oś */
  const kregi = $('#kregi');
  if (kregi) {
    const wyrownaj = () => setTimeout(() => kregi.classList.remove('is-start'), 250);
    const img = $('img', kregi);
    if (img.complete) wyrownaj(); else img.addEventListener('load', wyrownaj, { once: true });
  }

  /* Opinie Google: karuzela i „Czytaj więcej” */
  const tiTor = $('#ti-tor');
  if (tiTor) {
    $$('[data-ti]').forEach(b => b.addEventListener('click', () => {
      const k = $('.ti-karta', tiTor); const krok = k ? k.getBoundingClientRect().width + 16 : 300;
      const kier = Number(b.dataset.ti), max = tiTor.scrollWidth - tiTor.clientWidth - 2;
      const zachowanie = ruchOgr ? 'auto' : 'smooth';
      if (kier > 0 && tiTor.scrollLeft >= max) tiTor.scrollTo({ left: 0, behavior: zachowanie });
      else if (kier < 0 && tiTor.scrollLeft <= 2) tiTor.scrollTo({ left: max + 2, behavior: zachowanie });
      else tiTor.scrollBy({ left: krok * kier, behavior: zachowanie });
    }));
    /* przeciąganie myszką na komputerze */
    let start = null;
    tiTor.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' || e.target.closest('button')) return; start = { x: e.clientX, l: tiTor.scrollLeft, ruch: false }; });
    addEventListener('pointermove', (e) => { if (!start) return; const dx = e.clientX - start.x; if (Math.abs(dx) > 4) { start.ruch = true; tiTor.classList.add('is-drag'); } tiTor.scrollLeft = start.l - dx; });
    addEventListener('pointerup', () => { if (!start) return; start = null; tiTor.classList.remove('is-drag'); });
    $$('.ti-karta', tiTor).forEach(k => {
      const t = $('.ti-tekst', k), btn = $('.ti-wiecej', k);
      if (t.scrollHeight <= t.clientHeight + 2) { btn.hidden = true; return; }
      btn.addEventListener('click', () => { const o = k.classList.toggle('is-open'); btn.setAttribute('aria-expanded', String(o)); btn.textContent = o ? 'Zwiń' : 'Czytaj więcej'; });
    });
  }

  /* Kadra: przewijanie rzędu */
  $$('[data-row]').forEach(nav => {
    const row = $(nav.dataset.row);
    $$('button', nav).forEach(b => b.addEventListener('click', () => row.scrollBy({ left: (b.dataset.dir === 'next' ? 1 : -1) * row.clientWidth * .8, behavior: ruchOgr ? 'auto' : 'smooth' })));
  });

  /* Kadra: filtry */
  const filtry = $$('[data-filter]');
  filtry.forEach(f => f.addEventListener('click', () => {
    filtry.forEach(x => x.setAttribute('aria-pressed', String(x === f)));
    const k = f.dataset.filter;
    $$('[data-group]').forEach(p => { p.hidden = !(k === 'wszyscy' || p.dataset.group.split(' ').includes(k)); });
  }));
  /* /kadra/#lekarze (menu „Konsultacje lekarskie”) od razu pokazuje lekarzy */
  if (location.hash === '#lekarze') { const l = filtry.find(f => f.dataset.filter === 'lekarz'); l && l.click(); }

  /* Spis treści podstrony: aktywna sekcja */
  const toc = $$('.toc a[href^="#"]');
  if (toc.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((ents) => ents.forEach(en => {
      if (en.isIntersecting) toc.forEach(a => a.classList.toggle('is-active', a.getAttribute('href') === '#' + en.target.id));
    }), { rootMargin: '-30% 0px -60% 0px' });
    toc.forEach(a => { const s = $(a.getAttribute('href')); s && io.observe(s); });
  }

  /* Formularz kontaktowy: wysyłka do /api/kontakt.php, komunikat bez przeładowania strony */
  $$('form[data-kontakt]').forEach(f => f.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!f.reportValidity()) return;
    if (document.body.dataset.podglad) { const b = $('.form__blad', f); b.textContent = 'To podgląd strony: formularz zadziała po wdrożeniu na spondylus.pl.'; b.hidden = false; return; }
    const btn = $('button[type=submit]', f), blad = $('.form__blad', f);
    btn.disabled = true; blad.hidden = true;
    try {
      const r = await fetch(f.action, { method: 'POST', body: new FormData(f), headers: { 'Accept': 'application/json' } });
      const j = await r.json();
      if (!r.ok || !j.ok) throw new Error(j.blad || 'błąd');
      f.classList.add('is-sent'); f.reset();
      gtag && gtag('event', 'generate_lead', { form: 'kontakt' });
    } catch (err) {
      blad.textContent = 'Nie udało się wysłać wiadomości. Zadzwoń: 665 035 035 albo napisz na doktor@spondylus.pl.';
      blad.hidden = false;
    } finally { btn.disabled = false; }
  }));

  /* Treść widoczna od razu, bez animacji wejścia sekcji */
  $$('.reveal').forEach(r => r.classList.add('is-in'));

  /* Panel dostępności (WCAG): wielkość tekstu, kontrast, linki, odstępy, czcionka, animacje, kursor */
  const html = document.documentElement;
  const a11yBtny = $$('[data-a11y-open]'), a11yPanel = $('#a11y-panel');
  const A11Y_KEY = 'spondylus-a11y';
  const czytaj = () => { try { return JSON.parse(localStorage.getItem(A11Y_KEY)) || {}; } catch (e) { return {}; } };
  const zapisz = (st) => { try { localStorage.setItem(A11Y_KEY, JSON.stringify(st)); } catch (e) {} };
  const zastosuj = (st) => {
    html.classList.remove('a11y-txt-1', 'a11y-txt-2');
    if (st.size) html.classList.add('a11y-txt-' + st.size);
    ['contrast', 'links', 'spacing', 'font', 'still', 'cursor'].forEach(k => html.classList.toggle('a11y-' + k, !!st[k]));
    if (st.font && !$('#atkinson')) { const l = document.createElement('link'); l.id = 'atkinson'; l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap'; document.head.appendChild(l); }
    $$('[data-a11y-size]').forEach(b => b.setAttribute('aria-pressed', String(String(st.size || 0) === b.dataset.a11ySize)));
    $$('[data-a11y]').forEach(b => b.setAttribute('aria-pressed', String(!!st[b.dataset.a11y])));
  };
  let a11y = czytaj(); zastosuj(a11y);
  if (a11yBtny.length && a11yPanel) {
    // panel otwiera się pod nagłówkiem, przy przycisku, którym go otwarto (pasek górny albo nagłówek)
    let a11yBtn = a11yBtny[0];
    const widoczny = () => a11yBtny.find(b => b.offsetParent !== null) || a11yBtny[0];
    const otworzA = (o) => {
      if (o) {
        const hdr = $('#header').getBoundingClientRect(), r = a11yBtn.getBoundingClientRect();
        a11yPanel.style.top = Math.max(hdr.bottom, r.bottom) + 10 + 'px';
      }
      a11yPanel.classList.toggle('is-open', o);
      a11yBtny.forEach(b => b.setAttribute('aria-expanded', String(o && b === a11yBtn)));
      if (o) setTimeout(() => $('[data-a11y-size]', a11yPanel).focus(), 60);
    };
    a11yBtny.forEach(b => b.addEventListener('click', () => { a11yBtn = b; otworzA(!a11yPanel.classList.contains('is-open')); }));
    $('[data-a11y-close]').addEventListener('click', () => { otworzA(false); widoczny().focus(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && a11yPanel.classList.contains('is-open')) { otworzA(false); widoczny().focus(); } });
    document.addEventListener('click', (e) => { if (!e.target.closest('#a11y-panel, [data-a11y-open]')) otworzA(false); });
    $$('[data-a11y-size]').forEach(b => b.addEventListener('click', () => { a11y.size = Number(b.dataset.a11ySize); zastosuj(a11y); zapisz(a11y); }));
    $$('[data-a11y]').forEach(b => b.addEventListener('click', () => { a11y[b.dataset.a11y] = !a11y[b.dataset.a11y]; zastosuj(a11y); zapisz(a11y); }));
    $('[data-a11y-reset]').addEventListener('click', () => { a11y = {}; zastosuj(a11y); zapisz(a11y); });
  }

  /* Stopka: na telefonie sekcje zwinięte (Oferta, Programy, Dla pacjenta), na szerszym ekranie zawsze rozwinięte */
  const fSekcje = $$('.f-sekcja'), fMq = matchMedia('(max-width: 760px)');
  if (fSekcje.length) {
    const fUstaw = () => fSekcje.forEach(d => { d.open = !fMq.matches; });
    fUstaw(); fMq.addEventListener('change', fUstaw);
    fSekcje.forEach(d => $('summary', d).addEventListener('click', (e) => { if (!fMq.matches) e.preventDefault(); }));
  }

  /* Akordeony: płynne otwieranie i zamykanie */
  $$('details.acc').forEach(d => {
    const sum = $('summary', d), body = $('.acc__body', d);
    sum.addEventListener('click', (e) => {
      if (ruchOgr || html.classList.contains('a11y-still')) return;
      e.preventDefault();
      if (d.open) {
        const h = body.scrollHeight; body.style.height = h + 'px';
        requestAnimationFrame(() => { body.style.transition = 'height .35s cubic-bezier(.22,.8,.24,1)'; body.style.height = '0px'; });
        body.addEventListener('transitionend', () => { d.open = false; body.style.cssText = ''; }, { once: true });
      } else {
        d.open = true; const h = body.scrollHeight; body.style.height = '0px';
        requestAnimationFrame(() => { body.style.transition = 'height .4s cubic-bezier(.22,.8,.24,1)'; body.style.height = h + 'px'; });
        body.addEventListener('transitionend', () => { body.style.cssText = ''; }, { once: true });
      }
    });
  });

  /* R3: status otwarcia placówek liczony z godzin (czas polski) */
  const statusy = $$('.otwarte[data-od]');
  if (statusy.length) {
    const DNI = ['w niedzielę', 'w poniedziałek', 'we wtorek', 'w środę', 'w czwartek', 'w piątek', 'w sobotę'];
    const terazPL = () => {
      const t = new Intl.DateTimeFormat('pl-PL', { timeZone: 'Europe/Warsaw', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).formatToParts(new Date());
      const wd = ['niedz.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'].indexOf(t.find(x => x.type === 'weekday').value);
      return { dzien: wd, min: +t.find(x => x.type === 'hour').value * 60 + +t.find(x => x.type === 'minute').value };
    };
    const ustawStatus = () => {
      const { dzien, min } = terazPL();
      statusy.forEach(el => {
        const [d1, d2] = el.dataset.dni.split('-').map(Number), od = +el.dataset.od, doG = +el.dataset.do;
        const czynny = (d) => d >= d1 && d <= d2;
        let txt, otw = false;
        if (czynny(dzien) && min >= od * 60 && min < doG * 60) { otw = true; txt = `Otwarte teraz, do ${doG}:00`; }
        else if (czynny(dzien) && min < od * 60) txt = `Zamknięte, otwieramy dziś o ${od}:00`;
        else {
          let k = 1; while (!czynny((dzien + k) % 7)) k++;
          txt = `Zamknięte, otwieramy ${k === 1 ? 'jutro' : DNI[(dzien + k) % 7]} o ${od}:00`;
        }
        el.textContent = txt; el.classList.toggle('is-otwarte', otw); el.hidden = false;
      });
    };
    ustawStatus(); setInterval(ustawStatus, 60000);
  }

  /* Zgoda na cookies (Consent Mode v2): pomiar i reklamy dopiero po zgodzie */
  const baner = $('#cookies');
  if (baner) {
    const ZGODA = { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted', analytics_storage: 'granted' };
    const BRAK = { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' };
    let zapisana = null; try { zapisana = localStorage.getItem('spondylus-cookies'); } catch (e) {}
    const pokazBaner = (o) => { baner.hidden = !o; };
    const zapisz = (tak) => {
      try { localStorage.setItem('spondylus-cookies', tak ? 'tak' : 'nie'); } catch (e) {}
      window.gtag && gtag('consent', 'update', tak ? ZGODA : BRAK);
      pokazBaner(false);
    };
    if (!zapisana) pokazBaner(true);
    $('[data-cookies-tak]', baner).addEventListener('click', () => zapisz(true));
    $('[data-cookies-nie]', baner).addEventListener('click', () => zapisz(false));
    $$('[data-cookies-open]').forEach(b => b.addEventListener('click', () => pokazBaner(true)));
  }
})();
