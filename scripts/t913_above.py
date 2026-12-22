"""T913: does a rare word's common look-alike sit above it more often than below?
Usage: t913_above.py gate|run DATA   (DATA holds voynich_20261028, voynich_phase6, voynich_phase28)
"""
import collections, csv, functools, itertools, random, re, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "results/t913"
READINGS = ("ZL3b", "IT2a")
RARE, KMAX, TIMM_PAGE = 5, 10, 29
FLIPS, BOOTS, DRAWS, TRIALS, CALIBRATION = 100_000, 10_000, 200, 500, 100
BAR, ALPHA, Z, TARGET = .045, .01, 1.645, .09
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")

def seed(label): return random.Random(f"913:{label}")

def generator(label): return np.random.default_rng(seed(label).getrandbits(128))

def units(word): return tuple(UNIT.findall(word))

def words(text):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return [units(w) for w in re.split(r"[.,\s]+", re.sub(r"[{}]", "", text)) if w and "?" not in w]

def load(data, reading):
    """Pages with P lines: (name, (language, hand, illustration), [(opens a paragraph, words)])."""
    pages, meta = {}, {}
    path = data / f"voynich_20261028/data/{reading}-n.txt"
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        m = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
        if m:
            found = dict(re.findall(r"\$(\w)=(\w)", m.group(2) or ""))
            meta[m.group(1)] = tuple(found.get(x, "-") for x in "LHI")
            continue
        m = re.match(r"<([^.>]+)\.[^,]*,.P[^>]*>\s*(.*)", line)
        if m: pages.setdefault(m.group(1), []).append(("<%>" in m.group(2), words(m.group(2))))
    return [(name, meta[name], lines) for name, lines in pages.items()]

def timm(data):
    path = data / "voynich_phase6/data/timm_generated_text.txt"
    lines = [[units(w) for w in l.split() if w.isalpha()] for l in open(path) if not l.startswith("#")]
    return [(str(i), ("-",) * 3, [(False, l) for l in lines[i:i + TIMM_PAGE] if l])
            for i in range(0, len(lines), TIMM_PAGE)]

def controls(data, layout):
    """Latin, Italian and Naibbe words laid into the line and page sizes of a reading."""
    texts = {}
    for name in ("latin", "italian"):
        text = (data / f"voynich_phase28/data/source_texts/{name}.txt").read_text()
        texts[name] = [tuple(w) for w in text.split()]
    path = data / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    texts["naibbe"] = [units(w) for l in open(path) if not l.startswith("#")
                       for w in l.split() if w.isalpha()]
    out = {}
    for name, stream in texts.items():
        pages, start = [], 0
        for page, meta, lines in layout:
            laid = []
            for head, w in lines:
                if start + len(w) > len(stream): break
                laid.append((head, stream[start:start + len(w)])); start += len(w)
            if laid: pages.append((page, meta, laid))
            if len(laid) < len(lines): break
        out[name] = pages
    return out

def one_edit(x, y):
    if len(x) > len(y): x, y = y, x
    if len(x) == len(y): return sum(p != q for p, q in zip(x, y)) == 1
    return len(y) == len(x) + 1 and any(x == y[:i] + y[i + 1:] for i in range(len(y)))

class Text:
    """Word types, their counts and each rare type's common look-alikes."""
    def __init__(self, pages):
        self.pages = pages
        self.freq = collections.Counter(w for _, _, lines in pages for _, l in lines for w in l)
        by_length = collections.defaultdict(list)
        for w, n in self.freq.items():
            if n > RARE: by_length[len(w)].append(w)
        self.near = {w: [v for size in (len(w) - 1, len(w), len(w) + 1)
                         for v in by_length.get(size, ()) if one_edit(w, v)]
                     for w, n in self.freq.items() if n <= RARE}

