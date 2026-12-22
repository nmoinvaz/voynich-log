"""T895: with word frequency held, are neighboring words still alike? Plan: results/t895/plan.md.
Usage: t895_run.py REPO DL OUTDIR STEP
STEP: reader | gate | score | beside
reader and gate never compute a manuscript statistic. score and beside refuse unless plan.sha256 matches plan.md and
gate.csv exists; an arm whose gate failed is not computed."""
import csv, hashlib, random, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as T859
import t865_alternation as T865
import t884_reader as T884

KEEP = HERE.parent / "results/t895"
SEED = 895
READINGS = ("ZL3b", "IT2a")
TOK = T859.TOK
ARMS = ("length", "first", "last", "gallows")
BARS = {"length": .02, "first": .05, "last": .05, "gallows": .05, "p/f": .05, "t": .05, "k": .05}
PLANTQ = {"length": .20, "first": .03, "last": .06, "gallows": .06}
DRAWS, CTRL_DRAWS, COPIES = 10000, 2000, 200
PMAX, Z = .001, 1.645
NEED, FALSE_MAX, REF_NEED = 180, 4, 160
BITS = {"gallows": None, "p/f": 1, "t": 2, "k": 4}


def nrng(label): return np.random.default_rng(random.Random(f"{SEED}:{label}").getrandbits(64))


def near(a, b):
    """Identical, or one substitution, insertion or deletion apart."""
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) != 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return a[i:] == b[i + 1:]


def gallows_bits(w): return (1 if "p" in w or "f" in w else 0) | (2 if "t" in w else 0) | (4 if "k" in w else 0)


class Cell:
    """pages is a list of (language, lines). Words move only within page, frequency band and line position."""
    def __init__(self, pages, tokens=TOK.findall, gallows=True, split=False, band="log2", drop_near=True):
        words, page, lang, pos, pairs = [], [], [], [], []
        for p, (lg, lines) in enumerate(pages):
            for line in lines:
                for j, w in enumerate(line):
                    if j:
                        pairs.append(len(words) - 1)
                    words.append(w)
                    page.append(p)
                    lang.append(lg)
                    pos.append(0 if j == 0 else 1 if j == len(line) - 1 else 2)
        self.n, self.a = len(words), np.array(pairs)
        count = Counter(zip(lang, words))
        held = {"log2": lambda c: c.bit_length(), "exact": lambda c: c, "none": lambda c: 0}[band]
        keys = {}
        self.stratum = np.array([keys.setdefault((p, held(count[lg, w]), q), len(keys))
                                 for p, lg, w, q in zip(page, lang, words, pos)])
        self.slots = np.argsort(self.stratum, kind="stable")
        self.members = [[] for _ in keys]
        for i, s in enumerate(self.stratum):
            self.members[s].append(i)
        size = np.array([len(m) for m in self.members])
        self.strata, self.fixed = len(keys), int((size == 1).sum())
        types = {w: i for i, w in enumerate(sorted(set(words)))}
        toks = [tuple(tokens(w)) for w in types]
        self.tid = np.array([types[w] for w in words])
        self.T = len(toks)
        codes = set()
        if drop_near:
            buckets = {}
            for i, t in enumerate(toks):
                for key in {t} | {t[:k] + t[k + 1:] for k in range(len(t))}:
                    buckets.setdefault(key, []).append(i)
            codes = {i * self.T + j for group in buckets.values() for i in group for j in group if near(toks[i], toks[j])}
        self.near = np.array(sorted(codes) or [-1])
        ids = {}
        self.cat = {"first": np.array([ids.setdefault(t[0], len(ids)) for t in toks])[self.tid],
                    "last": np.array([ids.setdefault(t[-1], len(ids)) for t in toks])[self.tid]}
        self.binary = ()
        if gallows:
            bits = np.array([gallows_bits(w) for w in types])[self.tid]
            self.binary = ("p/f", "t", "k") if split else ("gallows",)
            for name in self.binary:
                self.cat[name] = bits if BITS[name] is None else bits & BITS[name]
        self.length = np.array([len(t) for t in toks], float)[self.tid]
        self.features = ["length"] + list(self.cat)

    def draw(self, rng):
        out = np.empty(self.n, int)
        out[self.slots] = np.argsort(self.stratum + rng.random(self.n))
        return out

    def pairs(self, order):
        x, y = order[self.a], order[self.a + 1]
        code = self.tid[x] * self.T + self.tid[y]
        keep = self.near[np.minimum(np.searchsorted(self.near, code), len(self.near) - 1)] != code
        return x[keep], y[keep]

    def stats(self, order):
        x, y = self.pairs(order)
        d = self.length - self.length.mean()
        out = [float((d[x] * d[y]).mean() / self.length.var())]
        for name, v in self.cat.items():
            hit = (v[x] & v[y]) > 0 if name in self.binary else v[x] == v[y]
            out.append(float(hit.mean()))
        return np.array(out)

    def null(self, rng, draws):
        got = np.array([self.stats(self.draw(rng)) for _ in range(draws)])
        self.mean = got.mean(0)
        self.nulls = np.sort(self.excess(got), axis=0)
        self.sd = self.nulls.std(0, ddof=1)

    def excess(self, value):
        """Length: correlation above the null mean. Every other feature: share over null share, minus 1."""
        out = value / np.where(self.mean == 0, 1, self.mean) - 1
        out[..., 0] = value[..., 0] - self.mean[0]
        return out

    def p(self, excess):
        k = len(self.nulls)
        return np.array([(1 + k - np.searchsorted(self.nulls[:, i], e, "left")) / (1 + k) for i, e in enumerate(excess)])

    def judge(self, order):
        e = self.excess(self.stats(order))
        bar = np.array([BARS[n] for n in self.features])
        return e, self.p(e), (e >= bar) & (self.p(e) <= PMAX), e + Z * self.sd < bar

    def plant(self, rng, name, q):
        order = self.draw(rng)
        r = random.Random(int(rng.integers(2**32)))
        v = self.length if name == "length" else self.cat[name]
        at = np.empty(self.n, int)
        at[order] = np.arange(self.n)
        for i in self.a:
            if r.random() >= q or (name in self.binary and not v[order[i]]):
                continue
            want = v[order[i]]
            slot = i + 1
            same = (lambda u: u & want) if name in self.binary else (lambda u: u == want)
            fits = [t for t in self.members[self.stratum[slot]] if same(v[t]) and at[t] > slot]
            if fits:
                t = r.choice(fits)
                other, held = at[t], order[slot]
                order[slot], order[other] = t, held
                at[t], at[held] = slot, other
        return order


