#!/usr/bin/env python3
"""Houdt per pagina bij wanneer de inhoud voor het laatst is gewijzigd, in _data/gewijzigd.yml.

  gewijzigd.py                  werk de tijden bij van pagina's met een andere inhoud
  gewijzigd.py --controleer     faalt als een tijd niet is bijgewerkt
  gewijzigd.py --geschiedenis   vergelijkt de tijden met de git-geschiedenis
  gewijzigd.py --commit         voor de git-hook: als zonder optie, maar met de tijd van deze commit
  gewijzigd.py --begin          zet alle tijden opnieuw, uit de git-geschiedenis

Inhoud is wat de bezoeker in <main> ziet: tekst, links en afbeeldingen, plus titel en omschrijving. Teksten en
downloadgegevens uit _data tellen dus mee. Menu, footer, opmaak en de regel met de tijd zelf tellen niet mee.
Nodig: python3 met jinja2 en yaml.
"""
import datetime as dt, hashlib, io, pathlib, re, subprocess, sys, tarfile, tempfile, zoneinfo
from html.parser import HTMLParser
import jinja2, yaml

ZONE = zoneinfo.ZoneInfo('Europe/Amsterdam')
BESTAND = '_data/gewijzigd.yml'
KOP = '# Gemaakt door _gereedschap/gewijzigd.py. Niet met de hand wijzigen.\n'
SPELING = dt.timedelta(minutes=10)   # tussen het bijwerken en de commit
MAANDEN = dict(
    nl='januari februari maart april mei juni juli augustus september oktober november december',
    en='January February March April May June July August September October November December',
    de='Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
    fr='janvier février mars avril mai juin juillet août septembre octobre novembre décembre',
    es='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre')


def tekst(t, taal):
    """De tijd zoals de bezoeker hem ziet, in Nederlandse tijd."""
    t = t.astimezone(ZONE)
    m, u, z = MAANDEN[taal].split()[t.month - 1], f'{t:%H:%M}', t.tzname()
    return dict(
        nl=f'{t.day} {m} {t.year} om {u} (Nederlandse tijd, {z})',
        en=f'{t.day} {m} {t.year} at {u} (Dutch time, {z})',
        de=f'{t.day}. {m} {t.year} um {u} Uhr (niederländische Zeit, {"MESZ" if t.dst() else "MEZ"})',
        fr=f'{"1er" if t.day == 1 else t.day} {m} {t.year} à {t.hour}\u00a0h\u00a0{t:%M} (heure des Pays-Bas, {z})',
        es=f'{t.day} de {m} de {t.year} a la{"" if t.hour == 1 else "s"} {t.hour}:{t:%M} (hora de los Países Bajos, {z})',
    )[taal]


