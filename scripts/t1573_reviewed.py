"""Recount under the reviewed code's conventions, with each convention reverted in turn.

Written after the blind counts were committed. Imports only scripts/t1573_recount.py's pieces.
Usage: t1573_reviewed.py OUTDIR
"""
import csv, json, os, re, sys
from collections import Counter
from operator import eq

DL = os.path.expanduser('~/Source/voynich-log/dl')
HERE = os.path.dirname(os.path.abspath(__file__))
LAGS, CAP = range(1, 11), 600_000

REVIEWED = dict(full_pages=True, braces='delete', alpha_only=True, skip_fros=True,
                split_marks=True, liquescent='drop_brackets', folio='number',
                skipped='cuts', boundaries=False, cap=CAP)
BLIND = dict(full_pages=False, braces='keep', alpha_only=False, skip_fros=False,
             split_marks=False, liquescent='all', folio='string',
             skipped='removed', boundaries=False, cap=CAP)


def chant_rows():
    csv.field_size_limit(10 ** 8)
    with open(f'{DL}/cantus/csv/chant.csv', newline='', encoding='utf-8') as f:
        return [r for r in csv.DictReader(f) if r['volpiano']]


def ordered(rows, folio):
    def key(r):
        try:
            seq = float(r['sequence'])
        except ValueError:
            seq = 1e9 if folio == 'number' else 0.0
        if folio == 'string':
            return r['source_id'], r['folio'], seq
        m = re.match(r'(\d+)([rv]?)', r['folio'] or '')
        return r['source_id'], (int(m[1]), m[2]) if m else (10 ** 9, ''), seq
    return [r['volpiano'] for r in sorted(rows, key=key)]


def parse(v, c):
    """Words of one chant; a word is a list of syllables, a syllable a list of note strings.

    Accidentals and clef digits are removed first. Any other character that is not a note or a
    hyphen is skipped where it stands, so it cuts a hyphen run in two without ending anything.
    """
    pattern = '9a-hj-sA-HJ-S'
    if c['liquescent'] == 'all':
        v = v.translate(str.maketrans('()ABCDEFGHJKLMNOPQRS', '98abcdefghjklmnopqrs'))
        pattern = '89a-hj-s'
    if c['split_marks']:
        # barlines, line and page breaks and missing-music marks end a word
        v = re.sub(r'77|[34567]', '|', re.sub(r'^1', '', v))
    v = re.sub(r'[iIwxyzWXYZ012]' if c['liquescent'] == 'all' else r'[iIwxyzWXYZ0128]', '', v)
    if c['skipped'] == 'removed':
        v = re.sub(rf'[^{pattern}|-]', '', v)
    words, word, syl, neume = [], [], [], ''
    for tok in re.findall(rf'\||[{pattern}]+|-+', v) + ['|']:
        if tok == '|' or tok[0] == '-':
            level = 3 if tok == '|' else min(len(tok), 3)
            if neume:
                syl.append(neume.lower())
                neume = ''
            if level >= 2 and syl:
                word.append(syl)
                syl = []
            if level == 3 and word:
                words.append(word)
                word = []
        else:
            neume += tok
    return words


def chant_texts(texts, c):
    out = {k: [] for k in ('word', 'word_m', 'neume', 'neume_m')}
    for v in texts:
        words = parse(v, c)
        for w in words:
            out['word'].append(('.' if c['boundaries'] else '').join(''.join(s) for s in w))
            out['neume'] += [n for s in w for n in s]
        for level in ('word', 'neume'):
            prev = None
            for w in words:
                units = [n for s in w for n in s] if level == 'neume' else [''.join(s) for s in w]
                kepts = []
                for u in units:
                    kept = ''
                    for ch in u:
                        if ch != prev:
                            kept += ch
                        prev = ch
                    if kept:
                        kepts.append(kept)
                if level == 'neume':
                    out['neume_m'] += kepts
                elif kepts:
                    out['word_m'].append(('.' if c['boundaries'] else '').join(kepts))
        if c['cap'] and all(len(x) >= c['cap'] for x in out.values()):
            break
    return {k: x[:c['cap']] for k, x in out.items()}


