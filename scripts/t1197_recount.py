"""Recount of T637. Usage: t1197_recount.py DL WT OUT [--batches N] [--draws N] [--set key=value]"""
import argparse, csv, ctypes, json, math, random, re, statistics, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

# Defaults are the reviewed code's conventions; FIRST holds what the first pass used instead.
CONV = {
    'pages': 'rv',         # all | rv (only f<n>r/v pages, so fRos is skipped)
    'start': 'at_or_pct',  # at_or_pct | pct
    'carry': '0',          # 1: a dropped line's paragraph start passes to the next kept line
    'gaps': 'split',       # split | join  (<->)
    'tilde': 'join',       # split | join  (<~> in the line loader; the word-token reader always splits)
    'space': 'keep',       # split | keep  (whitespace in the line loader; the word-token reader removes it)
    'apos': 'keep',        # drop | keep
    'zl_word': 'az',       # az | noq (readable unless it holds '?')
}
FIRST = {'pages': 'all', 'carry': '1', 'tilde': 'split', 'space': 'split', 'apos': 'drop'}
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
UNIT = re.compile(r'@\d+;|.')
GALLOWS = {'k', 't', 'p', 'f', 'ckh', 'cth', 'cph', 'cfh'}
TESTED = ('y', 't', 'ch')
GROUPS = ('All', 'Paragraph later', 'Paragraph first')
ROLE = {True: 'first', False: 'later'}


def read(path, loader):
    """P lines in file order with raw tokens. loader 'line' builds openings, 'token' counts words."""
    langs, lines, seen = {}, [], set()
    for raw in path.read_text(encoding='latin-1').splitlines():
        if not raw or raw.startswith('#'):
            continue
        head = re.match(r'^<(f\w+)>\s*(.*)$', raw)
        if head:
            m = re.search(r'\$L=(\w)', head[2])
            langs[head[1]] = m[1] if m else '?'
            continue
        m = re.match(r'^<(f\w+)\.(\d+),(.)(.)(\w*)>\s*(.*)$', raw)
        if not m:
            raise SystemExit(f'unparsed {path.name}: {raw[:60]}')
        page, num, marker, kind, _, text = m.groups()
        if kind != 'P' or (CONV['pages'] == 'rv' and not re.match(r'^f\d+[rv]\d?$', page)):
            continue
        text = re.sub(r'<!.*?>', '', text)
        pct = '<%>' in text
        if CONV['gaps'] == 'split':
            text = text.replace('<->', '.')
        if loader == 'token' or CONV['tilde'] == 'split':
            text = text.replace('<~>', '.')
        text = re.sub(r'<.*?>', '', text)
        text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', text)
        text = text.replace('{', '').replace('}', '')
        if CONV['apos'] == 'drop':
            text = text.replace("'", '')
        if loader == 'token':
            text = re.sub(r'\s+', '', text)
        split = r'[.,\s]+' if CONV['space'] == 'split' else r'[.,]'
        start = pct or page not in seen or (CONV['start'] == 'at_or_pct' and marker == '@')
        seen.add(page)
        lines.append({'page': page, 'num': int(num), 'lang': langs[page], 'start': start,
                      'tokens': [t for t in re.split(split, text) if t]})
    return lines


def plain(token):
    if CONV['zl_word'] == 'noq':
        return token if '?' not in token else None
    return token if re.fullmatch('[a-z]+', token) else None


def render(token, table):
    return ''.join(table.get(u, '?') for u in UNIT.findall(token))


def kept(lines, word):
    """Lines with their readable words; `first` is the paragraph role among kept lines."""
    out, pending, page = [], False, None
    for ln in lines:
        if ln['page'] != page:
            page, pending = ln['page'], False
        words = [w for w in map(word, ln['tokens']) if w]
        if not words:
            pending = pending or (ln['start'] and CONV['carry'] == '1')
            continue
        out.append(dict(ln, words=words, first=ln['start'] or pending,
                        lost=word(ln['tokens'][0]) is None,
                        initials=[GLYPH.match(w)[0] for w in words]))
        pending = False
    return out


def shares(lines, sec, group, g):
    opened = total = 0
    exp = var = Fraction(0)
    for ln in lines:
        if ln['lang'] != sec or (group != 'All' and ln['first'] != (group == 'Paragraph first')):
            continue
        k, n = ln['initials'].count(g), len(ln['initials'])
        opened += ln['initials'][0] == g
        total += k
        p = Fraction(k, n)
        exp += p
        var += p * (1 - p)
    return {'open': opened, 'total': total, 'share': Fraction(opened, total),
            'null': exp / total, 'exp': exp, 'z': float(opened - exp) / math.sqrt(var) if var else None}


