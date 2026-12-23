"""T1085 independent recount of T752's power gate (FG2a, CD2a). Standard library only."""
import itertools
import json
import random
import re
import sys
from collections import Counter
from fractions import Fraction

PAIRS = {("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")}
SPECIAL = ["y", "o", "d", "q", "s", "ch", "sh"]
CLASSES = SPECIAL + ["z"]
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"^<([^.>]+)\.([^,>]+),([^A-Za-z])([A-Za-z])([^>]*)>\s*(.*)$")
PAGEHDR = re.compile(r"^<(f[^.>]*)>")
OPTS = dict(pages="rvk", types="P", unread="keep", npage="para2", flags="text", brace=True, compound=True,
            endflag=True, lang=False, atstart=False, firstok="first", ab=False, gapsplit=False)
REVIEWED = dict(unread="drop", lang=True, atstart=True, firstok="readable", brace=False, ab=True, gapsplit=True, npage="any")


def low_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def opts(**kw):
    o = dict(OPTS)
    o.update(kw)
    return o


def eva_class(s):
    if s == "?" or not s:
        return "u"
    g = GLYPH.match(s)
    g = g.group(0) if g else s[0]
    return g if g in SPECIAL else "x"


def merge(c):
    return c if c in SPECIAL else "z"


def f(a, b):
    return 1 if (a, b) in PAIRS else 0


def first_eva(text, table, o=OPTS):
    """EVA string of the line-initial token's first unit, '?' when unreadable, None for an empty line."""
    t = text
    if o["ab"]:
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"", t)
    if o["gapsplit"]:
        t = t.replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    if o["brace"]:
        t = re.sub(r"\{[^}]*\}", "", t)
    else:
        t = re.sub(r"\{([^}]*)\}", r"", t)
    toks = ["".join(x.split()) for x in re.split(r"[.,]", t)]
    toks = [x for x in toks if x]
    best = None
    for tok in toks:
        u = tok[0]
        if o["compound"] and tok[:2] in table:
            u = tok[:2]
        e = table.get(u, "?")
        if best is None:
            best = e
        if o["firstok"] == "first" or e != "?":
            return e
    return best


def first_unit(text, table, o=OPTS):
    e = first_eva(text, table, o)
    return None if e is None else eva_class(e)


def read_lines(path, table, o=OPTS):
    """Returns list of (page, class, start, end) for loaded lines, page order of file."""
    lines = []
    page = None
    lang = {}
    raw_lines = []
    pat = {"rvk": r"^f\d+[rv]\d?$", "rv": r"^f\d+[rv]$", "all": r".*"}[o["pages"]]
    with open(path, encoding="latin-1", newline="") as fh:
        for raw in fh:
            raw = raw.rstrip("\r\n")
            if raw.startswith("#") or not raw.strip():
                continue
            h = PAGEHDR.match(raw)
            if h and not LOCUS.match(raw):
                page = h.group(1)
                hl = re.search(r"\$L=([AB])", raw)
                if hl:
                    lang[page] = hl.group(1)
                continue
            m = LOCUS.match(raw)
            if not m:
                continue
            pg, _, mark, typ, rest, text = m.groups()
            if not re.match(pat, pg):
                continue
            if o["types"] == "P" and typ != "P":
                continue
            if o["flags"] == "text":
                start, end = "<%>" in text or (o["atstart"] and mark == "@"), "<$>" in text
            else:
                start, end = mark in "@*", rest.startswith("t")
            c = first_unit(text, table, o)
            if c is None:
                continue
            if c == "u" and o["unread"] == "drop":
                continue
            lines.append((pg, c, start, end))
    if o["lang"]:
        lines = [ln for ln in lines if ln[0] in lang]
    return lines


def paragraphs(lines, o=OPTS):
    out = []
    cur = None
    prev_page = None
    prev_end = False
    for pg, c, start, end in lines:
        if cur is None or pg != prev_page or start or (prev_end and o["endflag"]):
            cur = [pg, []]
            out.append(cur)
        cur[1].append(c)
        prev_page, prev_end = pg, end
    return out


def summary(paras, o=OPTS):
    n_pairs = sum(len(p[1]) - 1 for p in paras if len(p[1]) > 1)
    if o["npage"] == "para2":
        n_par = sum(1 for p in paras if len(p[1]) >= 2)
        pages = {p[0] for p in paras if len(p[1]) >= 2}
    else:
        n_par = len(paras)
        pages = {p[0] for p in paras}
    return dict(pairs=n_pairs, paragraphs=n_par, pages=len(pages), paragraphs_all=len(paras))


