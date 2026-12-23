"""T1485: recount T396 (slot carry-over to the next word) from its stated rule.
Usage: t1485_recount.py DL OUT.csv [voynich_shuffles gen_shuffles seeds]"""
import csv, math, random, re, sys
from collections import Counter

SLOTS = ['crust_prefix', 'mantle_prefix', 'core', 'mantle_suffix', 'crust_suffix']
CORE = {'k', 't', 'p', 'f', 'ckh', 'cth', 'cph', 'cfh'}
MANTLE = {'ch', 'sh', 'e'}
UNIT = re.compile('cfh|ckh|cph|cth|ch|sh|[a-z]')
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}


def parse(word):
    if not re.fullmatch('[a-z]+', word):
        return None
    units = UNIT.findall(word)
    kinds = ''.join('K' if u in CORE else 'M' if u in MANTLE else 'C' for u in units)
    cores = kinds.count('K')
    if cores == 1:
        m = re.fullmatch('(C*)(M*)(K)(M*)(C*)', kinds)
        if not m:
            return None
        return tuple(''.join(units[m.start(i):m.end(i)]) for i in (1, 2, 3, 4, 5))
    if cores:
        return None
    m = re.fullmatch('(C*)(M*)(C*)', kinds)
    if not m:
        return None
    a, b, c = (''.join(units[m.start(i):m.end(i)]) for i in (1, 2, 3))
    if b:
        return (a, '', '', b, c)
    return ('', '', '', '', a)


def load(path, loader):
    """{'A': [line, ...], 'B': [...]}, a line being a list of raw words."""
    out = {'A': [], 'B': []}
    lang = None
    for row in open(path, encoding='utf-8'):
        row = row.rstrip('\n')
        if row.startswith('#') or not row:
            continue
        head = re.match(r'<f[^.>,]+>', row)
        if head:
            m = re.search(r'\$L=([AB])', row)
            lang = m.group(1) if m else None
            continue
        m = re.match(r'<f[^>]*,[^>]*>\s*(.*)', row)
        if not m or not lang:
            continue
        text = re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>', '', m.group(1))
        text = re.sub(r'<[^>]*>', '.', text)
        text = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', text)
        text = re.sub(r'\{[^}]*\}', '', text) if loader == 'drop' else re.sub(r'[{}]', '', text)
        words = [w for w in re.split(r'[.,\s]+', text) if w]
        if words:
            out[lang].append(words)
    return out


def stats(lines):
    """lines: lists of slot tuples or None."""
    n = one = 0
    carry = [0] * 5
    trans = Counter()
    for line in lines:
        prev = None
        for w in line:
            if prev is not None and w is not None:
                n += 1
                diff = None
                nd = 0
                for i in range(5):
                    if prev[i] == w[i]:
                        carry[i] += 1
                    else:
                        nd += 1
                        diff = i
                if nd == 1:
                    one += 1
                    trans[diff, prev[diff], w[diff]] += 1
            prev = w
    best = {}
    for (slot, a, _), c in trans.items():
        if c > best.get((slot, a), 0):
            best[slot, a] = c
    order = sum(best.values()) / one if one else float('nan')
    return n, [c / n for c in carry] + [one / n, order]


def measure(lines, shuffles, rng):
    pairs, obs = stats(lines)
    work = [list(l) for l in lines]
    draws = [[] for _ in obs]
    for _ in range(shuffles):
        for l in work:
            rng.shuffle(l)
        for i, v in enumerate(stats(work)[1]):
            if v == v:
                draws[i].append(v)
    oe, cv = [], []
    for o, d in zip(obs, draws):
        mean = sum(d) / len(d) if d else 0.0
        if not mean:
            oe.append(float('nan'))
            cv.append(float('nan'))
            continue
        sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (len(d) - 1))
        oe.append(o / mean)
        cv.append(sd / mean)
    return pairs, obs, oe, cv


NAMES = ['carry_' + s for s in SLOTS] + ['step', 'order']


def label(oe, order):
    carry = oe[:5]
    if order >= .5 and oe[6] >= 1.5:
        return 'odometer-like'
    if sum(c >= 1.2 for c in carry) >= 3:
        return 'copy-like'
    if all(.9 <= c <= 1.1 for c in carry):
        return 'fresh choice'
    return 'undecided'


def control_pass(name, lab, oe):
    if name == 'Odometer':
        return lab == 'odometer-like'
    if name == 'Copy-modify':
        return lab == 'copy-like'
    return all(.9 <= v <= 1.1 for v in oe[:5] + [oe[6]])


