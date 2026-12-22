"""T902: does the link between neighbor words' cores carry across a line break?
Usage: t902_corebreak.py gate|run REPO   (REPO holds voynich_20261028)
"""
import collections, csv, math, random, re, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "results/t902"
READINGS = ("ZL3b", "IT2a")
EDGES = ("first-second", "penultimate-last")
ARMS = ("cross", "skip", *EDGES)
KAPPA, TRIALS = 30, 500
BAR, Z_SUPPORT, Z = .3, 2.576, 1.96
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
# case: how each arm is planted, then the bars on the verdicts it returns
LINKED, EXCHANGED = ("linked", 0), ("exchanged", 0)
CASES = {
    "carried": (LINKED, EXCHANGED, (("supported", ">=", 450),)),
    "reset": (EXCHANGED, EXCHANGED, (("refuted", ">=", 350), ("supported", "<=", 10))),
    "near": (LINKED, LINKED, (("supported", "<=", 50),)),
    "altered40": (("linked", .4), EXCHANGED, ()),
    "altered60": (("linked", .6), EXCHANGED, ()),
}

def units(word): return UNIT.findall(word)

def core(word): return ".".join(units(word)[1:-1])

def near(a, b):
    """Within one unit edit of each other."""
    x, y = units(a), units(b)
    if len(x) > len(y): x, y = y, x
    if len(x) == len(y): return sum(p != q for p, q in zip(x, y)) <= 1
    return len(y) == len(x) + 1 and any(x == y[:i] + y[i + 1:] for i in range(len(y)))

def words(text):
    """(word, whether a drawing gap precedes it) for one locus."""
    text = re.sub(r"<!.*?>", "", text).replace("<->", "|").replace("<~>", "|")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    out, drawing = [], False
    for i, part in enumerate(re.split(r"([.,|\s]+)", re.sub(r"[{}]", "", text))):
        if i % 2: drawing = "|" in part
        elif part: out.append((part, drawing and bool(out)))
    return out