def split(cls):
    """fixed head, middle list, fixed tail for a paragraph (zero-based 0, 1, L-1 fixed)."""
    L = len(cls)
    if L <= 3:
        return list(cls), [], []
    return list(cls[:2]), list(cls[2:L - 1]), [cls[L - 1]]


def expectation(cls):
    """Exact Fraction expected count of counted pairs in one paragraph under the null."""
    head, mid, tail = split(cls)
    L = len(cls)
    if not mid:
        return Fraction(sum(f(cls[i], cls[i + 1]) for i in range(L - 1)))
    m = len(mid)
    cnt = Counter(mid)
    e = Fraction(f(head[0], head[1]))
    e += Fraction(sum(cnt[x] * f(head[1], x) for x in cnt), m)
    if m >= 2:
        e += (m - 1) * Fraction(sum(cnt[x] * (cnt[y] - (x == y)) * f(x, y) for x in cnt for y in cnt), m * (m - 1))
    e += Fraction(sum(cnt[x] * f(x, tail[0]) for x in cnt), m)
    return e


def enumerate_pmf(cls):
    """Brute force: distribution over every distinct arrangement of the middle (equal weight per permutation)."""
    head, mid, tail = split(cls)
    L = len(cls)
    if not mid:
        return {sum(f(cls[i], cls[i + 1]) for i in range(L - 1)): Fraction(1)}
    perms = list(itertools.permutations(mid))
    pm = Counter()
    for pr in perms:
        seq = head + list(pr) + tail
        pm[sum(f(seq[i], seq[i + 1]) for i in range(L - 1))] += 1
    tot = len(perms)
    return {k: Fraction(v, tot) for k, v in pm.items()}


def roles():
    """Group classes with identical predecessor and successor sets under PAIRS (o with d, ch with sh)."""
    sig = {c: (tuple(f(c, x) for x in CLASSES), tuple(f(x, c) for x in CLASSES)) for c in CLASSES}
    groups = {}
    for c in CLASSES:
        groups.setdefault(sig[c], []).append(c)
    rep = {}
    for g in groups.values():
        for c in g:
            rep[c] = g[0]
    return rep


def dp_pmf(cls):
    """Exact pmf of the count by DP over the multiset of role-merged classes."""
    head, mid, tail = split(cls)
    L = len(cls)
    rep = roles()
    cl = [rep[merge(c)] for c in cls]
    if not mid:
        return {sum(f(cl[i], cl[i + 1]) for i in range(L - 1)): 1.0}
    h = [rep[merge(c)] for c in head]
    t = rep[merge(tail[0])]
    names = sorted(set(rep.values()), key=CLASSES.index)
    idx = {c: i for i, c in enumerate(names)}
    counts = [0] * len(names)
    for c in mid:
        counts[idx[rep[merge(c)]]] += 1
    memo = {}
    base = f(h[0], h[1])
    K = len(names)
    fm = [[f(names[a], names[b]) for b in range(K)] for a in range(K)]
    ft = [f(names[a], t) for a in range(K)]

    def rec(cs, last):
        key = (cs, last)
        r = memo.get(key)
        if r is not None:
            return r
        if sum(cs) == 0:
            res = {ft[last]: 1}
        else:
            res = {}
            for k in range(K):
                ck = cs[k]
                if ck:
                    add = fm[last][k]
                    for v, w in rec(cs[:k] + (ck - 1,) + cs[k + 1:], k).items():
                        res[v + add] = res.get(v + add, 0) + w * ck
        memo[key] = res
        return res

    raw = rec(tuple(counts), idx[h[1]])
    tot = sum(raw.values())
    return {v + base: w / tot for v, w in raw.items()}


def pmf_stats(p):
    mu = sum(k * v for k, v in p.items())
    var = sum((k - mu) ** 2 * v for k, v in p.items())
    return mu, var


