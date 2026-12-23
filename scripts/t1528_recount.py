"""T1528: independent recount of T692 (items 6 and 10 by hand). Plan: results/t1528/plan.md.
Usage: python3 -B t1528_recount.py DL OUT.json"""
import json, math, random, re, sys
from collections import Counter

GLYPH = re.compile('cth|ckh|cph|cfh|ch|sh|.')
GROUPS = ('all', '1', '2', '3', '5', 'A-1')


def pages_of(path):
    meta, lines = {}, []
    for raw in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if m:
            meta[m[1]] = dict(re.findall(r'\$(\w)=(\S+?)(?=\s|$)', m[2]))
            continue
        m = re.match(r'<(f\w+)\.\d+\w?,.P\w[^>]*>\s*(.*)', raw.rstrip())
        if m:
            lines.append((m[1], m[2]))
    return meta, lines


def clean(text):
    text = re.sub(r'<![^>]*>', '', text)
    text = re.sub(r'<->|<~>', '.', text)
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    return [tuple(GLYPH.findall(w)) for w in re.split(r'[.,\s]+', text) if re.fullmatch('[a-z]+', w)]


def load(dl, name, hand_of):
    meta, raw = pages_of(f'{dl}/ivtff/{name}')
    out = []
    for page, text in raw:
        lang = meta.get(page, {}).get('L')
        if not re.fullmatch(r'f\d+[rv]\d?', page) or lang not in ('A', 'B'):
            continue
        words = clean(text)
        if words:
            out.append((page, lang, hand_of.get(page), words))
    return out


def group(lines, g):
    if g == 'all':
        return lines
    if g == 'A-1':
        return [l for l in lines if l[1] == 'A' and l[2] not in ('1', None, '@')]
    return [l for l in lines if l[2] == g]


def by_page(lines):
    pages = []
    for l in lines:
        if not pages or pages[-1][0] != l[0]:
            pages.append((l[0], []))
        pages[-1][1].append(l[3])
    return [p for _, p in pages]


def cover(upper, start):
    pos, k = 0, None
    for i, w in enumerate(upper):
        if pos <= start:
            k = i
        pos += len(w) + 1
    return k if start < pos - 1 else None


