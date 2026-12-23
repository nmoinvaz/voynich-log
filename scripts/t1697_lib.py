"""T1697 library: IT2a loader, run-length twins, cells, scores, permutation and plant.

Standard library only. Written from the plans of T1690, T1679, T1663 and T1639.
"""
import math
import random
import re
from fractions import Fraction

E_TWINS = [
    ("cheedy", "chedy"), ("cheey", "chey"), ("keedy", "kedy"), ("okeedy", "okedy"),
    ("okeey", "okey"), ("oteedy", "otedy"), ("oteey", "otey"), ("qokeedy", "qokedy"),
    ("qokeey", "qokey"), ("qoteedy", "qotedy"), ("sheedy", "shedy"), ("sheey", "shey"),
]
# T1639 lists 9 i twins; aiiin/aiin is left out (T1679 plan) because aiin is also a longer side.
I_TWINS_LISTED = [
    ("aiiin", "aiin"), ("aiin", "ain"), ("daiin", "dain"), ("kaiin", "kain"),
    ("lkaiin", "lkain"), ("okaiin", "okain"), ("otaiin", "otain"), ("qokaiin", "qokain"),
    ("qotaiin", "qotain"),
]
I_TWINS = [t for t in I_TWINS_LISTED if t != ("aiiin", "aiin")]

# pooled mid-line counts, T1639 pairs.md, IT2a: word -> count
PAIRS_COUNTS = {
    "cheedy": 54, "chedy": 436, "cheey": 157, "chey": 298, "keedy": 49, "kedy": 42,
    "okeedy": 90, "okedy": 103, "okeey": 140, "okey": 49, "oteedy": 83, "otedy": 128,
    "oteey": 96, "otey": 39, "qokeedy": 267, "qokedy": 240, "qokeey": 258, "qokey": 91,
    "qoteedy": 59, "qotedy": 83, "sheedy": 80, "shedy": 381, "sheey": 133, "shey": 251,
    "aiiin": 39, "aiin": 391, "ain": 74, "daiin": 531, "dain": 124, "kaiin": 57, "kain": 44,
    "lkaiin": 43, "lkain": 30, "okaiin": 172, "okain": 122, "otaiin": 125, "otain": 85,
    "qokaiin": 219, "qokain": 241, "qotaiin": 65, "qotain": 57,
}
TARGET_LINES, TARGET_TOKENS = 3833, 25726

HDR = re.compile(r"^<(f[0-9a-z]+)>\s+<!\s*(.*)>\s*$")
LOC = re.compile(r"^<(f[0-9a-z]+)\.(\d+),([@+*=&-])([A-Za-z])(\w*)>\s*(.*)$")
TAG = re.compile(r"<[^>]*>")


def load(path, gap="sep", locators="@+", loci="P"):
    """Return kept lines as (page, lang, section, [words]).

    gap: how `<->` is read: 'sep' (word separator) or 'join' (deleted)."""
    pages = {}
    out = []
    unknown = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = HDR.match(raw)
            if m:
                kv = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                pages[m.group(1)] = (kv.get("L", "?"), kv.get("I", "?"))
                continue
            m = LOC.match(raw)
            if not m:
                continue
            page, _, loc, typ, _, text = m.groups()
            if typ not in loci or loc not in locators:
                continue
            if gap == "sep":
                text = text.replace("<->", ".")
            else:
                text = text.replace("<->", "")
            for t in TAG.findall(text):
                if t not in ("<%>", "<$>"):
                    unknown[t] = unknown.get(t, 0) + 1
            text = TAG.sub("", text)
            words = [w for w in text.split(".") if w]
            words = [w for w in words if "?" not in w and "!" not in w]
            if len(words) < 4:
                continue
            lang, sec = pages.get(page, ("?", "?"))
            out.append((page, lang, sec, words))
    return out, unknown


def midline(lines):
    for page, lang, sec, words in lines:
        n = len(words)
        for i in range(1, n - 1):
            yield page, lang, sec, words[i], (5 * i) // (n - 1)


def token_counts(lines):
    c = {}
    for _, _, _, w, _ in midline(lines):
        c[w] = c.get(w, 0) + 1
    return c


def loader_gate(lines):
    tc = token_counts(lines)
    ntok = sum(tc.values())
    bad = [(w, tc.get(w, 0), n) for w, n in sorted(PAIRS_COUNTS.items()) if tc.get(w, 0) != n]
    return len(lines), ntok, bad