def total_distribution(paras):
    dist = [1.0]
    mean = 0.0
    var = 0.0
    exp = Fraction(0)
    for _, cls in paras:
        if len(cls) < 2:
            continue
        exp += expectation(cls)
        p = dp_pmf(cls)
        mu, v = pmf_stats(p)
        mean += mu
        var += v
        arr = [0.0] * (max(p) + 1)
        for k, w in p.items():
            arr[k] = w
        new = [0.0] * (len(dist) + len(arr) - 1)
        for i, a in enumerate(dist):
            if a == 0.0:
                continue
            for j, b in enumerate(arr):
                if b:
                    new[i + j] += a * b
        dist = new
    return dist, mean, var, exp


def cut_from(dist, alpha=0.05):
    tail = 0.0
    tails = {}
    for t in range(len(dist) - 1, -1, -1):
        tail += dist[t]
        tails[t] = tail
    ok = [t for t in tails if tails[t] < alpha]
    return min(ok), tails


class Plant:
    def __init__(self, paras, rng, mutate=None):
        self.rng = rng
        self.mutate = mutate
        self.par = []
        for _, cls in paras:
            if len(cls) >= 2:
                head, mid, tail = split(cls)
                self.par.append(list(cls))
        self.orig = [list(p) for p in self.par]
        self.n = sum(len(p) - 1 for p in self.par)

    def lo_hi(self, p):
        L = len(p)
        if self.mutate == "first":
            return 0, L - 1
        if self.mutate == "second":
            return 1, L - 1
        if self.mutate == "last":
            return 2, L
        return 2, L - 1

    def fresh(self):
        self.par = []
        for o in self.orig:
            p = list(o)
            if len(p) >= 4:
                mid = p[2:len(p) - 1]
                self.rng.shuffle(mid)
                p[2:len(p) - 1] = mid
            self.par.append(p)

    def total(self):
        return sum(f(p[i], p[i + 1]) for p in self.par for i in range(len(p) - 1))

    @staticmethod
    def local(p, i, j):
        s = set()
        for k in (i - 1, i, j - 1, j):
            if 0 <= k < len(p) - 1:
                s.add(k)
        return sum(f(p[k], p[k + 1]) for k in s)

    def move(self, goal, cap=2000000):
        rng = self.rng
        elig = [k for k, p in enumerate(self.par) if len(p) >= 4 and (self.lo_hi(p)[1] - self.lo_hi(p)[0]) >= 2]
        tot = self.total()
        att = 0
        while tot != goal and att < cap:
            att += 1
            k = elig[rng.randrange(len(elig))]
            p = self.par[k]
            lo, hi = self.lo_hi(p)
            i = rng.randrange(lo, hi)
            j = rng.randrange(lo, hi - 1)
            if j >= i:
                j += 1
            if i > j:
                i, j = j, i
            if p[i] == p[j]:
                continue
            b = self.local(p, i, j)
            p[i], p[j] = p[j], p[i]
            d = self.local(p, i, j) - b
            need = goal - tot
            if d != 0 and (d > 0) == (need > 0) and abs(d) <= abs(need):
                tot += d
            else:
                p[i], p[j] = p[j], p[i]
        return tot, att

    def check(self):
        for o, p in zip(self.orig, self.par):
            if len(o) < 4:
                if o != p:
                    return False
                continue
            if o[:2] != p[:2] or o[-1] != p[-1] or sorted(o) != sorted(p):
                return False
        return True


def binomial(rng, n, p):
    return sum(1 for _ in range(n) if rng.random() < p)


def gate(paras, name, cut, E, trials=20, mutate=None, seedfmt="t1085:{name}:{trial}"):
    out = []
    for t in range(trials):
        rng = random.Random(seedfmt.format(name=name, trial=t))
        pl = Plant(paras, rng, mutate)
        pl.fresh()
        fresh_total = pl.total()
        p = min(1.0, 1.37 * E / pl.n)
        goal = binomial(rng, pl.n, p)
        tot, att = pl.move(goal)
        out.append(dict(trial=t, goal=goal, fresh=fresh_total, total=tot, attempts=att, completed=tot == goal,
                        detected=(tot == goal and tot >= cut), false=fresh_total >= cut, intact=pl.check()))
    return out


def load_table(path, key):
    return json.load(open(path))[key]


def pipeline(dl, tables, reading, o=OPTS):
    key = {"FG2a": "FG", "CD2a": "CD"}[reading]
    table = load_table(tables, key)
    lines = read_lines(f"{dl}/{reading}-n.txt", table, o)
    paras = paragraphs(lines, o)
    return lines, paras