def pairs(pages):
    """For each d, strata of (lower first glyphs, upper first glyphs)."""
    res = {-2: {}, 0: {}, 2: {}}
    for p, lines in enumerate(pages):
        for i in range(1, len(lines)):
            up, low = lines[i - 1], lines[i]
            start = 0
            for j, w in enumerate(low):
                k = cover(up, start) if j else None
                start += len(w) + 1
                if k is None:
                    continue
                key = (p, min(4, 5 * j // len(low)), i % 2)
                for d in res:
                    if 0 <= k + d < len(up):
                        a, b = res[d].setdefault(key, ([], []))
                        a.append(w[0])
                        b.append(up[k + d][0])
    return res


def moments(strata):
    """Observed matches, permutation mean and variance, pair count."""
    obs = mean = var = n_all = 0
    for low, up in strata.values():
        n = len(low)
        n_all += n
        obs += sum(a == b for a, b in zip(low, up))
        A, B = Counter(low), Counter(up)
        match = sum(A[g] * B[g] for g in sorted(A))
        mean += match / n
        if n > 1:
            total = match / n ** 2
            s = 0.0
            for g in sorted(A):
                for h in sorted(B):
                    dev = (g == h) - B[g] / n - A[h] / n + total
                    s += A[g] * B[h] * dev * dev
            var += s / (n - 1)
    return obs, mean, var, n_all


def item6(pages):
    m = {d: moments(s) for d, s in pairs(pages).items()}
    oe = {d: v[0] / v[1] for d, v in m.items()}
    obs, mean, var, n = m[0]
    peak = oe[0] - (oe[-2] + oe[2]) / 2
    z0 = (obs - mean) / math.sqrt(var)
    return {'n': n, 'oe0': oe[0], 'oe_m2': oe[-2], 'oe_p2': oe[2], 'peak': peak, 'z0': z0,
            'positive': peak >= .05 and z0 >= 4,
            'rel': {str(d): math.sqrt(v[2]) / v[1] for d, v in m.items()}}


def windows(words, rng, count=200, size=150):
    if len(words) <= size:
        return None
    vals = []
    for _ in range(count):
        s = rng.randrange(len(words) - size + 1)
        win = words[s:s + size]
        every = Counter(g for w in win for g in w)
        final = Counter(w[-1] for w in win)
        vals.append(sum(final[w[-1]] / every[w[-1]] for w in win) / size)
    mean = sum(vals) / count
    return mean, math.sqrt(sum((v - mean) ** 2 for v in vals) / (count - 1))


def quantiles(vals):
    """2.5 and 97.5 points with their standard errors."""
    v = sorted(vals)
    n = len(v)
    out = []
    for q in (.025, .975):
        i = round(q * (n - 1))
        lo, hi = max(0, i - n // 100 - 1), min(n - 1, i + n // 100 + 1)
        dens = (hi - lo) / n / max(v[hi] - v[lo], 1e-9)
        out.append((v[i], math.sqrt(q * (1 - q) / n) / dens))
    return out


def item10(lines, boot):
    layouts = {}
    for lang in 'AB':
        pages = by_page([l for l in lines if l[1] == lang])
        words = [w for p in pages for line in p for w in line if len(w) > 1]
        r = windows(words, random.Random(402))
        if r:
            rng = random.Random(10)
            res = []
            for _ in range(boot):
                sample = [w for p in rng.choices(pages, k=len(pages)) for line in p for w in line if len(w) > 1]
                b = windows(sample, random.Random(402))
                if b:
                    res.append(b[0])
            layouts[lang] = {'words': len(words), 'value': r[0], 'sd': r[1], 'boot': quantiles(res)}
    low = min(layouts, key=lambda k: layouts[k]['value'])
    return {'layouts': layouts, 'low': low, 'value': layouts[low]['value'],
            'positive': layouts[low]['value'] >= .777}


def shuffle_base(pages, rng):
    out = []
    for lines in pages:
        new = [list(l) for l in lines]
        slots = {}
        for i, l in enumerate(lines):
            for j in range(1, len(l)):
                slots.setdefault(min(4, 5 * j // len(l)), []).append((i, j))
        for key in sorted(slots):
            words = [lines[i][j] for i, j in slots[key]]
            rng.shuffle(words)
            for (i, j), w in zip(slots[key], words):
                new[i][j] = w
        out.append(new)
    return out


def plant(pages, frac, rng):
    out = []
    for lines in pages:
        new = [list(l) for l in lines]
        flat = [(i, j) for i, l in enumerate(new) for j in range(1, len(l))]
        for n, (i, j) in enumerate(flat):
            if i == 0:
                continue
            start = sum(len(w) + 1 for w in new[i][:j])
            k = cover(new[i - 1], start)
            if k is None or new[i][j][0] == new[i - 1][k][0] or rng.random() >= frac:
                continue
            g = new[i - 1][k][0]
            later = [(a, b) for a, b in flat[n + 1:] if new[a][b][0] == g]
            if later:
                a, b = rng.choice(later)
                new[i][j], new[a][b] = new[a][b], new[i][j]
        out.append(new)
    return out


def calibrate(bases, targets):
    out = {}
    base_peaks = [item6(b)['peak'] for _, b in bases]
    for kind, target in targets.items():
        def added(frac):
            return [item6(plant(b, frac, random.Random(s)))['peak'] - p for (s, b), p in zip(bases, base_peaks)]
        lo, hi = 0.0, 1.0
        for _ in range(12):
            mid = (lo + hi) / 2
            if sum(added(mid)) / 3 < target:
                lo = mid
            else:
                hi = mid
        each = added(hi)
        singles = []
        for k, (s, b) in enumerate(bases):
            a, z = 0.0, 1.0
            for _ in range(12):
                mid = (a + z) / 2
                if item6(plant(b, mid, random.Random(s)))['peak'] - base_peaks[k] < target:
                    a = mid
                else:
                    z = mid
            singles.append(z)
        out[kind] = {'frac': hi, 'frac_se': sd(singles) / math.sqrt(3), 'added': sum(each) / 3,
                     'added_se': sd(each) / math.sqrt(3)}
    return out


def sd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def gate(pages, pooled_peak):
    bases = [(s, shuffle_base(pages, random.Random(s))) for s in (691000, 691001, 691002)]
    cal = calibrate(bases, {'half': pooled_peak / 2, 'full': pooled_peak})
    runs = {'neg': [], 'half': [], 'full': []}
    for i in range(20):
        base = shuffle_base(pages, random.Random(692000 + i))
        for kind in runs:
            text = base
            if kind != 'neg':
                text = plant(base, cal[kind]['frac'], random.Random((693000 if kind == 'half' else 694000) + i))
            r = item6(text)
            runs[kind].append((r['peak'], r['z0'], r['positive']))
    out = {'cal': cal}
    for kind, v in runs.items():
        out[kind] = {'found': sum(r[2] for r in v), 'peak': sum(r[0] for r in v) / 20, 'peak_sd': sd([r[0] for r in v]),
                     'z0': sum(r[1] for r in v) / 20, 'z0_sd': sd([r[1] for r in v])}
    return out


def main(dl, out):
    zl_meta, _ = pages_of(f'{dl}/ivtff/ZL3b-n.txt')
    hand_of = {p: m.get('H') for p, m in zl_meta.items()}
    res = {}
    for reading, name in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        lines = load(dl, name, hand_of)
        res[reading] = {}
        for g in GROUPS:
            sub = group(lines, g)
            pages = by_page(sub)
            words = [w for l in sub for w in l[3]]
            r = {'lines': len(sub), 'words': len(words), 'words2': sum(len(w) > 1 for w in words), 'pages': len(pages),
                 'langs': sorted({l[1] for l in sub}), 'item6': item6(pages), 'item10': item10(sub, 200)}
            rng = random.Random(6)
            r['item6']['boot'] = quantiles([item6(rng.choices(pages, k=len(pages)))['peak'] for _ in range(1000)])
            if g != 'all' and len(sub) >= 50:
                r['gate'] = gate(pages, res[reading]['all']['item6']['peak'])
            res[reading][g] = r
            print(reading, g, r['lines'], r['words'], r['item6']['n'], round(r['item6']['peak'], 4),
                  round(r['item6']['z0'], 2), round(r['item10']['value'], 4), flush=True)
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