def load(repo, reading):
    """Paragraphs of the A and B pages: (page, language, [(words, opens the paragraph)])."""
    out, lang, current = [], {}, None
    for line in open(repo / f"voynich_20261028/data/{reading}-n.txt", encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        m = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
        if m:
            found = re.search(r"\$L=(\w)", m.group(2) or "")
            lang[m.group(1)] = found.group(1) if found else "-"
            continue
        m = re.match(r"<([^.>]+)\.[^,]*,.(.)[^>]*>\s*(.*)", line)
        if not m or m.group(2) != "P": continue
        page, text = m.group(1), m.group(3)
        if lang[page] not in ("A", "B"): continue
        head = "<%>" in text
        if head or current is None or current[0] != page:
            current = (page, lang[page], [])
            out.append(current)
        current[2].append((words(text), head))
        if "<$>" in text: current = None
    return out

def arm_pairs(paragraphs, arm, keep_near=False):
    """(page, language, source core, target core) of one arm; paragraph first lines give none."""
    out = []
    for page, lang, lines in paragraphs:
        for i, (w, head) in enumerate(lines):
            if head or len(w) < 2: continue
            w_ = [x for x, _ in w]
            found = []
            if arm == "mid":
                found = [(w_[j], w_[j + 1]) for j in range(1, len(w_) - 2)]
            elif arm == "drawing":
                found = [(w_[j], w_[j + 1]) for j in range(len(w_) - 1) if w[j + 1][1]]
            elif arm == "first-second":
                found = [(w_[0], w_[1])]
            elif arm == "penultimate-last":
                found = [(w_[-2], w_[-1])]
            else:
                j = i + (1 if arm == "cross" else 2)
                if j < len(lines) and len(lines[j][0]) >= 2:
                    found = [(w_[-1], lines[j][0][0][0])]
            out += [(page, lang, core(a), core(b)) for a, b in found if keep_near or not near(a, b)]
    return out

class Model:
    """Core pair counts of mid-line pairs, scored for a page from all other pages."""
    def __init__(self, mid):
        self.counts = {}
        for page, lang, a, b in mid:
            for key in (lang, (lang, page)):
                t = self.counts.setdefault(key, [collections.Counter(), collections.Counter(),
                                                 collections.Counter(), 0])
                t[0][a, b] += 1; t[1][a] += 1; t[2][b] += 1; t[3] += 1
        self.types = {lang: len(self.counts[lang][2]) for lang in "AB"}
        self.follow = collections.defaultdict(set)
        for _, lang, a, b in mid: self.follow[lang, a].add(b)

    def matrix(self, lang, page, sources, targets):
        """log P(target | source) / P(target) for every source and target."""
        pair, src, tgt, n = self.counts[lang]
        own = self.counts.get((lang, page), [collections.Counter()] * 3 + [0])
        q = np.array([tgt[b] - own[2][b] + .5 for b in targets]) / (n - own[3] + .5 * self.types[lang])
        where = collections.defaultdict(list)
        for j, b in enumerate(targets): where[b].append(j)
        out = np.empty((len(sources), len(targets)))
        for i, a in enumerate(sources):
            ab = np.zeros(len(targets))
            for b in sorted(self.follow.get((lang, a), ())):
                if b in where: ab[where[b]] = pair[a, b] - own[0][a, b]
            out[i] = np.log(ab / q + KAPPA) - math.log(src[a] - own[1][a] + KAPPA)
        return out

def page_stat(matrix):
    """Observed minus exchange mean, and exchange variance, of the sum of the diagonal."""
    k = len(matrix)
    centred = matrix - matrix.mean(0) - matrix.mean(1)[:, None] + matrix.mean()
    return np.trace(matrix) - matrix.sum() / k, (centred ** 2).sum() / (k - 1)

def by_page(pairs):
    out = collections.defaultdict(list)
    for page, lang, a, b in pairs: out[page, lang].append((a, b))
    return out

def total(stats):
    """Sum of (pairs, excess, variance, expected) over pages."""
    return [sum(s[i] for s in stats) for i in range(4)]

def measure(model, pairs, rate):
    stats = []
    for (page, lang), v in by_page(pairs).items():
        if len(v) < 2: continue
        excess, var = page_stat(model.matrix(lang, page, [a for a, _ in v], [b for _, b in v]))
        stats.append((len(v), excess, var, len(v) * rate[lang]))
    n, excess, var, expected = total(stats)
    return dict(pairs=n, pages=len(stats), excess=excess, expected=expected,
                R=excess / expected, se=math.sqrt(var) / expected, z=excess / math.sqrt(var))

def rates(model, mid):
    """Mid-line excess per pair of each language."""
    out = {}
    for lang in "AB":
        got = measure(model, [p for p in mid if p[1] == lang], {lang: 1})
        out[lang] = got["excess"] / got["pairs"]
    return out

def judge(arms):
    """One reading's verdict conditions."""
    cross, skip = arms["cross"], arms["skip"]
    d, se_d = cross["R"] - skip["R"], math.hypot(cross["se"], skip["se"])
    carries = cross["R"] >= BAR and cross["z"] >= Z_SUPPORT
    bound = cross["R"] + Z * cross["se"] < BAR
    edges = all(arms[x]["R"] >= BAR and arms[x]["z"] >= Z_SUPPORT for x in EDGES)
    return dict(D=d, se_D=se_d, carries=carries, supported=carries and d >= Z * se_d,
                bound=bound, edges=edges, refuted=bound and edges)

def verdict(judged):
    if all(j["supported"] for j in judged): return "supported"
    if all(j["carries"] for j in judged): return "explained-by-control"
    if all(j["bound"] for j in judged):
        return "refuted" if all(j["edges"] for j in judged) else "control-failed"
    return "undecided"

class Plant:
    """Mid-line pairs drawn page by page at each arm's pair counts."""
    def __init__(self, paragraphs):
        mid = arm_pairs(paragraphs, "mid")
        model = Model(mid)
        self.rate = rates(model, mid)
        firsts = {lang: [core(w[0][0]) for _, l, lines in paragraphs if l == lang
                         for w, head in lines if not head and len(w) >= 2] for lang in "AB"}
        types = {lang: list(dict.fromkeys(v)) for lang, v in firsts.items()}
        self.firsts = {lang: np.array([types[lang].index(b) for b in v]) for lang, v in firsts.items()}
        counts = {x: collections.Counter(p[0] for p in arm_pairs(paragraphs, x)) for x in ARMS}
        self.pages = []
        for (page, lang), v in by_page(mid).items():
            matrix = model.matrix(lang, page, [a for a, _ in v], [b for _, b in v] + types[lang])
            need = {x: min(counts[x][page], len(v)) for x in ARMS}
            self.pages.append((lang, len(v), need, matrix))

    def arm(self, name, how, altered, g):
        stats = []
        for lang, n, need, matrix in self.pages:
            k = need[name]
            if k < 2: continue
            rows = g.permutation(n)[:k]
            cols = rows.copy() if how == "linked" else g.integers(0, n, k)
            if altered:
                swap = np.flatnonzero(g.random(k) < altered)
                cols[swap] = n + self.firsts[lang][g.integers(0, len(self.firsts[lang]), len(swap))]
            excess, var = page_stat(matrix[np.ix_(rows, cols)])
            stats.append((k, excess, var, k * self.rate[lang]))
        n, excess, var, expected = total(stats)
        return dict(pairs=n, R=excess / expected, se=math.sqrt(var) / expected, z=excess / math.sqrt(var))

def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n", restval="")
        w.writeheader(); w.writerows(rows)

def gate(repo):
    rows = []
    for reading in READINGS:
        plant = Plant(load(repo, reading))
        for case, (cross, skip, bars) in CASES.items():
            g = np.random.default_rng(random.Random(f"902:gate:{reading}:{case}").getrandbits(128))
            found = dict(supported=0, refuted=0)
            seen = collections.defaultdict(list)
            for _ in range(TRIALS):
                arms = {"cross": plant.arm("cross", *cross, g), "skip": plant.arm("skip", *skip, g)}
                arms.update({x: plant.arm(x, *LINKED, g) for x in EDGES})
                judged = judge(arms)
                for x in found: found[x] += judged[x]
                for x in ARMS:
                    for key in ("R", "se"): seen[x, key].append(arms[x][key])
            out = dict(reading=reading, case=case, trials=TRIALS, **found)
            for x in ARMS:
                out[f"{x}_pairs"] = arms[x]["pairs"]
                for key in ("R", "se"): out[f"{x}_{key}"] = f"{np.mean(seen[x, key]):.4f}"
            out["bar"] = " ".join(f"{name}{sign}{bar}" for name, sign, bar in bars)
            if bars:
                out["passed"] = all(found[name] >= bar if sign == ">=" else found[name] <= bar
                                    for name, sign, bar in bars)
            else:
                out["passed"] = ""
            rows.append(out)
            print(reading, case, found, out["passed"], flush=True)
    write("gate.csv", rows)

def measured(reading, variant, scope, arm, got):
    return dict(reading=reading, variant=variant, language=scope, arm=arm, pairs=got["pairs"],
                pages=got["pages"], excess=f"{got['excess']:.4f}", expected=f"{got['expected']:.4f}",
                R=f"{got['R']:.4f}", se=f"{got['se']:.4f}", z=f"{got['z']:.3f}")

def run(repo):
    with open(OUT / "gate.csv") as f:
        checks = [r["passed"] for r in csv.DictReader(f) if r["bar"]]
    assert len(checks) == 6, len(checks)
    if not all(x == "True" for x in checks):
        write("verdict.csv", [dict(reading="both", verdict="control-failed")]); return
    rows, judged, lines = [], [], []
    for reading in READINGS:
        paragraphs = load(repo, reading)
        for variant, keep in (("main", False), ("near_kept", True)):
            mid = arm_pairs(paragraphs, "mid", keep)
            model = Model(mid)
            rate = rates(model, mid)
            found = {x: arm_pairs(paragraphs, x, keep) for x in ("mid", *ARMS, "drawing")}
            for scope in ("all", "A", "B"):
                arms = {}
                for x, pairs in found.items():
                    chosen = [p for p in pairs if scope == "all" or p[1] == scope]
                    arms[x] = measure(model, chosen, rate)
                    rows.append(measured(reading, variant, scope, x, arms[x]))
                j = judge(arms)
                lines.append(dict(reading=reading, variant=variant, language=scope,
                                  D=f"{j['D']:.4f}", se_D=f"{j['se_D']:.4f}",
                                  **{k: j[k] for k in ("carries", "supported", "bound", "edges", "refuted")}))
                if variant == "main" and scope == "all": judged.append(j)
    write("arms.csv", rows)
    write("conditions.csv", lines)
    write("verdict.csv", [dict(reading="both", verdict=verdict(judged))])

if __name__ == "__main__":
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser())
