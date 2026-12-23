"""Independent recount of T834's gate. Usage: t1116_recount.py DL OUT [--set k=v ...]

No rho of the real (x, y) pairing is computed: every rho uses x permuted inside its stratum.
"""
import argparse
import csv
import math
import os
import random
import re
import sys
from operator import mul

READINGS = (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))
OPT = {
    'start': '@*',          # position markers that open a paragraph
    'words': 'findall',     # or 'chunk': a chunk counts only if wholly a-z
    'nolang': 'own',        # or 'drop': pages without $L
    'minwords': '10',
    'minstratum': '8',
    'frac': 'half',         # (rank-.5)/n; 'n': rank/n; 'n1': (rank-1)/(n-1)
    'cal': '400',           # calibration copies
    'copies': '1000',
    'draws': '10000',       # permutation draws per borderline call
    'sddraws': '100000',
    'seed': '1116',
    'pages': 'all',         # or 'rv': only f<n>r/v headers (drops fRos)
    'tags': 'space',        # <...> separates words; or 'join': deleted, its neighbors join
    'braces': 'split',      # or 'keep': {x} becomes x
    'emptyline': 'opens',   # or 'skip': a P line with no word opens nothing
    'calkind': 'realized',  # or 'expected': rho of the expected planted y
    'fixedc': '',           # skip calibration: ZL-short,ZL-long,IT-short,IT-long
    'call': 'full',         # or 'rho': the rho bar alone, no permutation p
}
# T834's reading, taken from scripts/t834_menzerath.py after the blind pass
T834 = {'pages': 'rv', 'tags': 'join', 'braces': 'keep', 'words': 'chunk', 'emptyline': 'skip',
        'frac': 'n1', 'calkind': 'expected', 'cal': '10'}


def below_normal():
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def words_of(text, opt):
    text = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', text)
    text = re.sub(r'<[^>]*>', '.' if opt['tags'] == 'space' else '', text)
    if opt['braces'] == 'keep':
        text = re.sub(r'\{([^}]*)\}', r'\1', text)
    if opt['words'] == 'findall':
        return re.findall(r'[a-z]+', text)
    return [w for w in re.split(r'[.,]', text) if re.fullmatch(r'[a-z]+', w)]


def glyphs(word):
    return len(re.findall(r'ch|sh|[a-z]', word))


def paragraphs(path, opt):
    """[page, first locus, I, L, word glyph lengths] per paragraph, file order."""
    out, page, meta, cur = [], None, {}, None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if line.startswith('#'):
                continue
            head = re.match(r'<(f[0-9A-Za-z]+)>(.*)', line)
            if head:
                page, cur = head.group(1), None
                if opt['pages'] == 'rv' and not re.fullmatch(r'f\d+[rv]\d?', page):
                    page = None
                meta = dict(re.findall(r'\$([A-Z])=([^\s>]+)', head.group(2)))
                continue
            loc = re.match(r'<(f[0-9A-Za-z]+)\.([^,>]+),(.)([A-Za-z])([0-9a-z]*)>\s*(.*)', line)
            if page is None or not loc or loc.group(4) != 'P':
                continue
            lengths = [glyphs(w) for w in words_of(loc.group(6), opt)]
            if not lengths and opt['emptyline'] == 'skip':
                continue
            if cur is None or loc.group(3) in opt['start']:
                cur = [page, loc.group(2), meta.get('I', '?'), meta.get('L', '?'), []]
                out.append(cur)
            cur[4].extend(lengths)
    return out


def strata_of(paras, opt):
    groups = {}
    for p in paras:
        if len(p[4]) < int(opt['minwords']) or (opt['nolang'] == 'drop' and p[3] == '?'):
            continue
        groups.setdefault((p[2], p[3]), []).append(p)
    keep = {k: v for k, v in groups.items() if len(v) >= int(opt['minstratum'])}
    drop = {k: len(v) for k, v in groups.items() if k not in keep}
    return keep, drop


def midranks2(values):
    """Twice the mid-rank of each value, so that it stays an integer."""
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = i + j + 2
        i = j + 1
    return out


def centered(values):
    n = len(values)
    return [r - (n + 1) for r in midranks2(values)]


class Stratum:
    def __init__(self, paras, opt):
        self.x = [len(p[4]) for p in paras]
        self.g = [sum(p[4]) for p in paras]
        self.long = [sum(1 for g in p[4] if g >= 2) for p in paras]
        self.n = len(paras)
        self.cx = centered(self.x)
        r2 = midranks2(self.x)
        if opt['frac'] == 'half':
            self.f = [(r / 2 - 0.5) / self.n for r in r2]
        elif opt['frac'] == 'n':
            self.f = [r / 2 / self.n for r in r2]
        else:
            self.f = [(r / 2 - 1) / (self.n - 1) for r in r2]
        self.sxx = sum(c * c for c in self.cx)


