// Audyt WCAG 2.2 AA (axe-core) wszystkich stron z dist/sitemap.xml + 404, na telefonie i komputerze.
// Sam serwuje dist/ na wolnym porcie. Użycie: npm run wcag [-- /adres/ ...]
// Przeglądarka: Chromium z Playwright (npx playwright install chromium) albo ścieżka w zmiennej CHROMIUM.
// Kod wyjścia 1 przy jakimkolwiek naruszeniu albo stronie, której nie udało się sprawdzić.
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const AXE = readFileSync(new URL('../node_modules/axe-core/axe.min.js', import.meta.url), 'utf8');
const TYPY = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json' };
const EKRANY = { telefon: { width: 390, height: 844 }, komputer: { width: 1366, height: 900 } };
const REGULY = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

const mapa = readFileSync(join(DIST, 'sitemap.xml'), 'utf8');
const adresy = process.argv.slice(2).length ? process.argv.slice(2)
  : [...mapa.matchAll(/<loc>https:\/\/spondylus\.pl([^<]*)<\/loc>/g)].map((m) => m[1])
    // strony klienta wdrażane osobno (STRONY_OSOBNE, np. /wozki-na-nfz/) są w mapie, ale nie w dist/: nie ma czego badać
    .filter((a) => existsSync(join(DIST, a, 'index.html'))).concat(['/404.html']);

// minimalny serwer plików dist/ (adresy /slug/ → slug/index.html)
const serwer = createServer((zadanie, odp) => {
  const sciezka = normalize(decodeURIComponent(new URL(zadanie.url, 'http://x').pathname)).replace(/^(\.\.[/\\])+/, '');
  let plik = join(DIST, sciezka);
  if (existsSync(plik) && statSync(plik).isDirectory()) plik = join(plik, 'index.html');
  if (!existsSync(plik)) { odp.writeHead(404); odp.end(); return; }
  odp.writeHead(200, { 'Content-Type': TYPY[extname(plik)] || 'application/octet-stream' });
  createReadStream(plik).pipe(odp);
});
await new Promise((ok) => serwer.listen(0, '127.0.0.1', ok));
const BAZA = `http://127.0.0.1:${serwer.address().port}`;

const przegladarka = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
const naruszenia = new Map();
const nieSprawdzone = [];

async function sprawdz(kontekst, ekran, url) {
  const strona = await kontekst.newPage();
  try {
    await strona.goto(BAZA + url, { waitUntil: 'domcontentloaded', timeout: 20000 });
    await strona.addScriptTag({ content: AXE });
    const wynik = await strona.evaluate(async (reguly) => (await axe.run(document, { runOnly: { type: 'tag', values: reguly } }))
      .violations.map((v) => ({ id: v.id, wplyw: v.impact, opis: v.help, wezly: v.nodes.map((n) => n.target.join(' ')) })), REGULY);
    for (const v of wynik) {
      const klucz = `${v.id} (${v.wplyw}): ${v.opis}`;
      if (!naruszenia.has(klucz)) naruszenia.set(klucz, new Set());
      v.wezly.slice(0, 3).forEach((w) => naruszenia.get(klucz).add(`${ekran} ${url} ${w}`));
    }
  } catch (e) {
    nieSprawdzone.push(`${ekran} ${url}: ${e.message.split('\n')[0]}`);
  } finally {
    await strona.close().catch(() => {});
  }
}

for (const [ekran, rozmiar] of Object.entries(EKRANY)) {
  const kontekst = await przegladarka.newContext({ viewport: rozmiar });
  await kontekst.route((u) => u.origin !== BAZA, (r) => r.abort());  // bez pomiaru i zewnętrznych kalendarzy
  const kolejka = [...adresy];
  await Promise.all(Array.from({ length: 4 }, async () => { while (kolejka.length) await sprawdz(kontekst, ekran, kolejka.shift()); }));
  console.log(`${ekran}: sprawdzono ${adresy.length} stron`);
  await kontekst.close();
}
await przegladarka.close();
serwer.close();

nieSprawdzone.forEach((b) => console.log(`nie sprawdzono: ${b}`));
for (const [klucz, wezly] of naruszenia) {
  console.log(klucz);
  [...wezly].slice(0, 6).forEach((w) => console.log('   ', w));
  if (wezly.size > 6) console.log(`    … i ${wezly.size - 6} więcej`);
}
if (!naruszenia.size && !nieSprawdzone.length) console.log(`WCAG: bez naruszeń (${adresy.length} stron × 2 ekrany)`);
process.exit(naruszenia.size || nieSprawdzone.length ? 1 : 0);