def share_rows(out, table, gc, zl, groups):
    for sec in 'AB':
        for group in groups:
            for g in TESTED:
                a, b = shares(gc, sec, group, g), shares(zl[0], sec, group, g)
                row = f'{sec}|{group}|{g}'
                if group == 'Paragraph first':
                    change = passed = '—'
                else:
                    rel = (a['share'] - b['share']) / b['share']
                    change = f'{float(rel) * 100:+.2f}%'
                    d1, d2 = a['share'] - a['null'], b['share'] - b['null']
                    passed = str(abs(rel) <= Fraction(1, 5) and d1 * d2 > 0)
                for col, v in (('Open / total', f"{a['open']}/{a['total']}"),
                               ('GC share', f"{float(a['share']) * 100:.3f}%"),
                               ('Null share', f"{float(a['null']) * 100:.3f}%"),
                               ('z', f"{a['z']:+.2f}"),
                               ('ZL share', f"{float(b['share']) * 100:.3f}%"),
                               ('Change', change), ('Pass', passed)):
                    out.append((table, row, col, v))
                if table == 'share':
                    out.append(('extra', row, 'zl_null', f"{float(b['null']) * 100:.3f}%"))
                    out.append(('extra', row, 'zl_open', f"{b['open']}/{b['total']}"))


def loss_rows(out, lines, word):
    cells = {}
    for ln in lines:
        c = cells.setdefault((ln['lang'], ln['start']), Counter())
        c['lines'] += 1
        ok = [word(t) is not None for t in ln['tokens']]
        if ok:
            c['first_all'] += 1
            c['first_bad'] += not ok[0]
            c['rest_all'] += len(ok) - 1
            c['rest_bad'] += ok[1:].count(False)
        if not any(ok):
            c['dropped'] += 1
        elif not ok[0]:
            c['promoted'] += 1
    for (sec, start), c in cells.items():
        row = f'{sec}|{ROLE[start]}'
        for col, v in (('Lines', c['lines']), ('First', f"{c['first_bad']}/{c['first_all']}"),
                       ('Rest', f"{c['rest_bad']}/{c['rest_all']}"),
                       ('Dropped', c['dropped']), ('Promoted', c['promoted'])):
            out.append(('loss', row, col, str(v)))


def agreement(out, gc, ref_lines, name, other, table):
    ref = {(l['page'], l['num']): l['tokens'] for l in ref_lines}
    same = total = 0
    for ln in gc:
        r = ref.get((ln['page'], ln['num']))
        if r is None or len(r) != len(ln['tokens']):
            continue
        total += len(r)
        same += sum(render(a, table) == b for a, b in zip(ln['tokens'], r))
    out.append(('agree', f'{name}|{other}', 'Equal-count tokens', str(total)))
    out.append(('agree', f'{name}|{other}', 'Identity', f'{same / total:.3f}'))


def pages_of(lines, sec):
    pages = {}
    for ln in lines:
        if ln['lang'] == sec:
            pages.setdefault(ln['page'], []).append((ln['initials'][0], ln['first']))
    return list(pages.values())