class Page:
    """One page's lines as movable contents, scored through a content-by-content hit matrix."""
    def __init__(self, text, lines, hapax=False, offsets=(1, KMAX)):
        self.usable = [i for i, (head, _) in enumerate(lines) if not head]
        self.lines = [list(lines[i][1]) for i in self.usable]
        size = len(lines)
        at = {line: c for c, line in enumerate(self.usable)}
        # masks over usable positions: partner k lines above, partner k lines below
        self.above = np.zeros((len(at), len(at)), np.float32)
        self.below = np.zeros_like(self.above)
        for j in self.usable:
            for k in range(offsets[0], offsets[1] + 1):
                if j - k >= 0 and j + k < size and j - k in at and j + k in at:
                    self.above[at[j], at[j - k]] = 1
                    self.below[at[j], at[j + k]] = 1
        limit = 1 if hapax else RARE
        self.rare = [[w for w in l if text.freq[w] <= limit] for l in self.lines]
        self.t = np.array([len(r) for r in self.rare], np.float32)
        self.n = np.array([sum(text.freq[w] > RARE for w in l) for l in self.lines], np.float32)
        self.text, self.cache = text, {}
        self.G = np.zeros_like(self.above)
        for d, line in enumerate(self.lines):
            for v in line:
                if text.freq[v] > RARE: self.G[:, d] += self.column(v)

    def column(self, v):
        """For each content, how many of its rare words have v as a look-alike."""
        if v not in self.cache:
            self.cache[v] = np.array([sum(v in self.text.near[w] for w in r) for r in self.rare],
                                     np.float32)
        return self.cache[v]

    def stats(self, order=None, G=None):
        """(hits above, common words above, hits below, common words below)."""
        G = self.G if G is None else G
        t, n = self.t, self.n
        if order is not None:
            G, t, n = G[np.ix_(order, order)], t[order], n[order]
        return ((self.above * G).sum(), t @ self.above @ n, (self.below * G).sum(), t @ self.below @ n)

def contrast(b, nb, a, na):
    up, down = b / nb, a / na
    return (up - down) / ((up + down) / 2)

@functools.cache
def flips(pages):
    return (generator(f"flip:{pages}").random((FLIPS, pages)) < .5).astype(np.float32)

@functools.cache
def weights(pages):
    return generator(f"boot:{pages}").multinomial(pages, [1 / pages] * pages, BOOTS).astype(np.float64)

def score(stats):
    """A, its page-flip p both ways and its page bootstrap se."""
    s = np.array(stats, np.float64)
    total = s.sum(0)
    A = contrast(*total)
    F = flips(len(s))
    hits = F @ (s[:, 0] - s[:, 2]).astype(np.float32)
    size = F @ (s[:, 1] - s[:, 3]).astype(np.float32)
    drawn = contrast(total[0] - hits.astype(np.float64), total[1] - size.astype(np.float64),
                     total[2] + hits.astype(np.float64), total[3] + size.astype(np.float64))
    return dict(A=A, p=(1 + (drawn >= A - 1e-9).sum()) / (1 + FLIPS),
                p_rev=(1 + (drawn <= A + 1e-9).sum()) / (1 + FLIPS),
                se=contrast(*(weights(len(s)) @ s).T).std(ddof=1),
                hits_above=int(total[0]), common_above=int(total[1]),
                hits_below=int(total[2]), common_below=int(total[3]))

def judge(got):
    return dict(supported=bool(got["A"] > 0 and got["p"] <= ALPHA and got["A"] >= BAR),
                reversed=bool(got["A"] < 0 and got["p_rev"] <= ALPHA),
                refuted=bool(got["A"] + Z * got["se"] < BAR))

