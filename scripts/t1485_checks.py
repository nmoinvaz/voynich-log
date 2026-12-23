"""T1485: the recount under the reviewed code's conventions, checked against T396 and F419.
Usage: t1485_checks.py DL OUTDIR"""
import csv, math, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1485_recount as rc  # noqa: E402

NV, NG, SEEDS, TARGET = 2000, 200, 40, 200
CODE = dict(paragraph=True, drop_nonalpha=True, split_tags=False, by_frequency=True, first8=True)
BLIND = dict(paragraph=False, drop_nonalpha=False, split_tags=True, by_frequency=False, first8=False)
CELLS = ['Voynich ZL A', 'Voynich ZL B', 'Voynich IT A', 'Voynich IT B']
CONTROLS = ['Odometer', 'Copy-modify', 'Independent columns']
NAMES = rc.NAMES + ['order_oe']  # carry x5, step, order (share), order O/E
COLS = ['carry_' + s for s in rc.SLOTS] + ['step_oe', 'order', 'order_oe']


def load(path, conv):
    out, lang = {'A': [], 'B': []}, {}
    for row in open(path, encoding='utf-8'):
        row = row.rstrip('\n')
        h = re.match(r'<(f\w+)>\s.*\$L=([AB])', row)
        if h:
            if not conv['paragraph'] or re.fullmatch(r'f\d+[rv]\d?', h[1]):
                lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\w+)\.\d+\w*,[^>]?(\w)\w?[^>]*>\s*(.*)', row)
        if not m or m[1] not in lang or (conv['paragraph'] and m[2] != 'P'):
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.')
        if conv['split_tags']:
            t = re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>', '', t).replace('<~>', '.')
        t = re.sub(r'[{}]', '', re.sub(r'<[^>]*>', '', t))
        words = [w for w in re.split(r'[.,\s]+', t) if w]
        if conv['drop_nonalpha']:
            words = [w for w in words if re.fullmatch('[a-z]+', w)]
        if words:
            out[lang[m[1]]].append(words)
    return out


def cells_of(dl, conv):
    out = {}
    for ed, fn in rc.FILES.items():
        raw = load(f'{dl}/ivtff/{fn}', conv)
        for lg in 'AB':
            out[f'Voynich {ed} {lg}'] = [[rc.parse(w) for w in l] for l in raw[lg]]
    return out


def measure(lines, shuffles, rng):
    """pairs, values [5 carry O/E, step O/E, order, order O/E], null cv per value."""
    pairs, obs, oe, cv = rc.measure(lines, shuffles, rng)
    return pairs, oe[:6] + [obs[6], oe[6]], cv[:6] + [float('nan'), cv[6]]


def generate(name, words, lengths, conv, rng):
    if name == 'Odometer':
        rings = [list(dict.fromkeys(w[i] for w in words)) for i in range(5)]
        if conv['by_frequency']:
            rings = [[v for v, _ in Counter(w[i] for w in words).most_common()] for i in range(5)]
        pos, out = [0] * 5, []
        for n in lengths:
            line = []
            for _ in range(n):
                line.append(tuple(rings[i][pos[i]] for i in range(5)))
                for i in (4, 3, 2, 1, 0):
                    pos[i] = (pos[i] + 1) % len(rings[i])
                    if pos[i]:
                        break
            out.append(line)
        return out
    if name == 'Independent columns':
        return rc.independent(words, lengths, rng)
    cols = [[w[i] for w in words] for i in range(5)]
    stream = [tuple(rng.choice(c) for c in cols) for _ in range(8 if conv['first8'] else 1)]
    while len(stream) < sum(lengths):
        src = stream[-1] if rng.random() < .6 else rng.choice(stream[-9:-1] or stream)
        s = rng.randrange(5)
        stream.append(src[:s] + (rng.choice(cols[s]),) + src[s + 1:])
    it = iter(stream)
    return [[next(it) for _ in range(n)] for n in lengths]


def label(v):
    return rc.label(v[:5] + [v[5], v[7]], v[6])


