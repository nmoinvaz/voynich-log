"""Exploratory, run after the results. Replays T770's gate draw order (Random(770), its swap choice)
with this recount's units and exact p, then repeats its plant on other seeds.
Usage: t1328_explore.py IVTFF_DIR OUT.json"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1328_recount as R

def swaps(up, low):
    out = {1: [], 2: []}
    for i in range(len(up)):
        for j in range(i + 1, len(up)):
            if low[i] == low[j]:
                continue
            g = (R.hit(up[i], low[j]) + R.hit(up[j], low[i])) - (R.hit(up[i], low[i]) + R.hit(up[j], low[j]))
            if g > 0:
                out[g].append((i, j))
    return out

def run(units, seed, skip_null):
    pages = {}
    for i, u in enumerate(units):
        pages.setdefault(u['page'], []).append(i)
    keys = sorted(pages)
    lows0 = [u['low'] for u in units]
    ups = [u['u2'] for u in units]
    n = len(units)
    st, cst = R.strata(units, False), R.strata(units, True)
    E = sum(R.expect(units, 'u2', st))
    pdist = R.exact_dist(units, lows0, 'u2', st)
    rng = random.Random(seed)
    def shuffle(lows):
        out = lows[:]
        for k in keys:
            v = [lows[i] for i in pages[k]]
            rng.shuffle(v)
            for i, x in zip(pages[k], v):
                out[i] = x
        return out
    sizes = [len(s) for s in sorted(cst, key=lambda s: (units[s[0]]['page'], units[s[0]]['u1']))]
    def consume(strata_sizes):
        # the reviewed gate draws every class-held null from the same generator
        below = rng._randbelow
        for _ in range(R.DRAWS):
            for m in strata_sizes:
                for i in range(m, 1, -1):
                    below(i)
    if not skip_null:
        for _ in range(R.DRAWS):
            shuffle(lows0)
    fresh = [shuffle(lows0) for _ in range(20)]
    if not skip_null:
        for lows in fresh:
            t = sum(map(R.hit, ups, lows))
            if R.tail(pdist, t) < .05 and t > E:
                consume(sizes)
    res = []
    for lows in fresh:
        goal = sum(rng.random() < min(1.0, 1.31 * E / n) for _ in range(n))
        have = sum(map(R.hit, ups, lows))
        col = {k: [lows[i] for i in pages[k]] for k in keys}
        up = {k: [ups[i] for i in pages[k]] for k in keys}
        cache = {k: swaps(up[k], col[k]) for k in keys}
        while have < goal:
            room = goal - have
            weights = [len(cache[k][1]) + (len(cache[k][2]) if room >= 2 else 0) for k in keys]
            tot = sum(weights)
            if not tot:
                break
            pick = rng.randrange(tot)
            for k, w in zip(keys, weights):
                if pick < w:
                    break
                pick -= w
            pool = [(1, x) for x in cache[k][1]] + ([(2, x) for x in cache[k][2]] if room >= 2 else [])
            g, (i, j) = pool[pick]
            b = col[k]
            b[i], b[j] = b[j], b[i]
            cache[k] = swaps(up[k], b)
            have += g
        new = lows[:]
        for k in keys:
            for i, x in zip(pages[k], col[k]):
                new[i] = x
        ce = 0.0
        for s in cst:
            cnt = {}
            for i in s:
                cnt[new[i]] = cnt.get(new[i], 0) + 1
            ce += sum(cnt.get(b, 0) for i in s for b in R.SUCC.get(ups[i], ())) / len(s)
        pp = R.tail(pdist, have)
        pc = R.tail(R.exact_dist(units, new, 'u2', cst), have)
        page = pp < .05 and have > E
        if page and not skip_null:
            consume(sizes)
        res.append(dict(goal=goal, planted=have, p_page=pp, p_class=pc, page=page, both=page and pc < .05 and have > ce))
    return res

def main():
    opts = R.CONVENTIONS
    out = {}
    for name, fn in R.READINGS.items():
        paras, lang = R.paragraphs(os.path.join(sys.argv[1], fn), opts)
        units, _ = R.units_of(paras, lang, opts)
        replay = run(units, 770, False)
        other = [c for seed in range(1, 11) for c in run(units, seed, True)]
        def tally(x):
            return dict(copies=len(x), page=sum(c['page'] for c in x), both=sum(c['both'] for c in x),
                        planted_mean=sum(c['planted'] for c in x) / len(x))
        out[name] = dict(replay=tally(replay), replay_copies=replay, other_seeds=tally(other),
                         both_by_seed=[sum(c['both'] for c in other[i:i + 20]) for i in range(0, 200, 20)])
        print(name, out[name]['replay'], out[name]['other_seeds'], out[name]['both_by_seed'])
    with open(sys.argv[2], 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')

main()