def build_tokens(lines):
    """Tokens in twin cells: list of dicts with page, lang, sec, class, twin, fifth, is_A."""
    side = {}
    for cls, twins in (("e", E_TWINS), ("i", I_TWINS)):
        for k, (a, b) in enumerate(twins):
            side[a] = (cls, k, 1)
            side[b] = (cls, k, 0)
    toks = []
    both = 0
    for page, lang, sec, w, f in midline(lines):
        s = side.get(w)
        if s:
            toks.append((page, lang, s[0], s[1], f, s[2]))
    for a, b in E_TWINS + I_TWINS:
        pass
    ew = {x for t in E_TWINS for x in t}
    iw = {x for t in I_TWINS for x in t}
    both = len(ew & iw)
    return toks, both


def strata_and_cells(toks):
    """N, K per stratum; per cell (page, class) list of (stratum, n, O)."""
    N, K = {}, {}
    cellcnt = {}
    for page, lang, cls, tw, f, isA in toks:
        s = (lang, cls, tw, f)
        N[s] = N.get(s, 0) + 1
        K[s] = K.get(s, 0) + isA
        key = (page, cls, s)
        c = cellcnt.setdefault(key, [0, 0])
        c[0] += 1
        c[1] += isA
    cells = {}
    for (page, cls, s), (n, o) in sorted(cellcnt.items()):
        cells.setdefault((page, cls), []).append((s, n, o))
    return N, K, cells


def cell_EV(cell, N, K):
    O = 0
    E = Fraction(0)
    V = Fraction(0)
    for s, n, o in cell:
        Ns, Ks = N[s], K[s]
        O += o
        E += Fraction(n * Ks, Ns)
        if Ns > 1:
            V += Fraction(n * (Ns - n) * Ks * (Ns - Ks), Ns * Ns * (Ns - 1))
    return O, E, V


def pearson(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


class Perm:
    """Within-group permutation null of the Pearson r of two score vectors."""

    def __init__(self, groups):
        # groups: list of lists of indices
        self.groups = [g for g in groups if len(g) > 1]
        self.n = sum(len(g) for g in groups)

    def setup(self, x, y):
        n = self.n
        self.x, self.y = x, y
        mx, my = sum(x) / n, sum(y) / n
        self.mx, self.my = mx, my
        self.sx = math.sqrt(sum((a - mx) ** 2 for a in x))
        self.sy = math.sqrt(sum((b - my) ** 2 for b in y))
        self.den = self.sx * self.sy
        self.base = n * mx * my

    def r_of(self, xs):
        return (sum(a * b for a, b in zip(xs, self.y)) - self.base) / self.den

    def exact_mean(self, allgroups):
        s = 0.0
        for g in allgroups:
            k = len(g)
            gx = sum(self.x[i] for i in g) / k
            gy = sum(self.y[i] for i in g) / k
            s += k * gx * gy
        return (s - self.base) / self.den

    def draw(self, rng, count):
        """Return list of r over `count` within-group shuffles of x."""
        x = self.x
        y = self.y
        base, den = self.base, self.den
        groups = self.groups
        fixed = [i for g in groups for i in g]
        gidx = [g for g in groups]
        # indices not in a moving group keep x
        moving = set(fixed)
        const = sum(x[i] * y[i] for i in range(self.n) if i not in moving)
        out = []
        sh = rng.shuffle
        for _ in range(count):
            tot = const
            for g in gidx:
                v = [x[i] for i in g]
                sh(v)
                tot += sum(a * y[i] for a, i in zip(v, g))
            out.append((tot - base) / den)
        return out


def groups_of(keys):
    d = {}
    for i, k in enumerate(keys):
        d.setdefault(k, []).append(i)
    return [d[k] for k in sorted(d)]


def solve_scale(w, K):
    """Scale s so that sum s*w/(1+s*w) = K (0<K<N)."""
    lo, hi = 1e-12, 1e12
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        t = sum(mid * a / (1 + mid * a) for a in w)
        if t < K:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def plant_copy(rng, strata_tokens, N, K, theta_e, theta_i=None):
    """Redeal A labels. strata_tokens: stratum -> list of (page, cls, tokenindex).
    Returns per-token label list aligned to token order via dict of (page, cls)->{stratum: O}."""
    O = {}
    for s in sorted(strata_tokens):
        members = strata_tokens[s]
        Ns, Ks = N[s], K[s]
        if Ks == 0 or Ks == Ns:
            labs = [1 if Ks == Ns else 0] * Ns
        else:
            w = [math.exp(theta_e[(p, c)]) for p, c, _ in members]
            sc = solve_scale(w, Ks)
            pr = [sc * a / (1 + sc * a) for a in w]
            rnd = rng.random
            while True:
                labs = [1 if rnd() < p else 0 for p in pr]
                if sum(labs) == Ks:
                    break
        for (p, c, _), l in zip(members, labs):
            if l:
                O[(p, c)] = O.get((p, c), 0) + 1
    return O