def meansd(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def run(dl):
    cells = cells_of(dl, CODE)
    res = {}
    for name in CELLS:
        lines = cells[name]
        total = sum(map(len, lines))
        ok = sum(w is not None for l in lines for w in l)
        pairs, val, cv = measure(lines, NV, random.Random('code ' + name))
        se = [v * c / math.sqrt(NV) for v, c in zip(val, cv)]
        res[name] = dict(pairs=pairs, val=val, se_own=se, se_t=[s * math.sqrt(NV / TARGET) for s in se],
                         label=label(val), tokens=ok, coverage=100 * ok / total)
    za = cells['Voynich ZL A']
    words = [w for l in za for w in l if w is not None]
    lengths = [len(l) for l in za]
    for name in CONTROLS:
        vals, labs, passes, pairs = [], [], [], set()
        for seed in range(SEEDS):
            rng = random.Random(f'code {name} {seed}')
            p, v, _ = measure(generate(name, words, lengths, CODE, rng), NG, rng)
            vals.append(v)
            pairs.add(p)
            labs.append(label(v))
            passes.append(rc.control_pass(name, label(v), v[:5] + [v[5], v[7]]))
        stat = [meansd(c) for c in zip(*vals)]
        val = [m for m, _ in stat]
        assert len(pairs) == 1
        res[name] = dict(pairs=pairs.pop(), val=val, se_t=[s for _, s in stat],
                         se_own=[s / math.sqrt(SEEDS) for _, s in stat], label=label(val),
                         passed=rc.control_pass(name, label(val), val[:5] + [val[5], val[7]]),
                         share_label=labs.count(label(val)) / SEEDS, share_pass=sum(passes) / SEEDS,
                         hi=[max(c) for c in zip(*vals)],
                         slots12=Counter(sum(x >= 1.2 for x in v[:5]) for v in vals))
    return res


def read_target(root):
    out = {}
    for row in (root / 'results/t396/t396.md').read_text().splitlines():
        c = [x.strip() for x in row.strip('|').split('|')]
        if row.startswith('|') and len(c) == 11 and c[1][:1].isdigit():
            out[c[0]] = dict(pairs=int(c[1].replace(',', '')), val=c[2:10], label=c[10])
    return out


def main():
    dl, outdir = sys.argv[1], Path(sys.argv[2])
    root = Path(__file__).resolve().parent.parent
    target = read_target(root)
    res = run(dl)
    blind = {(r['loader'], r['text'], r['name']): r['value']
             for r in csv.DictReader(open(root / 'results/t1485/blind.csv'))}
    rows = []

    def add(name, t, own, tol, deciding, ok, earlier=''):
        rows.append([name, t, own, tol, earlier, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])

    def first(text, key):
        return blind.get(('keep', text, key), '')

    def drawn(name, t, own, se_t, se_own, deciding, earlier=''):
        if t == 'nan':
            add(name, t, f'{own:.4f}', 'nan', deciding, own != own, earlier)
            return
        tol = 4 * math.hypot(se_t, se_own) + .005
        add(name, t, f'{own:.4f}', f'{tol:.4f}', deciding, abs(float(t) - own) <= tol + 1e-12, earlier)

    for text in CONTROLS + CELLS:
        t, r, ctl = target[text], res[text], text in CONTROLS
        e = first(text, 'pairs')
        add(f'{text}: pairs', t['pairs'], r['pairs'], 'exact', True, t['pairs'] == r['pairs'], e)
        for i, col in enumerate(COLS):
            key = ('obs_order' if col == 'order' else 'oe_order' if col == 'order_oe' else
                   'oe_step' if col == 'step_oe' else 'oe_' + col)
            e = first(text, key)
            e = f'{float(e):.4f}' if e else ''
            if col == 'order' and not ctl:
                add(f'{text}: order', t['val'][i], f"{r['val'][i]:.4f}", 'exact 2dp', True,
                    f"{r['val'][i]:.2f}" == t['val'][i], e)
            else:
                drawn(f'{text}: {col}', t['val'][i], r['val'][i], r['se_t'][i], r['se_own'][i], ctl, e)
        add(f'{text}: label', t['label'], r['label'], 'exact', ctl, t['label'] == r['label'], first(text, 'label'))
    for text, want in zip(CONTROLS, [True, False, True]):
        add(f'{text}: control passes', want, res[text]['passed'], 'exact', True, want == res[text]['passed'],
            first(text, 'control_pass'))
    failed = not all(res[c]['passed'] for c in CONTROLS)
    add('Verdict', 'control-failed', 'control-failed' if failed else 'controls pass', 'exact', True, failed,
        blind['keep', 'all', 'verdict'])

    # F419's exploratory ranges: both ends within the tolerance of the cell that sets them
    def ranged(name, lo, hi, idx):
        items = [(res[c]['val'][i], 4 * math.hypot(res[c]['se_t'][i], res[c]['se_own'][i]) + .005)
                 for c in CELLS for i in idx]
        a, b = min(items), max(items)
        add(name, f'{lo}-{hi}', f'{a[0]:.4f}-{b[0]:.4f}', f'{a[1]:.4f}/{b[1]:.4f}', False,
            abs(a[0] - lo) <= a[1] and abs(b[0] - hi) <= b[1])

    for c, v in zip(CELLS, [1.11, 1.14, 1.15, 1.14]):
        drawn(f'F419 {c}: crust suffix', f'{v:.2f}', res[c]['val'][4], res[c]['se_t'][4], res[c]['se_own'][4], False)
    ranged('F419 crust prefix range', 1.04, 1.06, [0])
    ranged('F419 mantle and core range', .99, 1.03, [1, 2, 3])
    ranged('F419 order O/E range', 1.00, 1.11, [7])
    for c, n, cov in zip(CELLS, [10346, 22020, 10232, 21853], ['92.4', '95.8', '92.3', '95.9']):
        add(f'T395 {c}: conforming tokens', n, res[c]['tokens'], 'exact', False, n == res[c]['tokens'],
            first(c, 'tokens'))
        add(f'T395 {c}: coverage %', cov, f"{res[c]['coverage']:.3f}", 'exact 1dp', False,
            f"{res[c]['coverage']:.1f}" == cov)
    with open(outdir / 'checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'T396', 'recount', 'tolerance', 'blind_pass', 'deciding', 'pass'])
        w.writerows(rows)

    for dec in (True, False):
        sub = [r for r in rows if (r[5] == 'yes') == dec]
        print('deciding' if dec else 'other', sum(r[6] == 'pass' for r in sub), 'of', len(sub), 'pass')
    for r in rows:
        if r[6] == 'FAIL':
            print('FAIL', r)
    for c in CONTROLS:
        r = res[c]
        print(c, 'share same label', r['share_label'], 'share control pass', r['share_pass'],
              'slots >= 1.2 per seed', dict(sorted(r['slots12'].items())), 'max', [round(x, 3) for x in r['hi']])

    # each unstated step turned back to the blind reading, one at a time
    steps = [('paragraph', 'Which loci are lines', 'paragraph (P) loci of pages named f<number>', 'every locus'),
             ('drop_nonalpha', 'Words with ?, apostrophe or @NNN;', 'removed from the line', 'kept, break the pair chain'),
             ('split_tags', 'Tags other than <-> (<~>)', 'deleted, joining the text', '<~> splits words'),
             ('by_frequency', "Odometer ring 'in order of use'", 'most used value first', 'order of first use'),
             ('first8', 'Copy-modify start', 'first 8 words drawn fresh', 'first word drawn fresh')]
    out = []
    for key, step, code, mine in steps:
        conv = dict(CODE, **{key: BLIND[key]})
        cells = cells_of(dl, conv)
        za = cells['Voynich ZL A']
        words = [w for l in za for w in l if w is not None]
        lengths = [len(l) for l in za]
        if key in ('by_frequency', 'first8'):
            name = 'Odometer' if key == 'by_frequency' else 'Copy-modify'
            rng = random.Random(f'code {name} 0')
            v = measure(generate(name, words, lengths, conv, rng), NG, rng)[1]
            rng = random.Random(f'code {name} 0')
            u = measure(generate(name, words, lengths, CODE, rng), NG, rng)[1]
            effect = f'{name} seed 0, order O/E {u[7]:.3f} -> {v[7]:.3f}, crust suffix {u[4]:.3f} -> {v[4]:.3f}'
        else:
            got = [rc.stats(cells[c])[0] for c in CELLS] + [sum(lengths) - len(lengths)]
            base = [res[c]['pairs'] for c in CELLS] + [res['Odometer']['pairs']]
            effect = 'pairs ZL A/ZL B/IT A/IT B/generators ' + '/'.join(map(str, base)) + ' -> ' + '/'.join(map(str, got))
        out.append([step, code, mine, effect])
    out.append(['Generator seeds', 'one run, seed 396 shared by generators and nulls', '40 seeds', 'same labels; independent columns misses its band in 1 of 40 seeds'])
    with open(outdir / 'unstated.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'reviewed code', 'blind reading', 'effect of the blind reading'])
        w.writerows(out)
    for r in out:
        print(r[0], '|', r[3])


main()