def voynich(c):
    out, lang = {'A': [], 'B': []}, {}
    head = r'<(f\d+[rv]\d?)>\s' if c['skip_fros'] else r'<(f[^.>,]+)>\s'
    name = r'f\d+[rv]\d?' if c['skip_fros'] else r'f[^.>,]+'
    with open(f'{DL}/ivtff/ZL3b-n.txt', encoding='utf-8') as f:
        for raw in f:
            h = re.match(head + r'.*\$L=([AB])', raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = re.match(rf'<({name})\.\d+,[@+*=~&!/]?(P\w?)>\s*(.*)', raw)
            if not m or lang.get(m[1]) not in out:
                continue
            t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.')
            if c['braces'] == 'keep':
                t = t.replace('{', '').replace('}', '')
            t = re.sub(r'<[^>]*>|\{[^}]*\}', '', t).replace(',', '.')
            ws = re.split(r'[.\s]+', t)
            if c['alpha_only']:
                ws = [w for w in ws if re.fullmatch('[a-z]+', w)]
            else:
                ws = [w for w in ws if w and '?' not in w]
            out[lang[m[1]]] += ws
    return out


def ratios(units, full_pages):
    obs, exp = [0] * 11, [0.0] * 11
    end = len(units) - 299 if full_pages else len(units)
    for a in range(0, end, 300):
        s = units[a:a + 300]
        n = len(s)
        if n < 2:
            continue
        p = sum(v * (v - 1) for v in Counter(s).values()) / (n * (n - 1))
        for k in LAGS:
            if n > k:
                obs[k] += sum(map(eq, s, s[k:]))
                exp[k] += p * (n - k)
    r = [obs[k] / exp[k] for k in LAGS]
    return [r[0], r[1], sum(r[2:]) / 8]


def run(c, rows):
    units = {f'voy_{k}': v for k, v in voynich(c).items()}
    units.update(chant_texts(ordered(rows, c['folio']), c))
    res = {k: {'units': len(v), 'ratios': ratios(v, c['full_pages'])} for k, v in units.items()}
    res['bar'] = [.85 * min(res['voy_A']['ratios'][j], res['voy_B']['ratios'][j]) for j in range(3)]
    for k, v in res.items():
        if k != 'bar':
            v['pass'] = all(v['ratios'][j] >= res['bar'][j] for j in range(3))
    return res


COLS = ('lag1', 'lag2', 'mean3_10')
TARGET = {  # results/t108.md
    'voy_A': (11232, '1.25', '1.38', '1.28', True),
    'voy_B': (23039, '1.24', '1.57', '1.29', True),
    'word': (600000, '2.19', '1.88', '1.56', True),
    'word_m': (600000, '0.80', '1.64', '1.50', False),
    'neume': (600000, '2.57', '2.15', '1.46', True),
    'neume_m': (600000, '0.23', '1.84', '1.30', False),
}
T003 = {'voy_A': ('1.25', '1.38', '1.28'), 'voy_B': ('1.24', '1.57', '1.29'),
        'neume': ('2.57', '2.15', '1.47'), 'word': ('2.32', '1.96', '1.59')}


def checks(res):
    rows = []

    def add(name, target, mine, tol, deciding, ok):
        rows.append([name, target, mine, tol, 'yes' if deciding else 'no', 'pass' if ok else 'fail'])

    def two(name, target, value, deciding=True):
        add(name, target, f'{value:.2f}', 'last printed digit', deciding, f'{value:.2f}' == target)

    for j, t in enumerate(('1.06', '1.17', '1.09')):
        two(f'bar_{COLS[j]}', t, res['bar'][j])
    for k, (n, *t, ok) in TARGET.items():
        add(f'{k}_units', n, res[k]['units'], 'exact', True, n == res[k]['units'])
        for j in range(3):
            two(f'{k}_{COLS[j]}', t[j], res[k]['ratios'][j])
        add(f'{k}_pass', 'yes' if ok else 'no', 'yes' if res[k]['pass'] else 'no', 'exact', True,
            ok == res[k]['pass'])
    for name, t, v in (('word_lag1', '2.19', 'word'), ('word_m_lag1', '0.80', 'word_m'),
                       ('neume_lag1', '2.57', 'neume'), ('neume_m_lag1', '0.23', 'neume_m')):
        two('F103_' + name, t, res[v]['ratios'][0])
    two('F103_bar_lag1', '1.06', res['bar'][0])
    for k in ('word_m', 'neume_m'):
        for j in (1, 2):
            ok = res[k]['ratios'][j] >= res['bar'][j]
            add(f'F103_{k}_{COLS[j]}_above_bar', 'yes', 'yes' if ok else 'no', 'exact', True, ok)
    for k in ('word', 'neume'):
        add(f'F103_unmerged_{k}_passes', 'yes', 'yes' if res[k]['pass'] else 'no', 'exact', True,
            res[k]['pass'])
    ok = res['word']['pass'] and not res['word_m']['pass'] and not res['neume_m']['pass']
    add('call_recitation_artifact', 'supported', 'supported' if ok else 'not supported', 'exact', True, ok)
    for k, t in T003.items():
        for j in range(3):
            two(f'T003_report_{k}_{COLS[j]}', t[j], res[k]['ratios'][j], False)
    return rows


STEPS = [  # key, reviewed convention, other reading, other value
    ('skipped', 'a character that is no note (bracket, ?, space) cuts a hyphen run in two',
     'removed first, so the hyphens join', 'removed'),
    ('boundaries', 'a sung word is its notes run together', 'syllable boundaries kept, as in the T003 row', True),
    ('cap', 'first 600,000 units in chant order', 'every unit of every chant', None),
    ('split_marks', 'barlines 3 4 5, breaks 7 and 77 and mark 6 end a word and a neume', 'ignored', False),
    ('liquescent', 'only upper-case letters folded; ( ) and 8 ignored', '( ) A-S folded to pitches, 8 a note', 'all'),
    ('folio', 'folio sorted by number then side; missing sequence last', 'folio sorted as text; missing sequence first', 'string'),
    ('full_pages', 'short last page dropped', 'short last page kept', False),
    ('braces', 'braces deleted with their letters', 'braces removed, letters kept', 'keep'),
    ('alpha_only', 'words of a-z only', 'any word without ?', False),
    ('skip_fros', 'page names fN r/v only, so fRos is skipped', 'every page with $L', False),
]


def main(outdir):
    rows = chant_rows()
    res = run(REVIEWED, rows)
    cache = os.path.join(HERE, '..', 'results', 'mx_chants.json')
    with open(cache) as f:
        same_order = [r['v'] for r in json.load(f)] == ordered(rows, 'number')
    out = {'reviewed': res, 'cached_chant_order_matches_csv': same_order,
           'braces_kept': run(dict(REVIEWED, braces='keep'), rows),
           'all_blind_readings': run(BLIND, rows)}
    with open(f'{outdir}/recount.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    with open(f'{outdir}/checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'T108', 'recount', 'tolerance', 'deciding', 'pass'])
        table = checks(res)
        w.writerows(table)
    with open(f'{outdir}/unstated.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'reviewed_convention', 'other_reading', 'deciding_fails_if_reverted',
                    'values_changed'])
        for key, mine, other, value in STEPS:
            alt = run(dict(REVIEWED, **{key: value}), rows)
            fails = sum(r[4] == 'yes' and r[5] == 'fail' for r in checks(alt))
            changed = []
            for k in TARGET:
                a, b = res[k], alt[k]
                if a['units'] != b['units']:
                    changed.append(f"{k} units {a['units']}->{b['units']}")
                for j in range(3):
                    x, y = f"{a['ratios'][j]:.2f}", f"{b['ratios'][j]:.2f}"
                    if x != y:
                        changed.append(f'{k} {COLS[j]} {x}->{y}')
            w.writerow([key, mine, other, fails, '; '.join(changed) or 'none at printed precision'])
        with open(f'{outdir}/blind.json') as b:
            sd = json.load(b)
        w.writerow(['expectation', 'exact expectation of the page shuffle', 'one random shuffle', 'not run',
                    'sd of a ratio over 200 single shuffles: ' + '; '.join(
                        f"{k} " + ' '.join(f'{x:.4f}' for x in sd[k]['sd']) for k in TARGET)])
    bad = [r for r in table if r[5] == 'fail']
    print('cached order matches csv', same_order)
    print('deciding', sum(r[4] == 'yes' for r in table), 'fail', sum(r[4] == 'yes' for r in bad))
    for r in bad:
        print(r)
    for name in ('reviewed', 'braces_kept', 'all_blind_readings'):
        print(name, {k: (v if k == 'bar' else (v['units'], [round(x, 3) for x in v['ratios']]))
                     for k, v in out[name].items()})


main(sys.argv[1])