def load(repo):
    """Each reading as A and B folio pages together, from T865's reader."""
    P = T865.load(repo)
    return {r: [(L, lines) for L in ("A", "B") for lines in P[r][0][L]] for r in READINGS}


def write(path, rows):
    with path.open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)


def cmd_reader(P, out):
    rows = [["reading", "pages", "lines", "tokens", "in_line_pairs", "strata", "strata_of_one"]]
    for r, pages in P.items():
        c = Cell(pages)
        rows.append([r, len(pages), sum(len(l) for _, l in pages), c.n, len(c.a), c.strata, c.fixed])
    write(out / "reader.csv", rows)


def cmd_gate(P, out):
    rows = [["reading", "arm", "plant_q", "planted_called", "shuffled_called", "shuffled_refutable", "null_sd", "bar", "result"]]
    for r, pages in P.items():
        c = Cell(pages)
        c.null(nrng(f"null:{r}"), DRAWS)
        rng = nrng(f"gate:{r}:shuffled")
        flat = [c.judge(c.draw(rng)) for _ in range(COPIES)]
        called = np.sum([j[2] for j in flat], axis=0)
        low = np.sum([j[3] for j in flat], axis=0)
        for k, arm in enumerate(ARMS):
            rng = nrng(f"gate:{r}:plant:{arm}")
            hit = int(sum(c.judge(c.plant(rng, arm, PLANTQ[arm]))[2][k] for _ in range(COPIES)))
            ok = hit >= NEED and called[k] <= FALSE_MAX and low[k] >= REF_NEED
            rows.append([r, arm, PLANTQ[arm], hit, int(called[k]), int(low[k]), f"{c.sd[k]:.5f}", BARS[arm], "pass" if ok else "fail"])
    write(out / "gate.csv", rows)


def passed():
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    got = list(csv.DictReader(open(KEEP / "gate.csv")))
    return [a for a in ARMS if all(x["result"] == "pass" for x in got if x["arm"] == a)]