def pairs(strata, rng):
    """One permuted-x copy: per stratum the index order giving each paragraph its new x."""
    out = []
    for s in strata:
        idx = list(range(s.n))
        rng.shuffle(idx)
        out.append(idx)
    return out


def sums(strata, perm, ys):
    sxy = sxx = syy = 0
    cys = []
    for s, idx, y in zip(strata, perm, ys):
        cy = centered(y)
        cys.append(cy)
        sxy += sum(map(mul, [s.cx[i] for i in idx], cy))
        sxx += s.sxx
        syy += sum(c * c for c in cy)
    return sxy, sxx, syy, cys


def null_values(strata, cys, rng, draws):
    xs = [list(s.cx) for s in strata]
    for _ in range(draws):
        total = 0
        for x, cy in zip(xs, cys):
            rng.shuffle(x)
            total += sum(map(mul, x, cy))
        yield total


def p_ok(strata, cys, sxy, sign, rng, draws):
    """(1 + hits) / (draws + 1) <= .05, exactly."""
    limit = (draws + 1) // 20 - 1
    target = sign * sxy
    hits = 0
    for v in null_values(strata, cys, rng, draws):
        if sign * v >= target:
            hits += 1
            if hits > limit:
                return False
    return True


def over_bar(sxy, sxx, syy, sign):
    return sign * sxy > 0 and 400 * sxy * sxy >= 9 * sxx * syy


def is_call(strata, cys, sxy, sxx, syy, sign, rng, opt):
    """sign -1: rho <= -.15 with p_neg <= .05; sign +1: the mirror."""
    if not over_bar(sxy, sxx, syy, sign):
        return False
    # past |rho| .16 the one-sided p is under .04, over 7 Monte Carlo sd below .05 at 10,000 draws
    if opt['call'] == 'rho' or sxy * sxy > 0.16 ** 2 * sxx * syy:
        return True
    return p_ok(strata, cys, sxy, sign, rng, int(opt['draws']))


def planted_y(strata, perm, c, sign, rng):
    ys = []
    for s, idx in zip(strata, perm):
        y = []
        for j in range(s.n):
            p = c * s.f[idx[j]]
            k = s.long[j] if sign < 0 else len_words[id(s)][j]
            hits = 0
            for _ in range(k):
                if rng.random() < p:
                    hits += 1
            y.append((s.g[j] + sign * hits) / len_words[id(s)][j])
        ys.append(y)
    return ys


len_words = {}


def calibrate(strata, sign, label, opt):
    """c whose mean realized rho over fixed calibration copies is sign * .20."""
    copies = int(opt['cal'])

    def mean_rho(c):
        total = 0.0
        for i in range(copies):
            rng = random.Random(f"{opt['seed']}:{label}:cal:{i}")
            perm = pairs(strata, rng)
            if opt['calkind'] == 'expected':
                ys = [[(s.g[j] + sign * c * s.f[idx[j]] * (s.long[j] if sign < 0 else s.x[j])) / s.x[j]
                       for j in range(s.n)] for s, idx in zip(strata, perm)]
            else:
                ys = planted_y(strata, perm, c, sign, rng)
            sxy, sxx, syy, _ = sums(strata, perm, ys)
            total += sxy / math.sqrt(sxx * syy)
        return total / copies

    lo, hi = 0.0, 1.0
    top = mean_rho(hi)
    if sign * top < 0.20:
        return hi, top
    for _ in range(12):
        mid = (lo + hi) / 2
        if sign * mean_rho(mid) < 0.20:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, mean_rho((lo + hi) / 2)