def mi_bits(codes, k):
    n = len(codes)
    joint = Counter(codes)
    a, b = [0] * k, [0] * k
    for c, v in joint.items():
        a[c // k] += v
        b[c % k] += v
    s = sum(v * math.log2(v) for v in joint.values())
    s -= sum(v * math.log2(v) for v in a if v) + sum(v * math.log2(v) for v in b if v)
    return s / n + math.log2(n)


def adjacent(out, lines, sec, pairs, batches, draws):
    pages = pages_of(lines, sec)
    real = [(p[i][0], p[i + 1][0]) for p in pages for i in range(len(p) - 1) if not p[i + 1][1]]
    unequal = [(x, y) for x, y in real if x != y]
    glyphs = sorted({g for p in pages for g, _ in p})
    k = len(glyphs)
    idx = {g: i for i, g in enumerate(glyphs)}
    observed = mi_bits([idx[x] * k + idx[y] for x, y in unequal], k)

    coded = [[idx[g] * 2 + first for g, first in p] for p in pages]
    per_batch, everything = [], []
    for b in range(batches):
        rng = random.Random(f'1197:{sec}:{b}')
        rand = rng.random
        vals = []
        for _ in range(draws):
            codes = []
            for p in coded:
                p.sort(key=lambda _: rand())
                codes += [(x >> 1) * k + (y >> 1) for x, y in zip(p, p[1:]) if not y & 1 and x >> 1 != y >> 1]
            vals.append(mi_bits(codes, k))
        m, s = statistics.fmean(vals), statistics.pstdev(vals)
        per_batch.append((m, s, (observed - m) / s))
        everything += vals
    mean, sd = statistics.fmean(everything), statistics.pstdev(everything)

    exp = Counter()
    for p in pages:
        opens = Counter(g for g, _ in p)
        lower = Counter(g for g, first in p if not first)
        both = Counter(g for g, first in p if not first)
        for x in opens:
            for y in lower:
                c = opens[x] * lower[y] - (both[x] if x == y else 0)
                if c:
                    exp[x, y] += Fraction(c, len(p))
    obs = Counter(real)
    gal_o = sum(v for (x, y), v in obs.items() if x in GALLOWS and y in GALLOWS)
    gal_e = sum((v for (x, y), v in exp.items() if x in GALLOWS and y in GALLOWS), Fraction(0))
    above = 0
    for x, y in pairs:
        ratio = obs[x, y] / exp[x, y]
        above += ratio > Fraction(13, 10)
        row = f'{sec}|{x}|{y}'
        for col, v in (('Observed', str(obs[x, y])), ('Expected', f'{float(exp[x, y]):.3f}'),
                       ('O/E', f'{float(ratio):.3f}'),
                       ('Reverse O/E', f'{float(obs[y, x] / exp[y, x]):.3f}')):
            out.append(('pairs', row, col, v))
    z = (observed - mean) / sd
    for col, v in (('All', str(len(real))), ('Unequal', str(len(unequal))),
                   ('Unequal MI', f'{observed:.5f}'), ('Null MI', f'{mean:.5f}'), ('MI z', f'{z:+.3f}'),
                   ('Gallows pairs', str(gal_o)), ('Expected', f'{float(gal_e):.3f}'),
                   ('O/E', f'{float(gal_o / gal_e):.3f}'), ('Above 1.3 / 10', str(above))):
        out.append(('t635', sec, col, v))
    for col, v in (('z_se', statistics.stdev(b[2] for b in per_batch)),
                   ('mean_se', statistics.stdev(b[0] for b in per_batch)),
                   ('z_min', min(b[2] for b in per_batch)), ('z_max', max(b[2] for b in per_batch)),
                   ('z', z), ('mean', mean), ('sd', sd)):
        out.append(('mc', sec, col, f'{v:.6f}'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dl', type=Path)
    ap.add_argument('wt', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--batches', type=int, default=50)
    ap.add_argument('--draws', type=int, default=2000)
    ap.add_argument('--set', action='append', default=[])
    args = ap.parse_args()
    for item in args.set:
        key, value = item.split('=')
        if key not in CONV:
            raise SystemExit(f'unknown convention {key}')
        CONV[key] = value
    if sys.platform == 'win32':
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000):
            raise SystemExit('could not lower priority')

    res = args.wt / 'results'
    pooled = json.loads((res / 't442/t442b_tables.json').read_text(encoding='utf-8'))['GC']
    md = (res / 't442/t442b_map.md').read_text(encoding='utf-8')
    section = md.split('### GC (', 1)[1].split('\n### ', 1)[0]
    zl_tab, it_tab = {}, {}
    for line in section.splitlines():
        m = re.match(r'^\| `(.+?)` \|(.*)$', line)
        if m:
            cells = [c.strip() for c in m[2].split('|')]
            zl_tab[m[1]], it_tab[m[1]] = cells[4], cells[5]

    ivtff = args.dl / 'ivtff'
    names = (('GC', 'GC2a-n.txt'), ('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))
    files = {n: read(ivtff / f, 'token') for n, f in names}
    loaded = {n: read(ivtff / f, 'line') for n, f in names}

    def gc_word(t):
        r = render(t, pooled)
        return None if '?' in r else r

    gc = kept(loaded['GC'], gc_word)
    zl = (kept(loaded['ZL'], plain),)

    out = []
    agreement(out, files['GC'], files['ZL'], 'ZL', 'IT2a', it_tab)
    agreement(out, files['GC'], files['IT2a'], 'IT2a', 'ZL', zl_tab)
    tokens = [t for ln in files['GC'] for t in ln['tokens']]
    out.append(('control', 'GC', 'tokens', str(len(tokens))))
    out.append(('control', 'GC', 'unreadable', str(sum(gc_word(t) is None for t in tokens))))
    loss_rows(out, files['GC'], gc_word)
    share_rows(out, 'share', gc, zl, GROUPS)
    share_rows(out, 'orig', [l for l in gc if not l['lost']], zl, GROUPS[:2])
    for sec in 'AB':
        for group in GROUPS[:2]:
            mine = [l for l in gc if l['lang'] == sec and (group == 'All' or not l['first'])]
            out.append(('extra', f'{sec}|{group}|ch', 'from_promotions',
                        f"{sum(l['lost'] and l['initials'][0] == 'ch' for l in mine)}/"
                        f"{sum(l['initials'][0] == 'ch' for l in mine)}"))
    for sec in 'AB':
        top = json.loads((res / f't586/t586_{sec}.json').read_text(encoding='utf-8'))['F']['all']['top10']
        adjacent(out, gc, sec, [(c['x'], c['y']) for c in top], args.batches, args.draws)

    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / 'values.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('table', 'row', 'col', 'value'))
        w.writerows(out)


if __name__ == '__main__':
    main()
