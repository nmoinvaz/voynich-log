"""T665 recount under the reviewed code's convention. Usage: DL_DIR REPO_DIR OUT_JSON"""
import json, math, sys
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from random import Random
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1350_core import Table, blockdist, bh, classes, code, convolve, kind, observed, shuffled, test
from t1350_load import manuscripts, readings

def middle_sorted(blocks):
    return [b[:2] + sorted(b[2:-1]) + b[-1:] if len(b) > 4 else list(b) for b in blocks]

def pick(weights, rng):
    r = rng.random() * sum(weights)
    for i, w in enumerate(weights):
        r -= w
        if r < 0:
            return i
    return max(i for i, w in enumerate(weights) if w)

def completions(prev, na, nb, no, last, k):
    """Share of arrangements of what is left that give k more (a above b)."""
    if k < 0:
        return 0.0
    if not (na or nb or no):
        return float(k == (prev == 0 and last == 1))
    d = blockdist(2, prev, last, na, nb, no)
    return d[k] if k < len(d) else 0.0

def arrange(f1, last, left, k, rng):
    """Uniform middle arrangement of kinds with exactly k adjacencies counted from f1 to last."""
    left, prev, out = list(left), f1, []
    while sum(left):
        total, w = sum(left), [0.0, 0.0, 0.0]
        for x in range(3):
            if left[x]:
                share = left[x] / total
                left[x] -= 1
                w[x] = share * completions(x, *left, last, k - (prev == 0 and x == 1))
                left[x] += 1
        x = pick(w, rng)
        k -= prev == 0 and x == 1
        left[x] -= 1
        out.append(x)
        prev = x
    return out

def plant_setup(blocks, a, b, goal):
    const, sel = 0, []
    for i, blk in enumerate(blocks):
        if len(blk) <= 4:
            const += sum(x == a and y == b for x, y in zip(blk, blk[1:]))
            continue
        k3 = [kind(o, a, b) for o in blk]
        mid = [k3[2:-1].count(x) for x in range(3)]
        sel.append((i, k3[0], k3[1], k3[-1], mid, blockdist(k3[0], k3[1], k3[-1], *mid)))
    tails = [[1.0]]
    for s in reversed(sel):
        tails.append(convolve(tails[-1], s[5]))
    return goal - const, sel, tails[::-1]

def planted(blocks, a, b, setup, rng):
    need, sel, tails = setup
    text = shuffled(blocks, rng)
    for n, (i, f0, f1, last, mid, d) in enumerate(sel):
        rest_dist = tails[n + 1]
        w = [p * rest_dist[need - k] if 0 <= need - k < len(rest_dist) else 0.0 for k, p in enumerate(d)]
        k = pick(w, rng)
        need -= k
        kinds = arrange(f1, last, mid, k - (f0 == 0 and f1 == 1), rng)
        t = text[i]
        others = iter(o for o in t[2:-1] if o != a and o != b)
        text[i] = t[:2] + [a if x == 0 else b if x == 1 else next(others) for x in kinds] + t[-1:]
    assert need == 0
    return text

def gate(table, blocks):
    rng = Random(658)
    detected = {}
    for pair in table.pairs:
        a, b = pair
        goal = int(table.mean[pair] * Fraction(17, 10) + Fraction(1, 2))
        hits = 0
        if goal <= table.support(pair):
            setup = plant_setup(blocks, a, b, goal)
            for _ in range(20):
                obs = observed(planted(blocks, a, b, setup, rng))
                assert obs[pair] == goal
                p = table.p(pair, goal)
                cut = bh(table.p(k, obs[k]) for k in table.pairs)
                hits += p <= cut and goal > table.mean[pair]
        detected[pair] = hits
    rng = Random(665)
    clean = sum(bh(table.p(k, obs[k]) for k in table.pairs) < 0
                for obs in (observed(shuffled(blocks, rng)) for _ in range(20)))
    return detected, clean

def rows_of(table, text):
    rows, exc, dfc = test(table, text)
    for r in rows:
        r['mean'] = float(r['mean'])
    best = min(rows, key=lambda r: r['p'])
    return {'pairs': rows, 'excess': len(exc), 'deficits': len(dfc),
            'kept': sum(not r['displaced'] for r in dfc),
            'displaced': [list(r['pair']) for r in dfc if r['displaced']],
            'raw05': sum(r['p'] < .05 for r in rows), 'min_p': best['p'], 'min_pair': list(best['pair']),
            'min_oe': best['obs'] / best['mean']}

def det_list(detected):
    return [[list(k), v] for k, v in detected.items()]

def summary(det):
    return sum(v >= 16 for v in det.values())

def main(dl, repo, out):
    result = {'texts': {}, 'voynich': {}}
    for key, raw in manuscripts(dl).items():
        top = classes(raw)
        text = code(raw, top)
        hidden = middle_sorted(text)
        table = Table(hidden)
        detected, clean = gate(table, hidden)
        passed = clean >= 18 and summary(detected) >= 16
        entry = {'blocks': len(text), 'lines': sum(map(len, text)), 'classes': top,
                 'eligible': len(table.pairs), 'clean': clean, 'powered': summary(detected),
                 'passed': passed, 'detected': det_list(detected)}
        if passed:  # observed order is scored only for texts through the gate
            entry['observed'] = rows_of(table, text)
        result['texts'][key] = entry
        print(key, entry['blocks'], entry['lines'], entry['eligible'], clean, entry['powered'],
              entry.get('observed', {}).get('excess'), flush=True)
    data = readings(dl, repo / 'results/t442/t442b_tables.json')
    zl = data['ZL3b']
    hidden = middle_sorted(zl)
    ztab = Table(hidden)
    detected, clean = gate(ztab, hidden)
    v = result['voynich']
    v.update(blocks=len(zl), lines=sum(map(len, zl)), eligible=len(ztab.pairs), clean=clean,
             powered=summary(detected), detected=det_list(detected))
    v['baseline'] = {n: [sum(observed(t)[e] for e in [pair]) for pair in (('q', 'C'), ('C', 'q'))]
                     for n, t in data.items()}
    for name, text in data.items():
        # The pair list is ZL's; each reading gets its own exact tables.
        tb = Table(middle_sorted(text))
        tb.pairs = ztab.pairs
        for a, b in tb.pairs:
            if (a, b) not in tb.mean:
                tb.mean[a, b] = Table.expect(text, a, b)
                tb.build(middle_sorted(text), a, b)
        v[name] = rows_of(tb, text)
    signs = []
    for name in ('ZL3b', 'GC2a'):
        signs.append({tuple(r['pair']): ((1 if r['obs'] > r['mean'] else -1), r.get('displaced', False))
                      for r in v[name]['pairs'] if r['passed']})
    same = [k for k in signs[0] if k in signs[1] and signs[0][k][0] == signs[1][k][0]]
    v['same_before'] = len(same)
    v['replicated'] = sum(not signs[0][k][1] and not signs[1][k][1] for k in same)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n')
    print('ZL3b', v['eligible'], v['powered'], v['ZL3b']['excess'], v['replicated'])

if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
