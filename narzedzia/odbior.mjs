// Odbiór zgody na cookies i filmu w Google Chrome (390 px i komputer), na kopii dist/ z lokalnego serwera.
// Żądania do Google są przechwytywane i obsługiwane atrapą: nic nie trafia do produkcyjnej analityki,
// ProAssist jest blokowany (sprawdzamy tylko, że kalendarz się otwiera; bez rezerwacji).
// Użycie: python3 build.py && node narzedzia/odbior.mjs   (Chrome: channel "chrome" albo ścieżka w zmiennej CHROME)
// Kod wyjścia 1 przy jakimkolwiek niepowodzeniu.
import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const TYPY = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp4': 'video/mp4' };
const EKRANY = { telefon: { width: 390, height: 844 }, komputer: { width: 1366, height: 900 } };
const STRONA = '/wkladki-ortopedyczne/';
const GOOGLE = /googletagmanager\.com|google-analytics\.com|doubleclick\.net|googleadservices\.com/;

const serwer = createServer((zad, odp) => {
  const sciezka = normalize(decodeURIComponent(new URL(zad.url, 'http://x').pathname)).replace(/^(\.\.[/\\])+/, '');
  let plik = join(DIST, sciezka);
  if (existsSync(plik) && statSync(plik).isDirectory()) plik = join(plik, 'index.html');
  if (!existsSync(plik)) { odp.writeHead(404); odp.end(); return; }
  const rozmiar = statSync(plik).size;
  const zakres = /bytes=(\d*)-(\d*)/.exec(zad.headers.range || '');
  if (zakres) {  // Range dla wideo
    const start = Number(zakres[1] || 0);
    const koniec = zakres[2] ? Number(zakres[2]) : rozmiar - 1;
    odp.writeHead(206, { 'Content-Type': TYPY[extname(plik)] || 'application/octet-stream', 'Accept-Ranges': 'bytes',
      'Content-Range': `bytes ${start}-${koniec}/${rozmiar}`, 'Content-Length': koniec - start + 1 });
    createReadStream(plik, { start, end: koniec }).pipe(odp);
    return;
  }
  odp.writeHead(200, { 'Content-Type': TYPY[extname(plik)] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Content-Length': rozmiar });
  createReadStream(plik).pipe(odp);
});
await new Promise((ok) => serwer.listen(0, '127.0.0.1', ok));
const BAZA = `http://127.0.0.1:${serwer.address().port}`;

// Atrapa gtag.js, jak prawdziwy GA4: „config” = page_view, „event” = zdarzenie; zdarzenia czekają w paczce do 2 s albo do opuszczenia
// strony i wychodzą przez window.fetch (keepalive) na przechwycony adres collect. ga-disable działa tylko przy tworzeniu zdarzenia.
const ATRAPA_GTAG = `(()=>{const dl=window.dataLayer||[];let id='';let zegar=0;const paczka=[];
const wyslij=()=>{clearTimeout(zegar);zegar=0;if(paczka.length)window.fetch('https://region1.google-analytics.com/g/collect?tid='+id+'&en='+paczka.splice(0).join(','),{method:'POST',keepalive:true});};
const dodaj=(en)=>{if(window['ga-disable-'+id])return;paczka.push(en);if(!zegar)zegar=setTimeout(wyslij,2000);};
const obsluz=(a)=>{if(a&&a[0]==='config'){id=a[1];dodaj('page_view');}else if(a&&a[0]==='event')dodaj(a[1]);};
addEventListener('pagehide',wyslij);for(const a of dl)obsluz(a);const p=dl.push.bind(dl);dl.push=(a)=>{obsluz(a);return p(a);};})();`;
const PACZKA_MS = 2500;  // dłużej niż paczka atrapy

const przegladarka = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' });
const bledy = [];
const sprawdz = (warunek, opis) => { if (!warunek) bledy.push(opis); console.log(`${warunek ? 'OK ' : 'BŁĄD'} ${opis}`); };

async function kontekst(ekran, opcje = {}) {
  const k = await przegladarka.newContext({ viewport: EKRANY[ekran], ...opcje });
  const zadania = [];
  await k.route("**/*", (r) => new URL(r.request().url()).origin === BAZA ? r.continue() : r.abort());
  await k.route(GOOGLE, (r) => {
    zadania.push(r.request().url());
    if (r.request().url().includes('/gtag/js')) return r.fulfill({ contentType: 'text/javascript', body: ATRAPA_GTAG });
    return r.fulfill({ status: 204, body: '' });
  });
  await k.route(/proassist\.pl/, (r) => r.abort());
  return { k, zadania };
}
const pageView = (zadania) => zadania.filter((u) => u.includes('/g/collect')).flatMap((u) => (new URL(u).searchParams.get('en') || '').split(',')).filter((e) => e === 'page_view').length;
const cookiesGa = async (k) => (await k.cookies()).filter((c) => /^_ga/.test(c.name));
const zapis = (p) => p.evaluate(() => JSON.parse(localStorage.getItem('spondylus-consent')));

for (const ekran of Object.keys(EKRANY)) {
  console.log(`\n== ${ekran} ==`);

  // 1. Brak wyboru + ProAssist bez zgody
  {
    const { k, zadania } = await kontekst(ekran);
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    sprawdz(await p.isVisible('#cookies'), `${ekran}: brak wyboru — baner widoczny`);
    sprawdz(zadania.length === 0, `${ekran}: brak wyboru — 0 żądań do Google (${zadania.length})`);
    sprawdz(await p.evaluate(() => typeof window.gtag === 'undefined'), `${ekran}: brak wyboru — gtag niezdefiniowany`);
    await p.locator('#placowki-dobor [data-book]').first().click();
    sprawdz(await p.locator('#booking.is-open').count() === 1, `${ekran}: ProAssist — okno rejestracji otwiera się bez zgody`);
    await p.locator('#booking [data-rodzaj="uslugi"]').click();
    const src = await p.locator('#booking [data-widget]').getAttribute('src');
    sprawdz(/system\.proassist\.pl\/widget/.test(src || ''), `${ekran}: ProAssist — kalendarz ustawiony (${src})`);
    sprawdz(zadania.length === 0, `${ekran}: ProAssist — nadal 0 żądań do Google`);
    await k.close();
  }

  // 2. Odmowa i ponowne otwarcie
  {
    const { k, zadania } = await kontekst(ekran);
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    await p.click('[data-cookies-nie]');
    await p.reload({ waitUntil: 'networkidle' });
    const z = await zapis(p);
    sprawdz(z?.wybor === 'niezbedne' && z.v === 2, `${ekran}: odmowa — zapis wersjonowany`);
    const dni = (Date.parse(z?.wygasa) - Date.parse(z?.zapisano)) / 864e5;
    sprawdz(Math.round(dni) === 180, `${ekran}: odmowa — wygasa po 180 dniach (${dni})`);
    sprawdz(!(await p.isVisible('#cookies')), `${ekran}: odmowa — baner ukryty po odświeżeniu`);
    sprawdz(zadania.length === 0, `${ekran}: odmowa — 0 żądań do Google`);
    await p.locator('footer [data-cookies-open]').click();
    sprawdz(await p.isVisible('#cookies'), `${ekran}: ponowne otwarcie ze stopki`);
    sprawdz(/tylko niezbędne/.test(await p.textContent('[data-cookies-stan]')), `${ekran}: ponowne otwarcie — pokazuje obecny wybór`);
    sprawdz(await p.evaluate(() => document.activeElement?.matches('[data-cookies-tak]')), `${ekran}: ponowne otwarcie — fokus na przycisku`);
    await k.close();
  }

  // 3. Akceptacja, odświeżenie, cofnięcie
  {
    const { k, zadania } = await kontekst(ekran);
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    await p.click('[data-cookies-tak]');
    await p.waitForTimeout(PACZKA_MS);
    sprawdz(zadania.some((u) => u.includes('/gtag/js?id=G-YJRR4EB0F8')), `${ekran}: akceptacja — ładuje gtag.js`);
    sprawdz(!zadania.some((u) => u.includes('gtm.js')), `${ekran}: akceptacja — tylko GA4, bez kontenera GTM`);
    sprawdz(pageView(zadania) === 1, `${ekran}: akceptacja — dokładnie 1 page_view (${pageView(zadania)})`);
    const zgoda = await p.evaluate(() => window.dataLayer.find((a) => a[0] === 'consent')?.[2]);
    sprawdz(zgoda?.analytics_storage === 'granted' && ['ad_storage', 'ad_user_data', 'ad_personalization'].every((x) => zgoda[x] === 'denied'),
      `${ekran}: akceptacja — tylko analytics_storage granted, ad_* denied`);
    const cfg = await p.evaluate(() => window.dataLayer.find((a) => a[0] === 'config')?.[2]);
    sprawdz(cfg?.cookie_update === false && Math.abs(cfg?.cookie_expires - 180 * 86400) <= 2 && cfg?.allow_google_signals === false, `${ekran}: akceptacja — _ga 180 dni bez odnawiania, bez sygnałów Google`);
    await p.locator('a[href^="tel:"]:visible').first().evaluate((a) => a.addEventListener('click', (e) => e.preventDefault()));
    await p.locator('a[href^="tel:"]:visible').first().click();
    const zdarzenie = await p.evaluate(() => window.dataLayer.find((a) => a[0] === 'event' && a[1] === 'click_tel'));
    sprawdz(zdarzenie && Object.keys(zdarzenie[2]).join() === 'miejsce', `${ekran}: zdarzenie telefonu bez numeru i danych`);
    const mail = p.locator('a[href^="mailto:"]:visible').first();
    await mail.evaluate((a) => a.addEventListener('click', (e) => e.preventDefault()));
    await mail.click();
    const klikniecia = await p.evaluate(() => window.dataLayer.filter((a) => a[0] === 'event' && ['click_tel', 'click_mail'].includes(a[1])).map((a) => [a[1], Object.keys(a[2])]));
    sprawdz(JSON.stringify(klikniecia) === JSON.stringify([['click_tel', ['miejsce']], ['click_mail', ['miejsce']]]), `${ekran}: jedno zdarzenie click_tel i click_mail; nazwy zgodne z GTM, bez numeru i adresu`);

    zadania.length = 0;
    await p.reload({ waitUntil: 'networkidle' });
    await p.waitForTimeout(PACZKA_MS);
    sprawdz(pageView(zadania) === 1, `${ekran}: po odświeżeniu — 1 page_view (${pageView(zadania)})`);
    sprawdz(!(await p.isVisible('#cookies')), `${ekran}: po odświeżeniu — baner ukryty`);

    // GA w atrapie nie ustawia cookies: dokładamy je, żeby sprawdzić czyszczenie (ścieżka / i ścieżka strony)
    await k.addCookies([{ name: '_ga', value: 'GA1.1.1.1', url: BAZA + '/' }, { name: '_ga_YJRR4EB0F8', value: 'GS1', url: BAZA + '/' },
      { name: '_ga', value: 'x', domain: '127.0.0.1', path: '/wkladki-ortopedyczne' }, { name: 'inne-niezbedne', value: '1', url: BAZA + '/' }]);
    // zdarzenie czeka w paczce (klik telefonu tuż przed cofnięciem): po cofnięciu nie może wyjść ani ono, ani nic innego
    zadania.length = 0;
    await p.locator('a[href^="tel:"]:visible').first().evaluate((a) => { a.addEventListener('click', (e) => e.preventDefault(), { once: true }); a.click(); });
    await p.locator('footer [data-cookies-open]').click();
    sprawdz(/statystyki włączone/.test(await p.textContent('[data-cookies-stan]')), `${ekran}: cofnięcie — stan „statystyki włączone”`);
    await Promise.all([p.waitForNavigation({ waitUntil: 'networkidle' }), p.click('[data-cookies-nie]')]);
    await p.waitForTimeout(PACZKA_MS);
    sprawdz((await cookiesGa(k)).length === 0, `${ekran}: cofnięcie — _ga i _ga_* usunięte (${(await cookiesGa(k)).map((c) => c.name + c.path)})`);
    sprawdz((await k.cookies()).some((c) => c.name === 'inne-niezbedne'), `${ekran}: cofnięcie — inne cookies nietknięte`);
    sprawdz((await zapis(p))?.wybor === 'niezbedne', `${ekran}: cofnięcie — zapisana odmowa`);
    sprawdz(zadania.length === 0, `${ekran}: cofnięcie — 0 żądań do Google, także zdarzenia czekającego w paczce (${zadania.length})`);
    await k.close();
  }

  // Udana odpowiedź formularza na kopii jest symulowana, żaden e-mail nie jest wysyłany.
  {
    const { k } = await kontekst(ekran);
    let lokalnePosty = 0;
    await k.route(BAZA + '/api/kontakt.php', (r) => {
      if (r.request().method() === 'POST') lokalnePosty += 1;
      return r.fulfill({ json: { ok: true } });
    });
    const p = await k.newPage();
    await p.goto(BAZA + '/kontakt/', { waitUntil: 'networkidle' });
    await p.click('[data-cookies-tak]');
    const f = p.locator('form[data-kontakt]');
    await f.locator('#f-imie').fill('Test lokalny');
    await f.locator('#f-tel').fill('000000000');
    await f.locator('#f-msg').fill('SP-CI TEST FIXTURE');
    await f.locator('input[name=zgoda]').check();
    await f.locator('button[type=submit]').click();
    await p.waitForFunction(() => document.querySelector('form[data-kontakt].is-sent') !== null);
    const leads = await p.evaluate(() => window.dataLayer.filter((a) => a[0] === 'event' && ['form_send','generate_lead'].includes(a[1])).map((a) => [a[1], a[2]]));
    sprawdz(lokalnePosty === 1 && JSON.stringify(leads) === JSON.stringify([['generate_lead', {form:'kontakt'}]]), `${ekran}: formularz — jedno generate_lead po symulacji sukcesu, bez danych z pól`);
    await k.close();
  }

  // 4. Wygaśnięcie i stary klucz
  for (const [opis, skrypt] of [
    ['wygaśnięcie', () => localStorage.setItem('spondylus-consent', JSON.stringify({ v: 2, wybor: 'statystyki', zapisano: '2025-01-01T00:00:00Z', wygasa: '2025-06-30T00:00:00Z' }))],
    ['stary klucz spondylus-cookies=tak', () => localStorage.setItem('spondylus-cookies', 'tak')],
    ['stara wersja zapisu', () => localStorage.setItem('spondylus-consent', JSON.stringify({ v: 1, wybor: 'statystyki', zapisano: new Date().toISOString(), wygasa: new Date(Date.now() + 864e5).toISOString() }))],
  ]) {
    const { k, zadania } = await kontekst(ekran);
    await k.addInitScript(`if(!sessionStorage.getItem('x')){sessionStorage.setItem('x','1');(${skrypt})()}`);
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    sprawdz(await p.isVisible('#cookies'), `${ekran}: ${opis} — ponowna prośba o zgodę`);
    sprawdz(zadania.length === 0, `${ekran}: ${opis} — 0 żądań do Google`);
    sprawdz(await p.evaluate(() => localStorage.getItem('spondylus-cookies') === null), `${ekran}: ${opis} — stary klucz usunięty`);
    await k.close();
  }

  // Zgoda sprzed 179 dni: pomiar działa, cookies GA wygasają razem ze zgodą (za dobę), zapis nie jest przedłużany
  {
    const { k, zadania } = await kontekst(ekran);
    const stara = JSON.stringify({ v: 2, wybor: 'statystyki', zapisano: new Date(Date.now() - 179 * 864e5).toISOString(), wygasa: new Date(Date.now() + 864e5).toISOString() });
    await k.addInitScript(`if(!sessionStorage.getItem('x')){sessionStorage.setItem('x','1');localStorage.setItem('spondylus-consent',${JSON.stringify(stara)})}`);
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    await p.waitForTimeout(PACZKA_MS);
    const cfg = await p.evaluate(() => window.dataLayer.find((a) => a[0] === 'config')?.[2]);
    sprawdz(pageView(zadania) === 1 && !(await p.isVisible('#cookies')), `${ekran}: zgoda sprzed 179 dni — pomiar działa, baner ukryty`);
    sprawdz(Math.abs(cfg?.cookie_expires - 86400) <= 5, `${ekran}: zgoda sprzed 179 dni — cookies GA wygasają razem ze zgodą (${cfg?.cookie_expires} s)`);
    sprawdz(await p.evaluate(() => localStorage.getItem('spondylus-consent')) === stara, `${ekran}: zgoda sprzed 179 dni — zapis nieprzedłużony`);
    await k.close();
  }

  // 5. Bez JavaScriptu
  {
    const { k, zadania } = await kontekst(ekran, { javaScriptEnabled: false });
    const p = await k.newPage();
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    sprawdz(zadania.length === 0, `${ekran}: bez JS — 0 żądań do Google (brak noscript GTM)`);
    sprawdz(!(await p.content()).includes('googletagmanager'), `${ekran}: bez JS — HTML bez adresów Google`);
    await k.close();
  }

  // 6. Film: kliknięcie w plakat, klawiatura, układ (film nie jest wczytany przed kliknięciem: preload="none")
  {
    const { k } = await kontekst(ekran);
    const p = await k.newPage();
    await p.addInitScript(() => { window.__cls = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) window.__cls += e.value; })).observe({ type: 'layout-shift', buffered: true }); });
    const gra = (opis) => p.waitForFunction(() => { const v = document.querySelector('#wkladki-indywidualne video'); return v && !v.paused && v.currentTime > 0.3; }, null, { timeout: 8000 })
      .then(() => sprawdz(true, opis), () => sprawdz(false, opis));
    await p.goto(BAZA + STRONA, { waitUntil: 'networkidle' });
    await p.click('[data-cookies-nie]');
    const film = p.locator('#wkladki-indywidualne video');
    await film.scrollIntoViewIfNeeded();
    const przed = await film.boundingBox();
    const seryjnePrzed = await p.locator('#wkladki-seryjne').boundingBox();
    sprawdz(przed && Math.abs(przed.height - przed.width * 500 / 480) < 2, `${ekran}: film — zarezerwowane miejsce w proporcjach pliku 480×500 (${przed?.width}×${przed?.height})`);
    sprawdz(await film.evaluate((v) => v.readyState === 0 && Boolean(v.poster)), `${ekran}: film — przed kliknięciem tylko plakat, bez pobierania filmu`);
    await film.click();
    await gra(`${ekran}: film — odtwarza się po kliknięciu w plakat`);
    const po = await film.boundingBox();
    const seryjnePo = await p.locator('#wkladki-seryjne').boundingBox();
    sprawdz(Math.abs(po.height - przed.height) < 1 && Math.abs(seryjnePo.y - seryjnePrzed.y) < 1, `${ekran}: film — bez zmiany układu`);
    await p.keyboard.press('Space');
    await p.waitForTimeout(300);
    sprawdz(await film.evaluate((v) => v.paused), `${ekran}: film — spacja zatrzymuje`);
    sprawdz(await p.evaluate(() => window.__cls) < 0.1, `${ekran}: film — CLS < 0,1 (${await p.evaluate(() => window.__cls)})`);

    await p.reload({ waitUntil: 'networkidle' });
    await p.locator('#badanie-rejestracja a[href^="tel:"]').focus();
    await p.keyboard.press('Tab');
    sprawdz(await film.evaluate((v) => document.activeElement === v), `${ekran}: film — Tab prowadzi do filmu`);
    await p.keyboard.press('Space');
    await gra(`${ekran}: film — spacja uruchamia film z klawiatury`);
    await k.close();
  }
}

await przegladarka.close();
serwer.close();
console.log(bledy.length ? `\n${bledy.length} błędów` : '\nOdbiór: wszystko OK');
process.exit(bledy.length ? 1 : 0);
