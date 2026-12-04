/* Spondylus: zachowania interfejsu bez zależności. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ruchOgr = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Dwie zakładki katalogu; bez JS obie sekcje pozostają dostępne. */
  $$('[data-offer-tabs]').forEach(root => {
    const tabs = $$('[role="tab"]', root);
    const activate = (tab, focus = false) => {
      tabs.forEach(t => {
        const active = t === tab;
        t.setAttribute('aria-selected', String(active));
        t.tabIndex = active ? 0 : -1;
        const panel = document.getElementById(t.getAttribute('aria-controls'));
        panel.hidden = !active;
        panel.setAttribute('role', 'tabpanel');
        panel.setAttribute('aria-labelledby', t.id);
        panel.tabIndex = 0;
      });
      if (focus) tab.focus();
    };
    const fromHash = () => {
      const target = location.hash.slice(1);
      const tab = tabs.find(t => t.getAttribute('aria-controls') === target);
      if (tab) activate(tab);
    };
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => activate(tab));
      tab.addEventListener('keydown', e => {
        const next = e.key === 'ArrowRight' ? (i + 1) % tabs.length : e.key === 'ArrowLeft' ? (i + tabs.length - 1) % tabs.length : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
        if (next !== null) { e.preventDefault(); activate(tabs[next], true); }
      });
    });
    $('[role="tablist"]', root).hidden = false;
    root.classList.add('is-enhanced');
    activate(tabs[0]);
    fromHash();
    window.addEventListener('hashchange', fromHash);
    document.addEventListener('click', e => {
      const link = e.target.closest('a[href^="#"]');
      if (!link) return;
      const tab = tabs.find(t => '#' + t.getAttribute('aria-controls') === link.getAttribute('href'));
      if (tab) activate(tab);
    });
  });

  /* Nagłówek: linia pod spodem po przewinięciu */
  const header = $('#header');
  const onScroll = () => header && header.classList.toggle('is-scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* Menu główne: przyciski ujawniają zwykłe listy linków. */
  const menuButtons = $$('[data-menu]');
  const closeMenus = () => menuButtons.forEach(b => {
    b.setAttribute('aria-expanded', 'false');
    document.getElementById(b.getAttribute('aria-controls')).hidden = true;
  });
  menuButtons.forEach(b => {
    const panel = document.getElementById(b.getAttribute('aria-controls'));
    b.addEventListener('click', () => {
      const open = b.getAttribute('aria-expanded') !== 'true';
      closeMenus(); b.setAttribute('aria-expanded', String(open)); panel.hidden = !open;
    });
    b.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); closeMenus(); b.setAttribute('aria-expanded', 'true'); panel.hidden = false; $('a', panel).focus(); }
    });
  });
  document.addEventListener('click', e => { if (!e.target.closest('.site-nav__group')) closeMenus(); });
  document.addEventListener('focusin', e => { if (!e.target.closest('.site-nav__group')) closeMenus(); });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const open = menuButtons.find(b => b.getAttribute('aria-expanded') === 'true');
    if (open) { closeMenus(); open.focus(); }
  });

  /* Menu mobilne */
  const drawer = $('#drawer');
  let drawerOd = null;
  const drawerSet = (o) => {
    drawer.inert = !o;
    $$('[data-drawer-open]').forEach(b => b.setAttribute('aria-expanded', String(o)));
    drawer.classList.toggle('is-open', o); drawer.setAttribute('aria-hidden', String(!o)); document.body.style.overflow = o ? 'hidden' : '';
    if (o) { drawerOd = document.activeElement; setTimeout(() => { const z = $('[data-drawer-close].burger', drawer) || $('a, button', drawer); z && z.focus(); }, 50); }
    else if (drawerOd) { drawerOd.focus(); drawerOd = null; }
  };
  $$('[data-drawer-open]').forEach(b => b.addEventListener('click', () => drawerSet(true)));
  $$('[data-drawer-close]').forEach(b => b.addEventListener('click', () => drawerSet(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && drawer.classList.contains('is-open')) drawerSet(false); });

  drawer.addEventListener('click', e => { if (e.target.closest('a[href], [data-a11y-open]')) drawerSet(false); });
  matchMedia('(min-width: 1181px)').addEventListener('change', e => { if (e.matches && drawer.classList.contains('is-open')) drawerSet(false); });

  /* WCAG 2.1.2 / 2.4.3: Tab nie wychodzi z otwartego okna modalnego (menu na telefonie, rejestracja) */
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const okno = [...document.querySelectorAll('.drawer.is-open [role="dialog"], .booking.is-open [role="dialog"]')].pop();
    if (!okno) return;
    const el = [...okno.querySelectorAll('a[href], summary, button:not([disabled]), iframe, input, select, textarea, [tabindex]:not([tabindex="-1"])')]
      .filter(x => x.getClientRects().length && !x.closest('[hidden], [inert]'));
    if (!el.length) return;
    const [pierwszy, ostatni] = [el[0], el[el.length - 1]];
    if (e.shiftKey && document.activeElement === pierwszy) { e.preventDefault(); ostatni.focus(); }
    else if (!e.shiftKey && document.activeElement === ostatni) { e.preventDefault(); pierwszy.focus(); }
    else if (!okno.contains(document.activeElement)) { e.preventDefault(); pierwszy.focus(); }
  });

  /* Dawny wybór miasta nie wpływa już na placówki, zespół ani rejestrację. */
  try { sessionStorage.removeItem('spondylus-city'); } catch (_) {}

  /* Sześć podanych widgetów i bezpośrednie kalendarze osób. */
  const bookingConfig = JSON.parse($('#booking-data').textContent);
  const venues = bookingConfig.venues;
  const booking = $('#booking');
  if (booking) {
    let previousFocus, selectedVenue;
    const frame = $('[data-widget]', booking);
    const title = $('#booking-title');
    const step = n => {
      $$('[data-step]', booking).forEach(s => { s.hidden = s.dataset.step !== String(n); });
      $$('.booking__steps i', booking).forEach((i, k) => i.classList.toggle('is-done', k < n));
      booking.classList.toggle('has-widget', n === 3);
      if (n !== 3) frame.removeAttribute('src');
      title.textContent = n === 1 ? 'Wybierz placówkę' : n === 2 ? 'Jak chcesz umówić wizytę?' : 'Wybierz termin wizyty';
      title.focus();
    };
    const chooseVenue = key => {
      selectedVenue = key;
      $('[data-selected-place]', booking).textContent = venues[key].name;
      step(2);
    };
    const showWidget = (url, label, venueKeys, person = false) => {
      $('[data-place-name]', booking).textContent = label;
      const details = venueKeys.map(key => venues[key].name).join(' / ');
      $('[data-widget-context]', booking).textContent = person ? details : 'Wybierz usługę lub osobę, a następnie wolny termin.';
      const tel = $('[data-place-tel]', booking);
      tel.textContent = `665 035 035${venueKeys.length === 1 ? `, wew. ${venues[venueKeys[0]].extension}` : ''}`;
      $('[data-widget-link]', booking).href = url;
      $('[data-back="2"]', booking).hidden = person;
      frame.title = `Rejestracja ProAssist: ${label}`;
      frame.src = url;
      step(3);
    };
    const chooseMode = mode => showWidget(venues[selectedVenue][mode], `${venues[selectedVenue].name} · ${mode === 'services' ? 'usługi' : 'specjaliści'}`, [selectedVenue]);
    const open = trigger => {
      previousFocus = drawer.classList.contains('is-open') ? drawerOd : document.activeElement;
      drawerSet(false);
      booking.inert = false;
      booking.classList.add('is-open'); booking.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden';
      let key = trigger.dataset.book, mode = trigger.dataset.bookMode;
      if (key === 'koszalin-spec' || key === 'koszalin-uslugi') { mode = key === 'koszalin-spec' ? 'specialists' : 'services'; key = 'koszalin'; }
      const person = bookingConfig.people[trigger.dataset.person];
      if (person) { selectedVenue = null; showWidget(person.url, person.name, person.venues, true); }
      else if (venues[key]) { chooseVenue(key); if (['services', 'specialists'].includes(mode)) chooseMode(mode); }
      else { selectedVenue = null; step(1); }
    };
    const close = () => {
      frame.removeAttribute('src'); booking.classList.remove('is-open'); booking.setAttribute('aria-hidden', 'true'); booking.inert = true;
      document.body.style.overflow = ''; if (previousFocus?.isConnected) previousFocus.focus();
    };
    document.addEventListener('click', e => {
      const trigger = e.target.closest('[data-book], [data-person]');
      if (trigger) { e.preventDefault(); open(trigger); return; }
      if (e.target.closest('[data-book-close]')) close();
      const place = e.target.closest('[data-place]'); if (place) chooseVenue(place.dataset.place);
      const mode = e.target.closest('[data-mode]'); if (mode) chooseMode(mode.dataset.mode);
      const back = e.target.closest('[data-back]'); if (back) step(Number(back.dataset.back));
    });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && booking.classList.contains('is-open')) close(); });
  }

  /* Cennik zachowuje komplet tabel również bez JavaScriptu. */
  const priceSelect = $('#price-venue');
  if (priceSelect) {
    $('[data-price-selector]').hidden = false;
    const showPrices = () => $$('[data-price-panel]').forEach(panel => { panel.hidden = panel.dataset.pricePanel !== priceSelect.value; });
    priceSelect.addEventListener('change', showPrices);
    showPrices();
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
      window.SpondylusConsent?.track('generate_lead', { form: 'kontakt' });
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

  /* Privacy controls and vendor loading are isolated in consent.js (Basic Consent Mode). */
})();
