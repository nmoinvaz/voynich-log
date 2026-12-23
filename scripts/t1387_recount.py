"""Recount of T138's paragraph-final endings. Usage: t1387_recount.py ZL3B REPO OUT"""
import collections, csv, json, math, re, sys
from pathlib import Path

# T138's conventions, then one switch per step the report leaves unstated
BASE = dict(braces='delete', unit='glyph', short='keep', unreadable='skip', apostrophe='drop',
            tilde='join', ros='out', comma='split', reading='first')
ALTERNATIVES = [('braces', 'keep'), ('unit', 'character'), ('short', 'drop'), ('unreadable', 'lose_line'),
                ('apostrophe', 'strip'), ('tilde', 'split'), ('ros', 'in'), ('comma', 'join'), ('reading', 'last')]
BLIND = dict(BASE, braces='keep', unit='character', short='drop', unreadable='lose_line',
             apostrophe='strip', tilde='split', ros='in')
GLYPH = re.compile('cth|ckh|cph|cfh|ch|sh|[a-z]')


def words_of(path, o):
    lang, words = {}, {(l, f): [] for l in 'AB' for f in (True, False)}
    page_id = r'f[0-9A-Za-z]+' if o['ros'] == 'in' else r'f\d+[rv]\d?'
    header = re.compile(rf'<({page_id})>\s.*\$L=([AB])')
    locus = re.compile(rf'<({page_id})\.\w+,[@+*=~&]?P\w?>\s*(.*)')
    for raw in open(path, encoding='utf-8'):
        if m := header.match(raw):
            lang[m[1]] = m[2]
            continue
        m = locus.match(raw)
        if not m or m[1] not in lang:
            continue
        pick = 1 if o['reading'] == 'first' else -1
        text = re.sub(r'\[([^\]]*)\]', lambda g: g[1].split(':')[pick if pick < 0 else 0], m[2])
        text = text.replace('<->', '.')
        if o['tilde'] == 'split':
            text = text.replace('<~>', '.')
        ends = '<$>' in text
        text = re.sub(r'<[^>]*>', '', text)
        text = re.sub(r'\{[^}]*\}', '', text) if o['braces'] == 'delete' else re.sub(r'\{([^}]*)\}', r'\1', text)
        text = text.replace(',', '.' if o['comma'] == 'split' else '')
        if o['apostrophe'] == 'strip':
            text = text.replace("'", '')
        tokens = [t for t in text.split('.') if t.strip()]
        if o['unreadable'] == 'skip':
            tokens = [t for t in tokens if re.fullmatch('[a-z]+', t)]
        if not tokens or not re.fullmatch('[a-z]+', tokens[-1].strip()):
            continue
        word = tokens[-1].strip()
        units = GLYPH.findall(word) if o['unit'] == 'glyph' else list(word)
        if len(units) < 2 and o['short'] == 'drop':
            continue
        words[lang[m[1]], ends].append(tuple(units[-2:]))
    return words


def fisher(a, n1, c, n2):
    k = a + c
    return sum(math.comb(k, x) * math.comb(n1 + n2 - k, n1 - x) for x in range(a, min(n1, k) + 1)) / math.comb(n1 + n2, n1)


def count(words):
    out = {}
    for lang in 'AB':
        final, other = collections.Counter(words[lang, True]), collections.Counter(words[lang, False])
        n1, n2 = sum(final.values()), sum(other.values())
        endings = sorted((e for e in final if final[e] >= 20), key=lambda e: (-final[e], e))
        rows = {}
        for e in endings:
            a, c = final[e], other[e]
            p = fisher(a, n1, c, n2)
            rows['-' + ''.join(e)] = dict(final=a, final_share=a / n1, other=c, other_share=c / n2,
                                         ratio=(a / n1) / max(c / n2, 1e-9), p=p, p_adj=min(1, p * len(endings)))
        out[lang] = dict(n_final=n1, n_other=n2, rows=rows)
    return out


FORMAT = dict(final='{}', final_share='{:.1%}', other='{}', other_share='{:.1%}', ratio='{:.2f}', p='{:.2g}', p_adj='{:.2g}')


def closing(res, lang):
    return ' '.join(sorted(e for e, r in res[lang]['rows'].items() if r['ratio'] >= 1.5 and r['p_adj'] < .001)) or 'none'


