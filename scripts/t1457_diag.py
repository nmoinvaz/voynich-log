"""T1457 diagnostics, not judged. Usage: t1457_diag.py DL_IVTFF replay|long|toggles
replay  : draw in the reviewed code's order from its seed, to test that only the draws differ
long    : 20,000 control draws per cell under a 1457 seed, and the chance a 200-draw run passes
toggles : flip each unstated convention and count the printed exact values that change"""
import math, random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1457_recount as R  # noqa: E402

LONG = 20000


def setup(dl):
    out = {}
    for tag, name in R.FILES.items():
        tokens = R.finals(R.parse(Path(dl) / name, R.CONV), R.CONV)
        for c in R.CELLS:
            out[tag, c] = [t for t in tokens if t['lang'] in R.CELLS[c]]
    return out


class Cell:
    def __init__(self, tokens, name):
        self.layouts = R.CELLS[name]
        self.cands = R.candidates(tokens, R.CONV)
        self.models = {l: R.Models([t for t in tokens if t['lang'] == l], self.cands[l], R.CONV) for l in self.layouts}
        self.common = sorted(set.intersection(*[set(self.cands[l]) for l in self.layouts]))
        self.g = [t for t in tokens if t['final'] == 'g']
        self.need = Counter(t['lang'] for t in self.g)
        self.ref = {l: {x: [t for t in tokens if t['lang'] == l and t['final'] == x] for x in self.cands[l]}
                    for l in self.layouts}

    def plant(self, source, rng):
        drawn = [t for l, k in self.need.items() for t in rng.sample(source(l), min(k, len(source(l))))]
        for t in drawn:
            self.models[t['lang']].add(t, -1)
        s = R.score(drawn, self.models, self.common)
        for t in drawn:
            self.models[t['lang']].add(t, 1)
        return R.best(s, drawn, self.models), s

    def own(self, l):
        return [t for c in self.cands[l] if c != 'm' for t in self.ref[l][c]]


def replay(cells):
    rng = random.Random(4211)
    for (tag, name), tokens in cells.items():
        c = Cell(tokens, name)
        hits, bars = Counter(), []
        for _ in range(R.DRAWS):
            who, s = c.plant(lambda l: c.ref[l]['m'], rng)
            hits['plant'] += who == 'm'
            bars.append(s['m'])
            x = rng.choice([k for k in c.common if k != 'm'])
            who, _ = c.plant(lambda l: c.ref[l][x], rng)
            hits['other'] += who == 'm'
            hits['true'] += who == x
            who, _ = c.plant(c.own, rng)
            hits['own'] += who == 'm'
        winner = R.best(R.score(c.g, c.models, c.common), c.g, c.models)
        pages = {}
        for t in c.g:
            pages.setdefault(t['page'], []).append(t)
        keys, wins = list(pages), 0
        for _ in range(R.BOOT):
            sample = [t for k in (rng.choice(keys) for _ in keys) for t in pages[k]]
            wins += R.best(R.score(sample, c.models, c.common), sample, c.models) == winner
        print('%s %-3s plant %.2f bar %.2f other %.2f (true %.2f) own %.2f support %.2f' % (
            tag, name, hits['plant'] / R.DRAWS, R.percentile(bars, .05, False), hits['other'] / R.DRAWS,
            hits['true'] / R.DRAWS, hits['own'] / R.DRAWS, wins / R.BOOT), flush=True)


def tail(n, p, k):
    """P(Binomial(n, p) <= k)."""
    return math.fsum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def long(cells):
    for (tag, name), tokens in cells.items():
        c = Cell(tokens, name)
        rng = random.Random('1457:%s:%s:long' % (tag, name))
        hits, bars = Counter(), []
        for _ in range(LONG):
            who, s = c.plant(lambda l: c.ref[l]['m'], rng)
            hits['plant'] += who == 'm'
            bars.append(s['m'])
            x = rng.choice([k for k in c.common if k != 'm'])
            hits['other'] += c.plant(lambda l: c.ref[l][x], rng)[0] == 'm'
            hits['own'] += c.plant(c.own, rng)[0] == 'm'
        p = {k: hits[k] / LONG for k in ('plant', 'other', 'own')}
        ok = (1 - tail(R.DRAWS, p['plant'], 159)) * tail(R.DRAWS, p['other'], 20) * tail(R.DRAWS, p['own'], 40)
        print('%s %-3s plant %.4f bar %.3f other %.4f own %.4f P(pass at %d draws) %.4f' % (
            tag, name, p['plant'], R.percentile(bars, .05, False), p['other'], p['own'], R.DRAWS, ok), flush=True)


def exact_values(res):
    out = {}
    for tag in R.FILES:
        for c, v in res[tag]['cells'].items():
            out[tag, c, 'n'] = v['n']
            out[tag, c, 'll'] = ' '.join('%s %.2f' % kv for kv in list(v['ll'].items())[:4])
            out[tag, c, 'll_m'] = '%.2f' % v['ll']['m']
            out[tag, c, 'winner'] = v['winner']
            for f, x in v['per_feature'].items():
                out[tag, c, f] = x
    return out


def toggles(dl):
    base = exact_values(R.run(dl, draws=False))
    flips = dict(az_only=False, tilde_split=True, pen_min=1, first_hash=False, len_cap=0, crowd_bins=False,
                 min_twice_g=False, per_layout=False)
    for key, value in flips.items():
        got = exact_values(R.run(dl, dict(R.CONV, **{key: value}), draws=False))
        diff = [k for k in base if base[k] != got.get(k)]
        eg = '; '.join('%s %s: %s -> %s' % (k[0], ' '.join(k[1:]), base[k], got.get(k))
                       for k in [k for k in diff if k[2] == 'll_m'][:2])
        print('%s=%s changes %d of %d; %s' % (key, value, len(diff), len(base), eg))
    for key in ('boot_refit', 'pct_interp'):
        res = R.run(dl, dict(R.CONV, **{key: True}))
        print(key, ' '.join('%s %s sup %.3f bar %.3f' % (
            t, c, v['support'], v['controls']['fit_bar']) for t in R.FILES for c, v in res[t]['cells'].items()))


if __name__ == '__main__':
    R.lower_priority()
    sys.stdout.reconfigure(newline='\n', line_buffering=True)
    dl, mode = sys.argv[1:3]
    if mode == 'toggles':
        toggles(dl)
    else:
        {'replay': replay, 'long': long}[mode](setup(dl))
