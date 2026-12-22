"""T889: do consecutive recipe paragraphs open alike, as an alphabetized list would?
Usage: t889_order.py gate|run REPO   (REPO holds voynich_20261028)
"""
import csv, gzip, os, random, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t889"
TEXTS = ROOT / "results/t795/texts"
HEADS = {"ZL3b": 292, "IT2a": 298}
KAPPA, NULLS, TRIAL_NULLS, TRIALS = .094, 100_000, 10_000, 1000
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")

def rnd(label): return random.Random(f"889:{label}")
def gen(label): return np.random.default_rng(rnd(label).getrandbits(128))

def words(text):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", re.sub(r"[{}]", "", text)) if w]

def key(word, units=2):
    u = UNIT.findall(word)
    if u and u[0] in ("k", "t", "p", "f"): u = u[1:]
    elif u and u[0] in ("cth", "ckh", "cph", "cfh"): u[0] = "ch"
    return "".join(u[:units])

def paragraphs(path):
    """P-locus paragraphs in file order, with their page and its variables."""
    out, meta, cur = [], {}, None
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        m = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
        if m:
            meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\w)", m.group(2) or "")); cur = None
            continue
        m = re.match(r"<([^.>]+)\.[^,]*,.(.)[^>]*>\s*(.*)", line)
        if not m or m.group(2) != "P": continue
        page, text = m.group(1), m.group(3)
        w = words(text)
        if "<%>" in text:
            cur = dict(page=page, meta=meta[page], lines=[]); out.append(cur)
        if cur is not None and w: cur["lines"].append(w)
        if "<$>" in text: cur = None
    return out

def load(repo, reading):
    return paragraphs(repo / f"voynich_20261028/data/{reading}-n.txt")

def recipes(repo, reading):
    P = [p for p in load(repo, reading) if p["meta"].get("I") == "S"]
    assert len(P) == HEADS[reading] and all(p["lines"] for p in P), (reading, len(P))
    return P

def codes(keys): return np.unique(keys, return_inverse=True)[1].astype(np.int16)
def matches(c): return int((c[1:] == c[:-1]).sum())

def expected(c):
    v = np.bincount(c)
    return float((v * (v - 1)).sum()) / len(c)

def exchange(c, draws, g):
    out = np.empty(draws, np.int32)
    for i in range(0, draws, 5000):
        q = g.permuted(np.tile(c, (min(5000, draws - i), 1)), axis=1)
        out[i:i + len(q)] = (q[:, 1:] == q[:, :-1]).sum(1)
    return out

class Null:
    """Exchange nulls for heads (h) and placebo (l); D scales the placebo to the head pair count."""
    def __init__(self, h, l, draws, g):
        self.Eh, self.El, self.scale = expected(h), expected(l), (len(h) - 1) / (len(l) - 1)
        self.h, self.l = exchange(h, draws, g), exchange(l, draws, g)
        self.d = (self.h - self.Eh) - (self.l - self.El) * self.scale

    def test(self, S, L):
        D, n = (S - self.Eh) - (L - self.El) * self.scale, len(self.h) + 1
        return dict(S=S, expected=self.Eh, L=L, expected_L=self.El, D=D,
                    p_high=(int((self.h >= S).sum()) + 1) / n, p_low=(int((self.h <= S).sum()) + 1) / n,
                    p_D=(int((self.d >= D - 1e-9).sum()) + 1) / n)

def passes(r): return r["p_high"] <= .005
def full(r): return passes(r) and r["p_D"] <= .01

def naibbe(repo):
    """The published Naibbe encoder and the pool of distinct Latin words."""
    home = repo / "voynich_20261028/controls"
    here = os.getcwd(); os.chdir(home); sys.path.insert(0, str(home))
    import naibbe_cv_vc_reuse as c
    os.chdir(here)
    c.RESPACING_MODE, c.UNAMBIGUOUS = "random", True
    c.ENABLE_SHORT_RANGE_REUSE = c.ENABLE_LONG_RANGE_REUSE = False
    text = (home / "input/nathist_book16.txt").read_text()
    pool = sorted({w for w in map(c.clean_line, text.split()) if len(w) >= 3})
    first = lambda w: c.encrypt_naibbe(w, c.naibbe_tables, c.placeholder_to_glyph, use_78=False)[0]
    return pool, first

def plant(null, h, l, share, g):
    """Trials of an exchanged head count plus a share of the non-chance pairs, beside an exchanged placebo."""
    base = exchange(h, TRIALS, g)
    S = base + g.binomial(len(h) - 1 - base, share)
    return [null.test(int(a), int(b)) for a, b in zip(S, exchange(l, TRIALS, g))]

def refuted(r): return not passes(r) and r["p_D"] > .05