def checks(res, repo):
    """(name, source, T138, function of a result, tolerance) for every deciding value."""
    out, listed = [], collections.defaultdict(set)
    report = (repo / 'results/t138_141.md').read_text().split('\n')
    for number, line in enumerate(report[:13], 1):
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) != 9 or cells[0] not in ('A', 'B'):
            continue
        lang, ending = cells[:2]
        listed[lang].add(ending)
        for key, value in zip(FORMAT, cells[2:]):
            get = lambda r, l=lang, e=ending, k=key: FORMAT[k].format(r[l]['rows'][e][k]) if e in r[l]['rows'] else 'absent'
            out.append((f'table {lang} {ending} {key}', f'results/t138_141.md:{number}', value, get, 'equal at printed digits'))
    for lang in 'AB':
        out.append((f'table {lang} endings tested', 'results/t138_141.md:5', ' '.join(sorted(listed[lang])),
                    lambda r, l=lang: ' '.join(sorted(r[l]['rows'])), 'same set'))
    finding = next((n, l) for n, l in enumerate((repo / 'findings.csv').read_text().split('\n'), 1) if l.startswith('F136,'))
    where = f'findings.csv:{finding[0]}'
    for lang, ending, key, form, value in [
            ('B', '-in', 'final_share', '{:.1%}', '18.5%'), ('B', '-in', 'other_share', '{:.1%}', '9.6%'),
            ('B', '-in', 'ratio', '{:.2f}', '1.92'), ('B', '-ey', 'final_share', '{:.1%}', '9.5%'),
            ('B', '-ey', 'other_share', '{:.1%}', '3.4%'), ('B', '-ey', 'ratio', '{:.2f}', '2.82'),
            ('B', '-am', 'final_share', '{:.1%}', '7.2%'), ('B', '-am', 'other_share', '{:.1%}', '17.0%'),
            ('B', '-am', 'ratio', '{:.2f}', '0.42'), ('A', '-in', 'ratio', '{:.2f}', '1.43'),
            ('A', '-in', 'p_adj', '{:.3f}', '0.008')]:
        assert value in finding[1]
        out.append((f'F136 {lang} {ending} {key}', where, value,
                    lambda r, l=lang, e=ending, k=key, f=form: f.format(r[l]['rows'][e][k]) if e in r[l]['rows'] else 'absent',
                    'equal at printed digits'))
    for ending in ('-in', '-ey'):
        out.append((f'F136 B {ending} p_adj under 1e-6', where, 'yes',
                    lambda r, e=ending: 'yes' if r['B']['rows'].get(e, {}).get('p_adj', 1) < 1e-6 else 'no', 'inequality holds'))
    out.append(('call B closing forms', where, '-ey -in', lambda r: closing(r, 'B'), 'same set'))
    out.append(('call A closing forms', where, 'none', lambda r: closing(r, 'A'), 'same set'))
    return out


def failing(res, items):
    return [name for name, _, value, get, _ in items if get(res) != value]


def main(path, repo, out):
    repo, out = Path(repo), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    logged = count(words_of(path, BASE))
    committed = count(words_of(path, dict(BASE, braces='keep')))
    blind = count(words_of(path, BLIND))
    items = checks(logged, repo)
    (out / 'counts.json').write_text(json.dumps(dict(logged_loader=logged, committed_loader=committed, blind=blind),
                                                indent=1, sort_keys=True) + '\n')
    with open(out / 'checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'source', 'T138', 'recount', 'tolerance', 'deciding', 'pass', 'committed_loader',
                    'committed_pass', 'blind', 'blind_pass'])
        for name, source, value, get, tol in items:
            w.writerow([name, source, value, get(logged), tol, 'yes', 'yes' if get(logged) == value else 'no',
                        get(committed), 'yes' if get(committed) == value else 'no',
                        get(blind), 'yes' if get(blind) == value else 'no'])
    effects = {'braces': 'letters inside {...} deleted (loader as logged)', 'unit': 'ending is two glyph tokens, ch sh cth ckh cph cfh each one',
               'short': 'one-glyph words stay in the totals', 'unreadable': "the line's word is its last readable word",
               'apostrophe': 'a word with an apostrophe counts as unreadable', 'tilde': '<~> joins the words on each side',
               'ros': 'only pages named fNr or fNv are read', 'comma': 'a comma splits words', 'reading': '[a:b] takes the first reading'}
    with open(out / 'unstated.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'T138_convention', 'alternative', 'blind_choice', 'failing_deciding_values_under_alternative',
                    'calls_A', 'calls_B', 'first_failures'])
        for key, alt in ALTERNATIVES:
            res = count(words_of(path, dict(BASE, **{key: alt})))
            bad = failing(res, items)
            w.writerow([key, effects[key], alt, BLIND[key], len(bad), closing(res, 'A'), closing(res, 'B'), '; '.join(bad[:3])])
    for label, res in (('logged', logged), ('committed', committed), ('blind', blind)):
        bad = failing(res, items)
        print(f'{label}: {len(items) - len(bad)} of {len(items)} match; A {closing(res, "A")}; B {closing(res, "B")}')


if __name__ == '__main__':
    main(*sys.argv[1:])