def plant(text, pages, orders, count, r):
    """Hit matrices with count common words above rare words replaced by their look-alikes."""
    G = [p.G.copy() for p in pages]
    slots, weight = [], []
    for i, (p, order) in enumerate(zip(pages, orders)):
        valid = p.above.sum(1)
        for j, c in enumerate(order):
            if p.t[c] and valid[j]: slots.append((i, j)); weight.append(float(p.t[c] * valid[j]))
    cumulative = list(itertools.accumulate(weight))
    used, done = set(), 0
    for _ in range(100 * count):
        if done == count: break
        i, j = r.choices(slots, cum_weights=cumulative)[0]
        p, order = pages[i], orders[i]
        w = r.choice(p.rare[order[j]])
        if not text.near[w]: continue
        d = order[r.choice(np.flatnonzero(p.above[j]).tolist())]
        spots = [x for x, u in enumerate(p.lines[d])
                 if text.freq[u] > RARE and u not in text.near[w] and (i, d, x) not in used]
        if not spots: continue
        x = r.choice(spots)
        v = r.choices(text.near[w], [text.freq[v] for v in text.near[w]])[0]
        G[i][:, d] += p.column(v) - p.column(p.lines[d][x])
        used.add((i, d, x)); done += 1
    assert done == count, (done, count)
    return G

def shuffled(pages, g): return [g.permutation(len(p.usable)) for p in pages]

def copies(reading, text):
    """The gate's 500 line-shuffled copies, unplanted and planted."""
    pages = [Page(text, lines) for _, _, lines in text.pages]

    def mean_planted(count):
        g, r = generator(f"gate:{reading}:calibration"), seed(f"gate:{reading}:calibration-plant")
        found = []
        for _ in range(CALIBRATION):
            orders = shuffled(pages, g)
            G = plant(text, pages, orders, count, r)
            total = np.sum([p.stats(o, x) for p, o, x in zip(pages, orders, G)], 0, np.float64)
            found.append(contrast(*total))
        return np.mean(found)

    g = generator(f"gate:{reading}:calibration")
    base = np.mean([sum(x[0] + x[2] for x in (p.stats(o) for p, o in zip(pages, shuffled(pages, g)))) / 2
                    for _ in range(CALIBRATION)])
    count = round(base * 2 * (TARGET / 2) / (1 - TARGET / 2))
    for _ in range(2):
        count = round(count * TARGET / mean_planted(count))
    g, r = generator(f"gate:{reading}:copies"), seed(f"gate:{reading}:plant")
    found = {"unplanted": [], "planted": []}
    for _ in range(TRIALS):
        orders = shuffled(pages, g)
        G = plant(text, pages, orders, count, r)
        found["unplanted"].append(score([p.stats(o) for p, o in zip(pages, orders)]))
        found["planted"].append(score([p.stats(o, x) for p, o, x in zip(pages, orders, G)]))
    return count, found

def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n", restval="")
        w.writeheader(); w.writerows(rows)

def gate(data):
    rows = []
    def add(text, case, trials, passed, **kw):
        rows.append(dict(text=text, case=case, trials=trials, plants="", A="", p="", se="",
                         supported="", reversed="", refuted="", passed=passed) | kw)
        print(rows[-1], flush=True)

    layout = load(data, "ZL3b")
    for name, pages in [("timm", timm(data)), *controls(data, layout).items()]:
        text = Text(pages)
        got = score([Page(text, lines).stats() for _, _, lines in pages])
        passes = got["A"] > 0 and got["p"] <= ALPHA
        add(name, "control", 1, bool(passes == (name == "timm")),
            A=f"{got['A']:.4f}", p=f"{got['p']:.5f}", se=f"{got['se']:.4f}")
    for reading in READINGS:
        count, found = copies(reading, Text(load(data, reading)))
        for case, results in found.items():
            judged = [judge(x) for x in results]
            n = {k: sum(j[k] for j in judged) for k in ("supported", "reversed", "refuted")}
            if case == "unplanted": passed = n["supported"] <= 10 and n["reversed"] <= 10
            else: passed = n["supported"] >= 400 and n["refuted"] <= 25
            add(reading, case, TRIALS, passed, plants=count if case == "planted" else 0,
                A=f"{np.mean([x['A'] for x in results]):.4f}",
                se=f"{np.mean([x['se'] for x in results]):.4f}", **n)
    write("gate.csv", rows)