def odometer(words, lengths):
    rings = [list(dict.fromkeys(w[i] for w in words)) for i in range(5)]
    pos = [0] * 5
    out = []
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


def copymodify(words, lengths, rng):
    cols = [[w[i] for w in words] for i in range(5)]
    hist, out = [], []
    for n in lengths:
        line = []
        for _ in range(n):
            if not hist:
                w = tuple(rng.choice(c) for c in cols)
            else:
                src = hist[-1] if rng.random() < .6 else rng.choice(hist[-9:-1] or hist)
                s = rng.randrange(5)
                w = src[:s] + (rng.choice(cols[s]),) + src[s + 1:]
            hist.append(w)
            line.append(w)
        out.append(line)
    return out


def independent(words, lengths, rng):
    cols = [[w[i] for w in words] for i in range(5)]
    return [[tuple(rng.choice(c) for c in cols) for _ in range(n)] for n in lengths]


def main():
    dl, outpath = sys.argv[1], sys.argv[2]
    nv, ng, seeds = (int(a) for a in sys.argv[3:6]) if len(sys.argv) > 3 else (2000, 200, 40)
    rows = [['loader', 'text', 'name', 'value', 'sd_or_cv', 'n']]
    for loader in ('keep', 'drop'):
        data = {}
        for ed, fn in FILES.items():
            raw = load(f'{dl}/ivtff/{fn}', loader)
            for lang in 'AB':
                text = f'Voynich {ed} {lang}'
                lines = [[parse(w) for w in l] for l in raw[lang]]
                data[text] = lines
                total = sum(len(l) for l in lines)
                ok = sum(w is not None for l in lines for w in l)
                pairs, obs, oe, cv = measure(lines, nv, random.Random(f'{loader} {text}'))
                rows += [[loader, text, 'lines', len(lines), '', ''], [loader, text, 'words', total, '', ''],
                         [loader, text, 'tokens', ok, '', ''], [loader, text, 'coverage', 100 * ok / total, '', ''],
                         [loader, text, 'pairs', pairs, '', '']]
                rows += [[loader, text, 'obs_' + k, v, '', ''] for k, v in zip(NAMES, obs)]
                rows += [[loader, text, 'oe_' + k, v, c, nv] for k, v, c in zip(NAMES, oe, cv)]
                rows.append([loader, text, 'label', label(oe, obs[6]), '', ''])
                print(loader, text, pairs, ok, total, [round(x, 3) for x in oe], round(obs[6], 3), flush=True)
        zl = data['Voynich ZL A']
        words = [w for l in zl for w in l if w is not None]
        lengths = [len(l) for l in zl]
        passes = []
        for name in ('Odometer', 'Copy-modify', 'Independent columns'):
            vals, labs, ok = [], [], []
            for seed in range(seeds):
                rng = random.Random(f'{loader} {name} {seed}')
                if name == 'Odometer':
                    lines = odometer(words, lengths)
                elif name == 'Copy-modify':
                    lines = copymodify(words, lengths, rng)
                else:
                    lines = independent(words, lengths, rng)
                pairs, obs, oe, _ = measure(lines, ng, rng)
                vals.append([pairs] + [obs[6]] + oe)
                lab = label(oe, obs[6])
                labs.append(lab)
                ok.append(control_pass(name, lab, oe))
            cols = list(zip(*vals))
            mean, sd = [], []
            for c in cols:
                m = sum(c) / len(c)
                mean.append(m)
                sd.append(math.sqrt(sum((x - m) ** 2 for x in c) / max(1, len(c) - 1)))
            names = ['pairs', 'obs_order'] + ['oe_' + k for k in NAMES]
            rows += [[loader, name, k, int(m) if k == 'pairs' else m, s, seeds] for k, m, s in zip(names, mean, sd)]
            lab = label(mean[2:], mean[1])
            good = control_pass(name, lab, mean[2:])
            passes.append(good)
            rows += [[loader, name, 'label', lab, '', ''],
                     [loader, name, 'control_pass', good, '', ''],
                     [loader, name, 'share_seeds_same_label', labs.count(lab) / seeds, '', seeds],
                     [loader, name, 'share_seeds_control_pass', sum(ok) / seeds, '', seeds]]
            print(loader, name, lab, good, sum(ok), [round(x, 3) for x in mean], [round(x, 3) for x in sd], flush=True)
        rows.append([loader, 'all', 'verdict', 'controls pass' if all(passes) else 'control-failed', '', ''])
    with open(outpath, 'w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    main()
