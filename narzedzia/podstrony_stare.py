# 13 podstron usług ze starej spondylus.pl (stan 7.12.2026): treść 1:1 w naszym szablonie
import re, html, csv, pathlib
S = pathlib.Path(__file__).resolve().parent.parent.parent / 'stara-strona-seo' / '2026-12-07'
seo = {r['url'].replace('https://spondylus.pl', '').strip('/'): r for r in csv.DictReader(open(pathlib.Path.home() / 'Desktop/2026/spondylus/stara-strona-seo/2026-12-07/seo_na_zywo.tsv'), delimiter='\t')}
REH = ('Rehabilitacja', '/rehabilitacja-2/', 'scena-rehabilitacja|ilu-kolo-rehabilitacja')
POD = ('Podologia', '/podologia/', 'scena-podologia|ilu-kolo-podologia')
STRONY = {
 'fizykoterapia': [REH], 'kinezyterapia': [REH], 'terapia-manualna': [REH], 'masaz-banka-chinska': [REH],
 'komputerowe-badanie-stop': [('Diagnostyka', '/zakres-uslug-diagnostycznych/', 'scena-diagnostyka|ilu-kolo-diagnostyka')],
 'zabieg-bankietowy-na-twarz': [('Medycyna estetyczna', '/medycyna-estetyczna/', 'scena-medycyna-estetyczna|ilu-kolo-estetyka')],
 'podologia/diagnostyka': [POD], 'podologia/diagnostyka/badania-mykologiczne': [POD, ('Diagnostyka', '/podologia/diagnostyka/')],
 'podologia/diagnostyka/konsultacja-z-podologiem': [POD, ('Diagnostyka', '/podologia/diagnostyka/')],
 'podologia/korekta-wrastajacych-paznokci': [POD], 'podologia/pielegnacja-i-leczenie': [POD],
 'podologia/pielegnacja-i-leczenie/pedicure-medyczny': [POD, ('Pielęgnacja i leczenie', '/podologia/pielegnacja-i-leczenie/')],
 'podologia/pielegnacja-i-leczenie/usuwanie-odciskow': [POD, ('Pielęgnacja i leczenie', '/podologia/pielegnacja-i-leczenie/')],
}
# literówki w treści starej strony (poprawione)
_b = open('build.py').read(); _blk = _b[_b.index('PRZEKIEROWANIA = ['):_b.index(']\n', _b.index('PRZEKIEROWANIA = ['))]
REDIR = dict(re.findall(r'\("([^"]+)", "([^"]+)"\)', _blk))
LITEROWKI = {'fizjoterię': 'fizjoterapię', 'krwiak pod paznokciem ? moczenie': 'krwiak pod paznokciem i moczenie', 'jest</strong>kinezyterapia': 'jest</strong> kinezyterapia', 'jestkinezyterapia': 'jest kinezyterapia'}
def link(h):
    h = html.unescape(h)
    if h.startswith('https://spondylus.pl'): h = h[len('https://spondylus.pl'):]
    if h.startswith('http'): return None
    h = h.split('#')[0].strip('/')
    if h in REDIR: h = REDIR[h].strip('/')
    return 'index.html' if not h else h.replace('/', '__') + '.html'
def czysc(c):
    c = re.sub(r'<(script|style|noscript|svg)[^>]*>.*?</\1>', '', c, flags=re.S | re.I)
    c = re.sub(r'<!--.*?-->', '', c, flags=re.S)
    def tag(m):
        zamk, nazwa, atr = m.group(1), m.group(2).lower(), m.group(3)
        if nazwa == 'h4': nazwa = 'h3'
        if nazwa == 'b': nazwa = 'strong'
        if nazwa == 'i': nazwa = 'em'
        if nazwa not in ('h2', 'h3', 'p', 'ul', 'ol', 'li', 'strong', 'em', 'a', 'br'): return ''
        if nazwa == 'a' and not zamk:
            h = re.search(r'href="([^"]*)"', atr); h = h.group(1) if h else ''
            l = link(h)
            return f'<a href="{l}">' if l else f'<a href="{h}" target="_blank" rel="noopener">'
        return f'<{zamk}{nazwa}>'
    c = re.sub(r'<(/?)(\w+)([^>]*)>', tag, c)
    c = re.sub(r'\s+', ' ', c)
    c = re.sub(r'<p>\s*</p>|<strong>\s*</strong>', '', c)
    for a, b in LITEROWKI.items(): c = c.replace(a, b)
    c = re.sub(r'\s*(</?(?:h2|h3|p|ul|ol|li)>)\s*', r'\1', c)
    c = re.sub(r'(</(?:h2|h3|p|ul|ol|li)>)', r'\1\n', c).replace('<ul>', '<ul>\n').replace('<ol>', '<ol>\n')
    return c.strip()
out = pathlib.Path('src/pages')
for url, okr in STRONY.items():
    s = (S / 'stara' / (url.replace('/', '__') + '.html')).read_text(errors='replace')
    h1 = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))).strip()
    a = s.find('<div class="entry-content"'); a = s.find('>', a) + 1
    b = s.find('<!-- .entry-content -->', a)
    c = s[a:b]
    u = c.find('Umów Wizytę!')
    if u > 0: c = c[:c.rfind('<section', 0, u)] if c.rfind('<section', 0, u) > 0 else c[:u]
    tresc = czysc(c)
    ilu = okr[0][2]
    kr = 'Oferta=/oferta/ > ' + ' > '.join(f'{n}={u2}' for n, u2, *_ in okr) + f' > {h1}'
    r = seo[url]
    strona = f'''<!-- title: {r['title'].strip()} -->
<!-- desc: {r['desc'].strip()} -->
<!-- nav: oferta -->
<!-- okruszki: {kr} -->

<section class="page-hero">
  <div class="wrap">
    {{{{okruszki}}}}
    <div class="page-hero__grid">
      <div>
        <h1>{h1}</h1>
        <div class="page-hero__cta"><button class="btn btn--primary" type="button" data-book>{{{{icon:calendar}}}}Umów wizytę</button><a class="btn btn--ghost" href="tel:+48665035035">{{{{icon:phone}}}}665 035 035</a></div>
      </div>
      <div class="page-hero__media page-hero__media--ilu" aria-hidden="true">{{{{ilu:{ilu}}}}}</div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap wrap--tekst">
    <div class="prose">
{tresc}
    </div>
  </div>
</section>

<section style="padding-bottom:0">
  <div class="wrap">
    <div class="cta-band">
      <div><h2>Umów wizytę</h2><p>Zarezerwuj wizytę u specjalisty online albo zadzwoń do rejestracji.</p></div>
      <div class="cta-band__actions"><a class="btn btn--light" href="tel:+48665035035">{{{{icon:phone}}}}665 035 035</a><button class="btn btn--outline-light" type="button" data-book>{{{{icon:calendar}}}}Umów wizytę</button></div>
    </div>
  </div>
</section>
'''
    for a, b in [('Szczenin', 'Szczecin'), ('Fizykoterapeyta', 'Fizykoterapeuta'), ('Ćwieczenia', 'Ćwiczenia')]: strona = strona.replace(a, b)
    (out / (url.replace('/', '__') + '.html')).write_text(strona)
    print(url, '|', h1, '|', len(tresc))