def placebo(text, label):
    """Mean A when each rare word is one from a like page's line of the same index."""
    pages = [Page(text, lines) for _, _, lines in text.pages]
    pool = collections.defaultdict(list)
    for i, ((_, meta, _), p) in enumerate(zip(text.pages, pages)):
        for c, line in enumerate(p.usable):
            pool[meta, line] += [(i, w) for w in p.rare[c]]
    g = generator(f"placebo:{label}")
    total = np.zeros((4, DRAWS))
    used = dropped = 0
    for i, ((_, meta, _), p) in enumerate(zip(text.pages, pages)):
        common = [collections.Counter(w for w in l if text.freq[w] > RARE) for l in p.lines]
        for c, line in enumerate(p.usable):
            m = len(p.rare[c])
            if not m or not p.above[c].any(): continue
            donors = [w for page, w in pool[meta, line] if page != i]
            if not donors: dropped += m; continue
            used += m
            up, down = np.flatnonzero(p.above[c]), np.flatnonzero(p.below[c])
            hit = np.array([[sum(common[d][v] for d in side for v in text.near[w]) for w in donors]
                            for side in (up, down)])
            picks = g.integers(0, len(donors), (m, DRAWS))
            total[0] += hit[0][picks].sum(0)
            total[1] += m * p.n[up].sum()
            total[2] += hit[1][picks].sum(0)
            total[3] += m * p.n[down].sum()
    drawn = contrast(*total)
    return dict(A=drawn.mean(), sd=drawn.std(ddof=1), tokens=used, dropped=dropped)

def row(reading, arm, got):
    return dict(reading=reading, arm=arm, A=f"{got['A']:.4f}", se=f"{got['se']:.4f}",
                p=f"{got['p']:.5f}", p_rev=f"{got['p_rev']:.5f}",
                **{k: got[k] for k in ("hits_above", "common_above", "hits_below", "common_below")})

def run(data):
    with open(OUT / "gate.csv") as f:
        checks = list(csv.DictReader(f))
    assert len(checks) == 8, len(checks)
    if not all(r["passed"] == "True" for r in checks):
        write("verdict.csv", [dict(reading="both", verdict="control-failed")]); return
    can_refute = all(int(r["refuted"]) >= 250 for r in checks if r["case"] == "unplanted")
    rows, conditions, judged = [], [], []
    for reading in READINGS:
        text = Text(load(data, reading))
        def arm(name, language=None, **kw):
            got = score([Page(text, lines, **kw).stats() for _, meta, lines in text.pages
                         if language in (None, meta[0])])
            rows.append(row(reading, name, got))
            return got
        main = arm("main")
        arm("k1-3", offsets=(1, 3)); arm("k4-10", offsets=(4, KMAX))
        arm("A", "A"); arm("B", "B"); arm("hapax", hapax=True)
        fake = placebo(text, reading)
        j = judge(main)
        j["placebo_half"] = bool(fake["A"] >= main["A"] / 2)
        judged.append(j)
        conditions.append(dict(reading=reading, placebo_A=f"{fake['A']:.4f}",
                               placebo_sd=f"{fake['sd']:.4f}", placebo_tokens=fake["tokens"],
                               placebo_dropped=fake["dropped"], **j))
    if all(j["supported"] and j["placebo_half"] for j in judged): verdict = "explained-by-control"
    elif all(j["supported"] for j in judged): verdict = "supported"
    elif all(j["reversed"] for j in judged): verdict = "reversed"
    elif all(j["refuted"] for j in judged) and can_refute: verdict = "refuted"
    else: verdict = "undecided"
    write("arms.csv", rows)
    write("conditions.csv", conditions)
    write("verdict.csv", [dict(reading="both", verdict=verdict)])

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser())
