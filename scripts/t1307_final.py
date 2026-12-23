"""Recount of the manuscript rows of results/t358_*.md and F354.

Usage: t1307_final.py OUTDIR          checks.csv and recount.csv under the reviewed conventions
       t1307_final.py OUTDIR effects  effects.csv, one convention at a time set back to plan.md
"""
import csv, os, random, re, sys
from math import sqrt

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
EDITIONS = ('ZL3b', 'IT2a')
SECTIONS = (('A+B', 'AB'), ('A', 'A'), ('B', 'B'))
OFFSETS = (-2, -1, 0, 1, 2)
PERMS = 1000
SEED = 1307
CODE = {'glyph_place': True, 'drop_unreadable': True, 'past_end_is_last': True,
        'lower_null': True, 'gap_between_words': True, 'skip_wordless': True}


def glyphs(word):
    return re.findall(r'cth|ckh|cph|cfh|ch|sh|.', word)


def parse(path, conv):
    """Lines as (section, page, words, gap, para_start, para_end)."""
    section, out = {}, []
    for raw in open(path, encoding='utf-8'):
        head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if head:
            section[head[1]] = head[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m or m[1] not in section:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.GAP.')
        if not conv['gap_between_words']:
            t = t.replace('<~>', '.GAP.')
        start, end = '<%>' in t or m[3] == '@', '<$>' in t
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        if not conv['drop_unreadable']:
            t = re.sub(r'@(\d+);', lambda g: chr(0xE000 + int(g[1])), t).replace("'", '')
        words, gap, any_gap = [], False, False
        for x in t.split('.'):
            if x == 'GAP':
                gap = any_gap = True
            elif re.fullmatch(r'[a-z]+', x) if conv['drop_unreadable'] else x.strip():
                words.append(glyphs(x if conv['drop_unreadable'] else x.strip().lower()))
                any_gap = any_gap or (gap and len(words) > 1)
                gap = False
        flagged = any_gap if conv['gap_between_words'] else '.GAP.' in m[4].replace('<->', '.GAP.').replace('<~>', '.GAP.')
        if words or not conv['skip_wordless']:
            out.append((section[m[1]], m[1], words, flagged, start, end))
    return out


def offsets(words, conv):
    o, x = [], 0
    for w in words:
        o.append(x)
        x += (len(w) if conv['glyph_place'] else len(''.join(w))) + 1
    return o, x - 1


def build(lines, conv):
    """For each offset d, pairs (section, stratum, upper token, lower token), and the first glyphs."""
    first, cells, pairs = [], {}, {d: [] for d in OFFSETS}
    prev = None
    for i, (section, page, words, gap, start, end) in enumerate(lines):
        here = None
        if words and not gap:
            off, length = offsets(words, conv)
            here = []
            for k, w in enumerate(words):
                cls = 'first' if k == 0 else 'last' if k == len(words) - 1 else 'middle'
                fifth = min(4, 5 * off[k] // max(length, 1))
                cells.setdefault((page, fifth, cls), []).append(len(first))
                here.append((off[k], len(first), fifth))
                first.append(w[0])
            if prev and prev[1] == page and not start and not prev[3]:
                upper, upper_len = prev[0], prev[2]
                for x, low, fifth in here[1:]:
                    if x >= upper_len and not conv['past_end_is_last']:
                        continue
                    c = max(j for j, (s, _, _) in enumerate(upper) if s <= x)
                    for d in OFFSETS:
                        if 0 <= c + d < len(upper):
                            up = upper[c + d][1]
                            if '?' not in (first[up], first[low]):
                                pairs[d].append((section, (page, fifth, i % 2), up, low))
        prev = (here, page, offsets(words, conv)[1], end) if here else None
    return first, list(cells.values()), pairs


def mean(v):
    return sum(v) / len(v)


def psd(v):
    m = mean(v)
    return sqrt(sum((x - m) ** 2 for x in v) / len(v))


def draws_lower(first, pairs, rng):
    """Permute lower glyphs among the pairs of one offset within (page, fifth, line parity)."""
    strata = {}
    for section, key, up, low in pairs:
        strata.setdefault((section, key), []).append((first[up], first[low]))
    out = {'A': [0] * PERMS, 'B': [0] * PERMS}
    for (section, _), members in strata.items():
        uppers = [u for u, _ in members]
        lowers = [v for _, v in members]
        for i in range(PERMS):
            rng.shuffle(lowers)
            out[section][i] += sum(map(str.__eq__, uppers, lowers))
    return out


def draws_all(first, cells, pairs, rng):
    """The plan.md null: permute every word's first glyph within (page, fifth, class)."""
    out = {d: {'A': [], 'B': []} for d in OFFSETS}
    perm = first[:]
    for _ in range(PERMS):
        for cell in cells:
            if len(cell) > 1:
                values = [first[t] for t in cell]
                rng.shuffle(values)
                for t, v in zip(cell, values):
                    perm[t] = v
        for d in OFFSETS:
            n = {'A': 0, 'B': 0}
            for section, _, up, low in pairs[d]:
                n[section] += perm[up] == perm[low]
            for s in n:
                out[d][s].append(n[s])
    return out


def measure(edition, conv):
    first, cells, pairs = build(parse(os.path.join(DATA, edition + '-n.txt'), conv), conv)
    rng = random.Random(SEED)
    if conv['lower_null']:
        draws = {d: draws_lower(first, pairs[d], rng) for d in OFFSETS}
    else:
        draws = draws_all(first, cells, pairs, rng)
    out = {}
    for name, sections in SECTIONS:
        obs, sim, oe = {}, {}, {}
        for d in OFFSETS:
            obs[d] = sum(first[u] == first[v] for s, _, u, v in pairs[d] if s in sections)
            sim[d] = [sum(draws[d][s][i] for s in sections) for i in range(PERMS)]
            e = mean(sim[d])
            oe[d] = obs[d] / e
            out[name, 'oe%+d' % d] = (oe[d], oe[d] * psd(sim[d]) / e / sqrt(PERMS))
        out[name, 'n'] = (sum(s in sections for s, *_ in pairs[0]), 0.0)
        z = (obs[0] - mean(sim[0])) / psd(sim[0])
        out[name, 'z'] = (z, sqrt((1 + z * z / 2) / PERMS))
        weights = {-2: 0.5, 0: -1.0, 2: 0.5}
        linear = [sum(w * oe[d] * (sim[d][i] / mean(sim[d]) - 1) for d, w in weights.items())
                  for i in range(PERMS)]
        out[name, 'peak'] = (oe[0] - (oe[-2] + oe[2]) / 2, psd(linear) / sqrt(PERMS))
    return out


def printed():
    """Every manuscript value of the two reports and F354 as (source, edition, section, value, text)."""
    names = ('n', 'oe-2', 'oe-1', 'oe+0', 'oe+1', 'oe+2', 'z', 'peak')
    for edition, path in (('ZL3b', 'results/t358_ZL3b-n.md'), ('IT2a', 'results/t358_IT2a-n.md')):
        for number, line in enumerate(open(os.path.join(REPO, path), encoding='utf-8'), 1):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if cells and cells[0].startswith('Voynich '):
                for value, text in zip(names, cells[1:]):
                    yield f'{path}:{number}', edition, cells[0].split()[1], value, text
    with open(os.path.join(REPO, 'findings.csv'), encoding='utf-8') as f:
        number = next(i for i, line in enumerate(f, 1) if line.startswith('F354,'))
    where = f'findings.csv:{number}'
    for edition, section, value, text in (
            ('ZL3b', 'A+B', 'oe+0', '1.10'), ('ZL3b', 'A+B', 'z', '7.1'), ('ZL3b', 'A+B', 'peak', '+.053'),
            ('ZL3b', 'A+B', 'oe-2', '1.02'), ('ZL3b', 'A+B', 'oe-1', '1.04'), ('ZL3b', 'A+B', 'oe+1', '1.04'),
            ('ZL3b', 'A+B', 'oe+2', '1.07'), ('ZL3b', 'B', 'peak', '+.059'), ('ZL3b', 'A', 'peak', '+.031'),
            ('ZL3b', 'A', 'z', '2.6'), ('IT2a', 'A+B', 'peak', '+.053')):
        yield where, edition, section, value, text


def check(results):
    rows = []
    for source, edition, section, value, text in printed():
        got, se = results[edition][section, value]
        half = 0.0 if value == 'n' else 0.5 * 10 ** -len(text.split('.')[1])
        tol = 3 * se + half if value != 'n' else 0.0
        rows.append([f'{edition} {section} {value}', source, text, f'{got:.0f}' if value == 'n' else f'{got:.4f}',
                     f'{tol:.4f}', 'yes', 'yes' if abs(got - float(text)) <= tol + 1e-12 else 'no'])
    return rows


def write(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


if __name__ == '__main__':
    outdir = sys.argv[1]
    header = ['name', 'source', 't358', 'recount', 'tolerance', 'deciding', 'pass']
    if sys.argv[2:] == ['effects']:
        rows = []
        for flag in CODE:
            conv = dict(CODE, **{flag: False})
            checks = check({e: measure(e, conv) for e in EDITIONS})
            zl = {r[0]: r[3] for r in checks}
            rows.append([flag, zl['ZL3b A+B n'], zl['ZL3b A+B oe+0'], zl['ZL3b A+B z'], zl['ZL3b A+B peak'],
                         zl['IT2a A+B n'], zl['IT2a A+B peak'], sum(r[-1] == 'no' for r in checks)])
            print(rows[-1], flush=True)
        write(os.path.join(outdir, 'effects.csv'), ['set_back_to_plan', 'zl_n', 'zl_oe0', 'zl_z', 'zl_peak',
                                                    'it_n', 'it_peak', 'failing_checks'], rows)
    else:
        results = {e: measure(e, CODE) for e in EDITIONS}
        rows = check(results)
        write(os.path.join(outdir, 'checks.csv'), header, rows)
        write(os.path.join(outdir, 'recount.csv'), ['edition', 'section', 'value', 'recount', 'se'],
              [[e, s, v, f'{x:.6f}', f'{se:.6f}'] for e in EDITIONS for (s, v), (x, se) in results[e].items()])
        print(len(rows), 'checks,', sum(r[-1] == 'no' for r in rows), 'failing')
        for r in rows:
            if r[-1] == 'no':
                print(r)