class Inhoud(HTMLParser):
    """Verzamelt tekst, links en afbeeldingen, zonder elementen met class="gewijzigd"."""
    LEEG = {'img', 'br', 'hr', 'input', 'path', 'circle', 'rect', 'source', 'meta', 'link', 'wbr'}

    def __init__(self, bron):
        super().__init__()
        self.bron, self.uit, self.diep = bron, [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.diep or 'gewijzigd' in (a.get('class') or '').split():
            self.diep += tag not in self.LEEG
            return
        if a.get('href'): self.uit.append(a['href'])
        if a.get('alt'): self.uit.append(a['alt'])
        if tag == 'img' and a.get('src', '').startswith('/'):
            f = self.bron / a['src'].lstrip('/')
            self.uit.append(hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else a['src'])

    def handle_startendtag(self, tag, attrs):
        if tag in self.LEEG: self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self.diep and tag not in self.LEEG: self.diep -= 1

    def handle_data(self, data):
        if not self.diep: self.uit.append(data)


def naar_jinja(t):
    """De site gebruikt een klein deel van Liquid; dat is zo om te zetten."""
    t = re.sub(r'{% include ([\w.-]+) %}', r'{% include "\1" %}', t)
    t = re.sub(r"\| append: ([\w.']+(?:-)?'?)", r'~ \1', t)
    t = t.replace('{% assign ', '{% set ').replace('| upcase', '| upper')
    return re.sub(r"\{\{ ('[^']*'(?: ~ [\w.']+(?:-?[\w.]*')?)+) \|", r'{{ (\1) |', t)


def paginas(bron):
    """Geeft per adres (taal, vingerafdruk van de inhoud)."""
    site = yaml.safe_load((bron / '_config.yml').read_text())
    data = {f.stem: yaml.safe_load(f.read_text()) for f in (bron / '_data').glob('*.yml')}
    if (bron / '_data/text').is_dir():
        data['text'] = {f.stem: yaml.safe_load(f.read_text()) for f in (bron / '_data/text').glob('*.yml')}
    site['data'] = data

    def laad(naam):
        f = bron / '_includes' / naam
        return naar_jinja(f.read_text()) if f.is_file() else None
    env = jinja2.Environment(loader=jinja2.FunctionLoader(laad), undefined=jinja2.ChainableUndefined)
    env.filters['relative_url'] = env.filters['absolute_url'] = lambda p: p
    uit = {}
    for f in sorted(bron.rglob('*.html')):
        delen = f.relative_to(bron).parts
        if delen[0][0] in '_.' or delen[0] == 'assets': continue
        if not (s := f.read_text()).startswith('---\n'): continue
        _, kop, body = s.split('---\n', 2)
        page = yaml.safe_load(kop)
        adres = page.get('permalink') or ('/' + '/'.join(delen[:-1]) + '/').replace('//', '/')
        page['url'] = adres
        p = Inhoud(bron)
        p.feed(env.from_string(naar_jinja(body)).render(site=site, page=page, jekyll={'environment': 'production'}))
        p.close()
        ruw = ' '.join(' '.join([page.get('title', ''), page.get('description', ''), *p.uit]).split())
        uit[adres] = (page.get('lang', 'nl'), hashlib.sha256(ruw.encode()).hexdigest()[:16])
    return uit


def lees(bron):
    f = bron / BESTAND
    return (yaml.safe_load(f.read_text()) or {}) if f.is_file() else {}


def schrijf(bron, gegevens):
    regels = [KOP]
    for adres, g in sorted(gegevens.items()):
        regels.append(f'{adres}:\n' + ''.join(f'  {k}: "{g[k]}"\n' for k in ('tijd', 'tekst', 'inhoud')))
    (bron / BESTAND).write_text(''.join(regels))


def regel(t, taal, vorm):
    t = t.astimezone(ZONE).replace(microsecond=0)
    return dict(tijd=t.isoformat(), tekst=tekst(t, taal), inhoud=vorm)


def werk_bij(bron, vorige=None):
    """vorige: de tijden om mee te vergelijken; standaard die in de map zelf."""
    oud, nu, nieuw = lees(bron), dt.datetime.now(ZONE), {}
    if vorige is None: vorige = oud
    for adres, (taal, vorm) in paginas(bron).items():
        nieuw[adres] = vorige[adres] if vorige.get(adres, {}).get('inhoud') == vorm else regel(nu, taal, vorm)
        if nieuw[adres] != oud.get(adres): print('bijgewerkt:', adres)
    if nieuw != oud: schrijf(bron, nieuw)


def controleer(bron):
    oud, p, fout = lees(bron), paginas(bron), []
    for adres, (taal, vorm) in p.items():
        g = oud.get(adres)
        if not g: fout.append(f'{adres}: geen tijd')
        elif g['inhoud'] != vorm: fout.append(f'{adres}: inhoud gewijzigd, maar de tijd niet')
        elif g != regel(dt.datetime.fromisoformat(g['tijd']), taal, vorm): fout.append(f'{adres}: tijd en tekst verschillen')
    return fout + [f'{a}: bestaat niet meer' for a in oud.keys() - p.keys()]


def geschiedenis(bron):
    """Per adres (taal, vingerafdruk, committijd en schrijftijd van de laatste wijziging van de inhoud, commit)."""
    git = lambda *a: subprocess.run(['git', '-C', bron, *a], check=True, capture_output=True).stdout
    uit = {}
    for r in git('log', '--first-parent', '--reverse', '--format=%H %cI %aI').decode().split('\n'):
        if not r: continue
        commit, *tijden = r.split()
        with tempfile.TemporaryDirectory() as d:
            tarfile.open(fileobj=io.BytesIO(git('archive', commit))).extractall(d, filter='data')
            nu = paginas(pathlib.Path(d))
        uit = {a: (*v, *uit[a][2:]) if a in uit and uit[a][1] == v[1]
               else (*v, *map(dt.datetime.fromisoformat, tijden), commit[:7]) for a, v in nu.items()}
    return uit


def main():
    args = sys.argv[1:]
    bron = pathlib.Path(__file__).resolve().parent.parent
    if '--bron' in args:
        i = args.index('--bron'); bron = pathlib.Path(args[i + 1]); del args[i:i + 2]
    if args == ['--begin']:
        schrijf(bron, {a: regel(t, taal, vorm) for a, (taal, vorm, t, *_) in geschiedenis(bron).items()})
        werk_bij(bron)
    elif args == ['--commit']:
        # Een tijd die al voor de commit was gezet, telt niet: vergelijk met de vorige commit.
        r = subprocess.run(['git', 'show', 'HEAD:' + BESTAND], capture_output=True, text=True)
        werk_bij(bron, yaml.safe_load(r.stdout) if r.returncode == 0 else None)
    elif args == ['--geschiedenis']:
        nu, fout = lees(bron), controleer(bron)
        for a, (_, _, t, geschreven, commit) in sorted(geschiedenis(bron).items()):
            staat = dt.datetime.fromisoformat(nu[a]['tijd']) if a in nu else None
            goed = staat is not None and geschreven - SPELING <= staat <= t
            print('ok  ' if goed else 'FOUT', a, nu.get(a, {}).get('tijd'), commit, t.astimezone(ZONE).isoformat())
            if not goed: fout.append(f'{a}: tijd past niet bij commit {commit}')
        stop(fout)
    elif args == ['--controleer']: stop(controleer(bron))
    elif not args: werk_bij(bron)
    else: sys.exit(__doc__)


def stop(fout):
    if fout: sys.exit('\n'.join(['Laatst gewijzigd klopt niet:', *fout, 'Voer uit: python3 _gereedschap/gewijzigd.py']))
    print('Laatst gewijzigd klopt op alle pagina\'s.')


if __name__ == '__main__':
    main()