def cmd_score(P, out):
    ok = passed()
    rows = [["reading", "arm", "pairs", "pairs_dropped", "observed", "null_mean", "excess", "null_sd", "upper", "p", "bar", "call"]]
    calls = {a: [] for a in ARMS}
    for r, pages in P.items():
        c = Cell(pages)
        c.null(nrng(f"null:{r}"), DRAWS)
        order = np.arange(c.n)
        value = c.stats(order)
        e, p, yes, no = c.judge(order)
        kept = len(c.pairs(order)[0])
        for k, arm in enumerate(ARMS):
            if arm not in ok:
                continue
            call = "supported" if yes[k] else "refuted" if no[k] else "undecided"
            calls[arm].append(call)
            rows.append([r, arm, kept, len(c.a) - kept, f"{value[k]:.5f}", f"{c.mean[k]:.5f}", f"{e[k]:+.4f}", f"{c.sd[k]:.4f}",
                         f"{e[k] + Z * c.sd[k]:+.4f}", f"{p[k]:.5f}", BARS[arm], call])
    write(out / "results.csv", rows)
    lines = []
    for arm in ARMS:
        v = calls[arm]
        word = "control-failed" if arm not in ok else v[0] if len(set(v)) == 1 else "undecided"
        lines.append(f"{arm}: {word}")
    (out / "verdict.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def beside_rows(c, draws, variant, text, arms):
    c.null(nrng(f"beside:{variant}:{text}"), draws)
    order = np.arange(c.n)
    e, p, _, _ = c.judge(order)
    kept = len(c.pairs(order)[0])
    return [[variant, text, name, c.n, kept, c.fixed, f"{e[k]:+.4f}", f"{c.sd[k]:.4f}", f"{p[k]:.5f}"]
            for k, name in enumerate(c.features) if name in arms]


def cmd_beside(P, out, repo, dl):
    ok = passed()
    head = ["variant", "text", "arm", "tokens", "pairs", "strata_of_one", "excess", "null_sd", "p"]
    split = [n for n in ("p/f", "t", "k") if "gallows" in ok]
    rows = [head]
    for r, pages in P.items():
        for variant, kw, arms in (("frequency not held", {"band": "none"}, ok), ("exact count held", {"band": "exact"}, ok),
                                  ("near pairs kept", {"drop_near": False}, ok), ("gallows apart", {"split": True}, split)):
            rows += beside_rows(Cell(pages, **kw), DRAWS, variant, r, arms)
        for L in ("A", "B"):
            rows += beside_rows(Cell([x for x in pages if x[0] == L]), DRAWS, f"{L} alone", r, ok)
    write(out / "beside.csv", rows)
    rows = [head]
    texts = [(f"timm-{k:02d}", [l for l in t if l]) for k, t in enumerate(T859.timm())]
    texts.append(("naibbe", [l for l in T859.naibbe(repo) if l]))
    for name, lines in texts:
        rows += beside_rows(Cell([("A", p) for p in T865.pagify(lines)]), DRAWS, "control", name, ok)
    write(out / "beside_generated.csv", rows)
    rows = [head]
    items = []
    for lang in T859.NAT:
        ws, st = T884.bible_tokens(dl, lang)
        for size in ("A", "B"):
            items += [(f"{lang}-{size}-{i}", a, b) for i, (a, b) in enumerate(T859.stretches(ws, st, T859.SIZES[size]))]
    for name, ws, st in items:
        c = Cell([("A", p) for p in T865.pagify(T865.bible_lines(ws, st))], tokens=tuple, gallows=False)
        rows += beside_rows(c, CTRL_DRAWS, "bible", name, ok)
    write(out / "beside_bible.csv", rows)
    stats = [["arm", "stretches", "median", "min", "max", "share_at_bar_with_p"]]
    for arm in ARMS[:3]:
        got = [r for r in rows[1:] if r[2] == arm]
        if not got:
            continue
        e = np.array([float(r[6]) for r in got])
        hit = np.mean([float(r[6]) >= BARS[arm] and float(r[8]) <= PMAX for r in got])
        stats.append([arm, len(e), f"{np.median(e):+.4f}", f"{e.min():+.4f}", f"{e.max():+.4f}", f"{hit:.3f}"])
    write(out / "bible_summary.csv", stats)


if __name__ == "__main__":
    repo, dl, out, step = sys.argv[1:5]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    P = load(repo)
    if step == "reader": cmd_reader(P, out)
    elif step == "gate": cmd_gate(P, out)
    elif step == "score": cmd_score(P, out)
    elif step == "beside": cmd_beside(P, out, repo, dl)
    else: raise SystemExit(f"unknown step {step}")
