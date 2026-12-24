"""T1700: independent recount of T1680. Standard library only.

usage: t1700.py <dl> <repo> <outdir> [quick]
"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from operator import itemgetter
from pathlib import Path

PAIRS = ("ch", "o", "t")
COMBOS = (("ch", "o"), ("ch", "t"), ("o", "t"))
ORDERS = {"named": ("t", "ch", "o"), "count": ("ch", "t", "o")}
HEAD = re.compile(r"<(f\w+)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!])([A-Z]\w?)>\s*(.*)")


def words_of(text, braces):
    t = re.sub(r"<!.*?>", "", text)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    if braces == "delete":
        t = re.sub(r"\{[^}]*\}", "", t)
    else:
        t = t.replace("{", "").replace("}", "")
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t).replace("'", "")
    return [w for w in (re.sub(r"\s", "", x) for x in re.split(r"[.,]", t)) if w]


def load(dl, name, table=None, braces="keep"):
    """meta: page -> header variables; lines: list of (page, words) with 4 or more kept words."""
    meta, lines = {}, []
    for raw in open(Path(dl) / "ivtff" / name, encoding="utf-8"):
        h = HEAD.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = LOCUS.match(raw.rstrip("\n"))
        if not m or m[3] not in "@+" or not m[4].startswith("P"):
            continue
        kept = []
        for w in words_of(m[5], braces):
            if "?" in w or "!" in w:
                continue
            if table is not None:
                w = "".join(table.get(u, "?") for u in re.findall(r"@\d{3};|.", w))
                if "?" in w:
                    continue
            kept.append(w)
        if len(kept) >= 4:
            lines.append((m[1], kept))
    return meta, lines


def twin_lists(lines):
    c = Counter(w for _, ws in lines for w in ws[1:-1])
    ok = {w for w, n in c.items() if n >= 30}
    out = {p: [] for p in PAIRS}
    for a in sorted(ok):
        if a.startswith("ch") and "sh" + a[2:] in ok:
            out["ch"].append((a, "sh" + a[2:], c[a], c["sh" + a[2:]]))
        if a.startswith("o") and "q" + a in ok:
            out["o"].append((a, "q" + a, c[a], c["q" + a]))
        for i, g in enumerate(a):
            b = a[:i] + "k" + a[i + 1:]
            if g == "t" and b in ok:
                out["t"].append((a, b, c[a], c[b]))
    return out


def tokens(meta, lines, twins, order, fine=False):
    """order None keeps a shared word in every pair. Left form is the second of a twin."""
    of = defaultdict(list)
    for p in PAIRS:
        for i, t in enumerate(twins[p]):
            of[t[0]].append((p, i, 0))
            of[t[1]].append((p, i, 1))
    if order:
        of = {w: [min(v, key=lambda x: order.index(x[0]))] for w, v in of.items()}
    out = []
    for page, ws in lines:
        h = meta[page]
        grp = (h.get("L", "?"),) + ((h.get("I", "?"), h.get("H", "?")) if fine else ())
        n = len(ws)
        for i in range(1, n - 1):
            for p, t, left in of.get(ws[i], ()):
                out.append((page, grp, p, t, 5 * i // (n - 1), left))
    return out


class Model:
    def __init__(self, toks):
        self.pages = list(dict.fromkeys(t[0] for t in toks))
        self.group = {t[0]: t[1] for t in toks}
        strata = defaultdict(list)
        for page, grp, p, t, f, left in toks:
            strata[(grp, p, t, f)].append((page, left))
        self.strata = [(k[1], [x[0] for x in v], [x[1] for x in v]) for k, v in strata.items()]
        self.E, self.V = defaultdict(Fraction), defaultdict(Fraction)
        for p, pgs, lab in self.strata:
            N, K = len(pgs), sum(lab)
            for page, n in Counter(pgs).items():
                self.E[page, p] += Fraction(n * K, N)
                self.V[page, p] += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1)) if N > 1 else 0
        self.cells = [c for c in self.V if self.V[c] >= 2]
        self.fE = {c: float(self.E[c]) for c in self.cells}
        self.sd = {c: math.sqrt(self.V[c]) for c in self.cells}
        have = {p: [g for g in self.pages if (g, p) in self.fE] for p in PAIRS}
        self.entered = [g for g in self.pages if sum((g, p) in self.fE for p in PAIRS) >= 2]
        self.have = have

    def observed(self):
        O = Counter()
        for p, pgs, lab in self.strata:
            for page, x in zip(pgs, lab):
                O[page, p] += x
        return O

    def z(self, O):
        return {c: (O[c] - self.fE[c]) / self.sd[c] for c in self.cells}

    def shared(self, a, b, lang=None):
        hb = set(self.have[b])
        return [g for g in self.have[a] if g in hb and (lang is None or self.group[g][0] == lang)]


def pearson(x, y):
    n = len(x)
    sx, sy = sum(x), sum(y)
    d = (n * math.sumprod(x, x) - sx * sx) * (n * math.sumprod(y, y) - sy * sy)
    return (n * math.sumprod(x, y) - sx * sy) / math.sqrt(d) if d > 0 else 0.0


class Null:
    """Permutations of page labels within group, separately per pair, shared by every statistic."""

    def __init__(self, m, pool="all", lang=None, seed=1680, draws=10000):
        rng = random.Random(seed)
        self.m, self.draws = m, draws
        ent = set(m.entered)
        self.pool = {p: [g for g in m.have[p] if pool == "all" or g in ent] for p in PAIRS}
        self.over = {c: m.shared(*c, lang=lang) for c in COMBOS}
        pos = {p: {g: i for i, g in enumerate(self.pool[p])} for p in PAIRS}
        blocks = {}
        for p in PAIRS:
            d = defaultdict(list)
            for i, g in enumerate(self.pool[p]):
                d[m.group[g]].append(i)
            blocks[p] = list(d.values())
        at = {c: ([pos[c[0]][g] for g in s], [pos[c[1]][g] for g in s]) for c, s in self.over.items()}
        self.perms = []
        for _ in range(draws):
            idx = {}
            for p in PAIRS:
                v = list(range(len(self.pool[p])))
                for b in blocks[p]:
                    s = b[:]
                    rng.shuffle(s)
                    for i, j in zip(b, s):
                        v[i] = j
                idx[p] = v
            self.perms.append([(itemgetter(*[idx[c[0]][i] for i in at[c][0]]),
                                itemgetter(*[idx[c[1]][i] for i in at[c][1]])) for c in COMBOS])

    def values(self, z):
        return {p: [z[g, p] for g in self.pool[p]] for p in PAIRS}

    def observed(self, z):
        r = [pearson([z[g, a] for g in self.over[a, b]], [z[g, b] for g in self.over[a, b]]) for a, b in COMBOS]
        return r, sum(r) / 3

    def test(self, z, stop=None):
        """Counts of permutations at or above: per pair and for the mean. With stop, mean only, early exit."""
        r, mean = self.observed(z)
        v = self.values(z)
        hit, each = 0, [0, 0, 0]
        for perm in self.perms:
            s = 0.0
            for k, (a, b) in enumerate(COMBOS):
                q = pearson(perm[k][0](v[a]), perm[k][1](v[b]))
                s += q
                if stop is None and q >= r[k] - 1e-9:
                    each[k] += 1
            if s / 3 >= mean - 1e-9:
                hit += 1
                if stop and hit >= stop:
                    break
        return r, mean, each, hit

    def p(self, hit):
        return (1 + hit) / (self.draws + 1)


def copy_O(m, rng, sd, own_sd=0.0):
    theta = {g: rng.gauss(0, sd) for g in m.pages} if sd else {g: 0.0 for g in m.pages}
    own = {(g, p): rng.gauss(0, own_sd) for g in m.pages for p in PAIRS} if own_sd else None
    O = Counter()
    rand = rng.random
    for p, pgs, lab in m.strata:
        N, K = len(pgs), sum(lab)
        if K == 0 or K == N:
            if K:
                for g in pgs:
                    O[g, p] += 1
            continue
        base = K / (N - K)
        pr = []
        for g in pgs:
            o = base * math.exp(theta[g] + (own[g, p] if own else 0))
            pr.append(o / (1 + o))
        while True:
            draw = [rand() < q for q in pr]
            if sum(draw) == K:
                break
        for g, x in zip(pgs, draw):
            if x:
                O[g, p] += 1
    return O


def copies(m, null, seed, n, sd, own_sd=0.0):
    rng = random.Random(seed)
    passed, means = 0, []
    for _ in range(n):
        z = m.z(copy_O(m, rng, sd, own_sd))
        _, mean, _, hit = null.test(z, stop=100)
        passed += hit <= 99
        means.append(mean)
    return passed, min(means)


def summary(m, z, null):
    r, mean, each, hit = null.test(z)
    agree3 = [g for g in m.pages if all((g, p) in z for p in PAIRS)]
    same = lambda g, ps: all(z[g, p] > 0 for p in ps) or all(z[g, p] < 0 for p in ps)
    return dict(pages=[len(null.over[c]) for c in COMBOS], r=r, mean=mean,
                p_each=[null.p(h) for h in each], hits=hit, p=null.p(hit),
                same=[sum(same(g, c) for g in null.over[c]) for c in COMBOS],
                all3=len(agree3), same3=sum(same(g, PAIRS) for g in agree3))


def run(meta, lines, twins, order, gates, extras=False):
    toks = tokens(meta, lines, twins, ORDERS[order])
    m = Model(toks)
    z = m.z(m.observed())
    null = Null(m)
    out = summary(m, z, null)
    out["tokens"] = dict(Counter(t[2] for t in toks))
    out["entered"] = len(m.entered)
    out["cells"] = {p: len(m.have[p]) for p in PAIRS}
    eo = Null(m, pool="entered")
    out["entered_pool"] = dict(p=(s := summary(m, z, eo))["p"], p_each=s["p_each"], hits=s["hits"])
    if gates:
        out["forecast"], out["forecast_min_mean"] = copies(m, null, 16801, gates, .6)
        out["control"], _ = copies(m, null, 16802, 20, .6)
        out["null_arm"], _ = copies(m, null, 16803, 20, 0.0)
    if extras:
        out["currier"] = {}
        for lang in "AB":
            if all(len(m.shared(*c, lang=lang)) >= 3 for c in COMBOS):
                out["currier"][lang] = summary(m, z, Null(m, lang=lang))
            else:
                out["currier"][lang] = dict(pages=[len(m.shared(*c, lang=lang)) for c in COMBOS])
        fm = Model(tokens(meta, lines, twins, ORDERS[order], fine=True))
        out["section_hand"] = summary(fm, fm.z(fm.observed()), Null(fm))
        if order == "named":
            out["both_arm_of_200"], _ = copies(m, null, 16804, 200, .6, .6)
    return out


def main():
    dl, repo, outdir = map(Path, sys.argv[1:4])
    quick = sys.argv[4:] == ["quick"]
    table = json.loads((repo / "results/t442/t442b_tables.json").read_text())["GC"]
    outdir.mkdir(parents=True, exist_ok=True)
    gm, gl = load(dl, "GC2a-n.txt", table)
    twins = twin_lists(gl)
    committed = json.loads((repo / "results/t1607/pairs.json").read_text())["GC2a"]
    res = dict(gc_lines=len(gl), gc_mid=sum(len(w) - 2 for _, w in gl),
               twins={p: len(twins[p]) for p in PAIRS},
               twins_match_t1607={p: {tuple(x) for x in committed["pairs"][p]} == set(twins[p]) for p in PAIRS})
    for name in ("IT2a", "ZL3b"):
        meta, lines = load(dl, name + "-n.txt")
        kept = tokens(meta, lines, twins, None)
        f = dict(lines=len(lines), kept_tokens=dict(Counter(t[2] for t in kept)))
        for order in ORDERS:
            f[order] = run(meta, lines, twins, order, 0 if quick else 1000, extras=True)
            print(name, order, json.dumps(f[order], sort_keys=True), flush=True)
        res[name] = f
    (outdir / "counts.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