def gate(repo):
    pool, first = naibbe(repo)
    texts = sorted(TEXTS.glob("seed*.txt.gz"))
    rows = []
    for reading in HEADS:
        P = recipes(repo, reading)
        lengths = [len(p["lines"]) for p in P]
        # sorted on collection: no order of the manuscript's keys survives
        h = codes(sorted(key(p["lines"][0][0]) for p in P))
        l = codes(sorted(key(p["lines"][1][0]) for p in P if len(p["lines"]) > 1))
        n, m = len(h), len(l)
        null = Null(h, l, NULLS, gen(f"gate-null:{reading}"))
        res = plant(null, h, l, KAPPA, gen(f"plant:{reading}"))
        found, missed = sum(map(full, res)), sum(map(refuted, res))

        random.seed(f"889:unsorted:{reading}")
        pick, g = rnd(f"unsorted-words:{reading}"), gen(f"unsorted-null:{reading}")
        unsorted = 0
        for _ in range(TRIALS):
            a = codes([key(first(w)) for w in pick.sample(pool, n)])
            b = codes([key(first(w)) for w in pick.sample(pool, m)])
            unsorted += full(Null(a, b, TRIAL_NULLS, g).test(matches(a), matches(b)))

        g, size, pours = gen(f"timm-null:{reading}"), sum(lengths), []
        for path in texts:
            lines = [s.split() for s in gzip.open(path, "rt").read().splitlines() if s.split()]
            for start in range(0, len(lines) - size + 1, size):
                i, a, b = start, [], []
                for k in lengths:
                    a.append(key(lines[i][0]))
                    if k > 1: b.append(key(lines[i + 1][0]))
                    i += k
                a, b = codes(a), codes(b)
                pours.append(Null(a, b, TRIAL_NULLS, g).test(matches(a), matches(b)))
        assert len(pours) == 40, len(pours)

        random.seed(f"889:sorted:{reading}")
        pick, kappa = rnd(f"sorted-words:{reading}"), []
        for _ in range(60):
            c = codes([key(first(w)) for w in sorted(pick.sample(pool, n))])
            kappa.append((matches(c) - expected(c)) / (n - 1 - expected(c)))

        timm = sum(map(full, pours))
        low = plant(null, h, l, float(np.mean(kappa)), gen(f"plant-measured:{reading}"))
        rows += [
            (reading, "heads", n, "", ""), (reading, "line2_openers", m, "", ""),
            (reading, "expected_S", f"{null.Eh:.3f}", "", ""), (reading, "expected_L", f"{null.El:.3f}", "", ""),
            (reading, "margin_plant_found", found, ">=850", found >= 850),
            (reading, "unsorted_naibbe_supported", unsorted, "<=30", unsorted <= 30),
            (reading, "timm_pours_supported", timm, "<=3", timm <= 3),
            (reading, "timm_pours_heads_pass", sum(map(passes, pours)), "", ""),
            (reading, "timm_pours_D_pass", sum(r["p_D"] <= .01 for r in pours), "", ""),
            (reading, "margin_plant_refuted", missed, "", ""),
            (reading, "sorted_naibbe_share_mean60", f"{np.mean(kappa):.4f}", "", ""),
            (reading, "plant_at_measured_share_found", sum(map(full, low)), "", ""),
            (reading, "plant_at_measured_share_refuted", sum(map(refuted, low)), "", ""),
        ]
    write("gate.csv", ("reading", "check", "value", "bar", "pass"), rows)

def write(name, header, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

FIELDS = ("reading", "arm", "n", "S", "expected", "p_high", "p_low", "m", "L", "expected_L", "D", "p_D")

def row(reading, arm, h, l, r):
    f = lambda x: f"{x:.6f}"
    return (reading, arm, len(h), r["S"], f(r["expected"]), f(r["p_high"]), f(r["p_low"]),
            len(l), r["L"], f(r["expected_L"]), f(r["D"]), f(r["p_D"]))

def observe(reading, arm, heads, placebo):
    h, l = codes(heads), codes(placebo)
    r = Null(h, l, NULLS, gen(f"observed:{arm}:{reading}")).test(matches(h), matches(l))
    return r, row(reading, arm, h, l, r)

def verdict(res, gated):
    a = list(res.values())
    if not gated: return "control-failed"
    if all(r["p_low"] <= .005 for r in a): return "reversed"
    if all(full(r) for r in a): return "supported"
    if all(passes(r) and r["p_D"] > .05 for r in a): return "explained-by-control"
    if all(not passes(r) and r["p_D"] > .05 for r in a): return "refuted"
    return "undecided"

def run(repo):
    checks = [r for r in csv.DictReader(open(OUT / "gate.csv")) if r["pass"]]
    gated = len(checks) == 6 and all(r["pass"] == "True" for r in checks)
    if not gated:
        write("verdict.csv", ("verdict",), [("control-failed",)]); return
    res, rows, cross = {}, [], []
    for reading in HEADS:
        P = recipes(repo, reading)
        two = [p for p in P if len(p["lines"]) > 1]
        for units, arm in ((2, "primary"), (1, "one_unit_key")):
            r, out = observe(reading, arm, [key(p["lines"][0][0], units) for p in P],
                             [key(p["lines"][1][0], units) for p in two])
            rows.append(out)
            if units == 2: res[reading] = r
        rows.append(observe(reading, "line2_second_word_placebo", [key(p["lines"][0][0]) for p in P],
                            [key(p["lines"][1][1]) for p in two if len(p["lines"][1]) > 1])[1])

        h = codes([key(p["lines"][0][0]) for p in P])
        at = [i for i in range(len(P) - 1) if P[i]["page"] != P[i + 1]["page"]]
        cross.append((reading, len(at), sum(int(h[i] == h[i + 1]) for i in at),
                      f"{len(at) * expected(h) / (len(h) - 1):.3f}"))

        pages = {}
        for p in load(repo, reading):
            if p["meta"].get("I") == "H" and p["meta"].get("L") == "A": pages.setdefault(p["page"], p)
        c = codes([key(p["lines"][0][0]) for p in pages.values()])
        null = exchange(c, NULLS, gen(f"observed:herbalA:{reading}"))
        S = matches(c)
        rows.append((reading, "herbal_A_page_heads", len(c), S, f"{expected(c):.6f}",
                     f"{(int((null >= S).sum()) + 1) / (NULLS + 1):.6f}",
                     f"{(int((null <= S).sum()) + 1) / (NULLS + 1):.6f}", "", "", "", "", ""))
    write("result.csv", FIELDS, rows)
    write("page_breaks.csv", ("reading", "pairs", "matches", "expected"), cross)
    write("verdict.csv", ("verdict",), [(verdict(res, gated),)])

if __name__ == "__main__":
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser())