def run(dl, out, opt):
    os.makedirs(out, exist_ok=True)
    rows = {'counts': [], 'paragraphs': [], 'gates': [], 'nullsd': []}
    for reading, name in READINGS:
        paras = paragraphs(os.path.join(dl, name), opt)
        keep, drop = strata_of(paras, opt)
        keys = sorted(keep)
        strata = []
        for k in keys:
            s = Stratum(keep[k], opt)
            len_words[id(s)] = s.x
            strata.append(s)
        for k in sorted(set(keep) | set(drop)):
            n = len(keep[k]) if k in keep else drop[k]
            rows['counts'].append([reading, f'{k[0]}|{k[1]}', n, 'kept' if k in keep else 'dropped'])
        rows['counts'].append([reading, 'total', sum(s.n for s in strata), 'kept'])
        for k in keys:
            for p in keep[k]:
                rows['paragraphs'].append([reading, p[0], p[1], f'{k[0]}|{k[1]}', len(p[4]), sum(p[4])])
        if opt['copies'] == '0':
            continue

        ys = [[g / w for g, w in zip(s.g, s.x)] for s in strata]
        cys = [centered(y) for y in ys]
        sxx = sum(s.sxx for s in strata)
        syy = sum(c * c for cy in cys for c in cy)
        root = math.sqrt(sxx * syy)
        exact = math.sqrt(sum(s.sxx * sum(c * c for c in cy) / (s.n - 1)
                              for s, cy in zip(strata, cys)) / (sxx * syy))
        rng = random.Random(f"{opt['seed']}:{reading}:sd")
        n = int(opt['sddraws'])
        total = squares = low = high = 0
        for v in null_values(strata, cys, rng, n):
            total += v
            squares += v * v
            low += v < 0 and 400 * v * v >= 9 * sxx * syy
            high += v > 0 and 400 * v * v >= 9 * sxx * syy
        sd = math.sqrt(squares / n - (total / n) ** 2) / root
        rows['nullsd'].append([reading, f'{exact:.6f}', f'{sd:.6f}', n, f'{low / n:.5f}', f'{high / n:.5f}'])

        copies = int(opt['copies'])
        rng = random.Random(f"{opt['seed']}:{reading}:scramble")
        prng = random.Random(f"{opt['seed']}:{reading}:scramble:p")
        calls = [0, 0]
        bar_only = 0
        swaps = 0
        for _ in range(copies):
            perm = pairs(strata, rng)
            sxy, sxx, syy, cy = sums(strata, perm, ys)
            swaps += sum(sum(map(mul, [-s.cx[i] for i in idx], c))
                         for s, idx, c in zip(strata, perm, cy)) == -sxy
            bar_only += over_bar(sxy, sxx, syy, -1) or over_bar(sxy, sxx, syy, 1)
            for k, sign in enumerate((-1, 1)):
                calls[k] += is_call(strata, cy, sxy, sxx, syy, sign, prng, opt)
        rows['gates'].append([reading, 'swap', swaps, copies, 'pass' if swaps == copies else 'FAIL', '', '', '', ''])
        hits = sum(calls)
        rows['gates'].append([reading, 'scramble', hits, '<= 70', 'pass' if hits <= 70 else 'FAIL',
                              '', f'{calls[0]}', f'{calls[1]}', bar_only])
        for gate, sign in (('plant-short', -1), ('plant-long', 1)):
            label = f'{reading}:{gate}'
            if opt['fixedc']:
                c = float(opt['fixedc'].split(',')[2 * (reading == 'IT2a') + (sign > 0)])
                mean = float('nan')
            else:
                c, mean = calibrate(strata, sign, label, opt)
            rng = random.Random(f"{opt['seed']}:{label}")
            prng = random.Random(f"{opt['seed']}:{label}:p")
            hits = bar_only = 0
            rhos = 0.0
            for _ in range(copies):
                perm = pairs(strata, rng)
                sxy, sxx, syy, cy = sums(strata, perm, planted_y(strata, perm, c, sign, rng))
                rhos += sxy / math.sqrt(sxx * syy)
                bar_only += over_bar(sxy, sxx, syy, sign)
                hits += is_call(strata, cy, sxy, sxx, syy, sign, prng, opt)
            rows['gates'].append([reading, gate, hits, '>= 800', 'pass' if hits >= 800 else 'FAIL',
                                  f'{c:.5f}', f'{mean:.5f}', f'{rhos / copies:.5f}', bar_only])
            print(reading, gate, hits, f'c={c:.4f}', flush=True)
        print(reading, 'scramble', sum(calls), 'sd', f'{exact:.5f}', flush=True)

    heads = {'counts': ['reading', 'stratum', 'paragraphs', 'status'],
             'paragraphs': ['reading', 'page', 'first_line', 'stratum', 'words', 'glyphs'],
             'gates': ['reading', 'gate', 'calls', 'bar', 'result', 'c',
                       'cal_mean_rho_or_neg_calls', 'copy_mean_rho_or_pos_calls', 'rho_bar_only'],
             'nullsd': ['reading', 'exact_sd', 'drawn_sd', 'draws', 'p_le_-.15', 'p_ge_+.15']}
    for key, head in heads.items():
        with open(os.path.join(out, key + '.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(head)
            w.writerows(rows[key])
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('dl')
    ap.add_argument('out')
    ap.add_argument('--set', action='append', default=[])
    a = ap.parse_args(argv)
    opt = dict(OPT)
    for kv in a.set:
        k, v = kv.split('=', 1)
        if k == 'preset' and v == 't834':
            opt.update(T834)
            continue
        if k not in opt:
            sys.exit(f'unknown option {k}')
        opt[k] = v
    below_normal()
    run(a.dl, a.out, opt)


if __name__ == '__main__':
    main()
