"""T935: does a page repeat a word's own ch/sh, k/t or a/o choice?
Usage: t935_same.py gate|run DATA   (DATA holds voynich_20261028, voynich_phase6, voynich_phase28)
"""
import collections, csv, random, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t913_above as base

OUT = HERE.parent / "results/t935"
FEATURES = {"ch": (0, 0), "sh": (0, 1), "k": (1, 0), "t": (1, 1), "a": (2, 0), "o": (2, 1)}
NAMES = ("ch/sh", "k/t", "a/o")
MINIMUM, DRAWS, COPIES, BLOCK = 10, 10_000, 200, 8
FLOOR, ALPHA, REFUTE, PLACEBO_ALPHA = .005, .005, .0025, .05
WORDS = ("supported", "explained", "reversed", "refuted", "undecided")

def generator(label):
    return np.random.default_rng(random.Random(f"935:{label}").getrandbits(128))

def mean(x): return x.mean() if len(x) else np.nan

class Uses:
    """Every glyph with a twin, and the same-word and other-word pairs that score it."""
    def __init__(self, pages):
        rows, edges, words, sections = [], [], {}, {}
        for page, (_, meta, lines) in enumerate(pages):
            section, at = sections.setdefault(meta, len(sections)), 0
            for head, line in lines:
                for n, w in enumerate(line):
                    edge = (line[n - 1][-1] if n else "", line[n + 1][0] if n + 1 < len(line) else "")
                    for x, u in enumerate(w):
                        if u in FEATURES:
                            f, v = FEATURES[u]
                            word = words.setdefault((f, w[:x] + ("*",) + w[x + 1:]), len(words))
                            rows.append((page, at, f, word, v, section, not head))
                            edges.append(edge)
                    at += 1
        page, at, feature, word, v, section, eligible = np.array(rows).T
        self.page, self.feature, self.word, self.v, self.P = page, feature, word, v.astype(float), len(pages)
        self.stratum = np.unique(np.stack([word, section], 1), axis=0, return_inverse=True)[1].ravel()
        self.N = np.bincount(self.stratum)
        self.order = np.argsort(self.stratum, kind="stable")
        counted = self.N[self.stratum] >= MINIMUM

        section_of = {int(p): int(s) for p, s in zip(page, section)}
        following, last = {}, {}
        for p in sorted(section_of):
            if section_of[p] in last: following[last[section_of[p]]] = p
            last[section_of[p]] = p

        on_page = collections.defaultdict(list)
        for i in np.flatnonzero(counted & eligible.astype(bool)):
            on_page[int(page[i]), int(feature[i])].append(int(i))
        same, other, next_same, next_other = [], [], [], []
        later = 0
        for (p, f), uses in on_page.items():
            seen = {}
            for s, i in enumerate(uses):
                previous = seen.get(word[i])
                seen[word[i]] = (s, i)
                if previous is None: continue
                sj, j = previous
                if at[i] - at[j] < 2: continue
                found = [(abs(s - sy - (s - sj)), y) for sy, y in enumerate(uses[:s])
                         if word[y] != word[i] and at[i] - at[y] >= 2]
                if not found: continue
                closest = min(x[0] for x in found)
                matched = [y for gap, y in found if gap == closest]
                n = len(same)
                same.append((i, j))
                other += [(i, y, n, 1 / len(matched)) for y in matched]
                ahead = on_page.get((following.get(p), f), [])
                a = [x for x in ahead if word[x] == word[i]]
                b = [x for x in ahead if word[x] != word[i]]
                if a and b:
                    m = next_same[-1][2] + 1 if next_same else 0
                    next_same += [(i, x, m, 1 / len(a)) for x in a]
                    next_other += [(i, x, m, 1 / len(b)) for x in b]
        self.i, self.j = np.array(same).T
        self.other, self.next_same, self.next_other = (self.columns(t) for t in (other, next_same, next_other))

        f, language = feature[self.i], np.array([meta[0] for _, meta, _ in pages])[page[self.i]]
        differ = [[x != y for x, y in zip(edges[i], edges[j])] for i, j in same]
        self.subsets = {name: f == k for k, name in enumerate(NAMES)}
        self.subsets |= {name: language == name for name in "AB"}
        self.subsets |= {"edges-both-differ": np.array([all(x) for x in differ]),
                         "edges-either-differs": np.array([any(x) for x in differ])}

    @staticmethod
    def columns(rows):
        a, b, n, w = np.array(rows).T
        return a.astype(int), b.astype(int), n.astype(int), w

    def c(self, r, e, a, b):
        return r[a] * r[b] - np.where(self.stratum[a] == self.stratum[b], e[self.stratum[a]], 0)

    def pooled(self, r, e, table, size):
        a, b, n, w = table
        return np.bincount(n, w * self.c(r, e, a, b), size)

    def stats(self, v, full=False):
        """D, D' and, when full, D on each subset and the page-habit size."""
        p = np.bincount(self.stratum, v) / self.N
        r = v - p[self.stratum]
        e = -p * (1 - p) / np.maximum(self.N - 1, 1)
        habit = self.pooled(r, e, self.other, len(self.i))
        d = self.c(r, e, self.i, self.j) - habit
        size = self.next_same[2][-1] + 1
        ahead = self.pooled(r, e, self.next_same, size) - self.pooled(r, e, self.next_other, size)
        out = [d.mean(), ahead.mean()]
        if full: out += [mean(d[m]) for m in self.subsets.values()] + [habit.mean()]
        return np.array(out)

    def shuffled(self, g):
        out = self.v.copy()
        out[self.order] = self.v[np.lexsort((g.random(len(self.v)), self.stratum))]
        return out

    def null(self, label, full=False):
        g = generator(f"{label}:null")
        return np.array([self.stats(self.shuffled(g), full) for _ in range(DRAWS)])

def p_values(obs, null):
    up = (1 + (null >= obs).sum(0)) / (1 + len(null))
    down = (1 + (null <= obs).sum(0)) / (1 + len(null))
    return up, down

def read(obs, up, down):
    D, ahead = obs[0], obs[1]
    if D >= FLOOR and up[0] <= ALPHA:
        return "explained" if ahead >= D / 3 and up[1] <= PLACEBO_ALPHA else "supported"
    if D <= -FLOOR and down[0] <= ALPHA: return "reversed"
    return "refuted" if D < REFUTE else "undecided"

def copy_page_word(x, g, rate):
    """A word's later use on a page copies its previous one."""
    v, last, hit = x.shuffled(g), {}, g.random(len(x.v)) < rate
    for i, key in enumerate(zip(x.page.tolist(), x.stratum.tolist())):
        if key in last and hit[i]: v[i] = v[last[key]]
        last[key] = i
    return v

def copy_page_habit(x, g, rate):
    """A use copies the feature's previous use on the page, whatever the word."""
    v, last, hit = x.shuffled(g), {}, g.random(len(x.v)) < rate
    for i, key in enumerate(zip(x.page.tolist(), x.feature.tolist())):
        if key in last and hit[i]: v[i] = v[last[key]]
        last[key] = i
    return v

def frame_block(x, g, rate):
    """Each word has its own random value in each block of pages."""
    v = x.shuffled(g)
    value = g.integers(0, 2, (x.word.max() + 1, x.P // BLOCK + 1))
    hit = g.random(len(v)) < rate
    v[hit] = value[x.word[hit], x.page[hit] // BLOCK]
    return v

def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n", restval="")
        w.writeheader(); w.writerows(rows)

def gate(data):
    rows = []
    def add(text, case, x, results, passed, rate=""):
        count = collections.Counter(read(*r) for r in results)
        obs = np.mean([r[0] for r in results], 0)
        rows.append(dict(text=text, case=case, pairs=len(x.i), copies=len(results), rate=rate,
                         D=f"{obs[0]:.5f}", D_next=f"{obs[1]:.5f}",
                         p=f"{results[0][1][0]:.5f}" if len(results) == 1 else "",
                         **{k: count[k] for k in WORDS}, passed=passed(count)))
        print(rows[-1], flush=True)

    layout = base.load(data, "ZL3b")
    wanted = dict(timm=lambda n: n["supported"] == 1,
                  naibbe=lambda n: n["supported"] + n["reversed"] == 0,
                  latin=lambda n: "beside", italian=lambda n: "beside")
    for name, pages in [("timm", base.timm(data)), *base.controls(data, layout).items()]:
        x = Uses(pages)
        obs = x.stats(x.v)
        add(name, "control", x, [(obs, *p_values(obs, x.null(name)))], wanted[name])

    cells = [("unplanted", None, "", lambda n: n["supported"] <= 10 and n["reversed"] <= 10),
             ("word", copy_page_word, .1, lambda n: n["supported"] >= 180),
             ("frame-block", frame_block, .4, lambda n: n["supported"] <= 10),
             ("page-habit", copy_page_habit, .2, lambda n: n["supported"] <= 20)]
    for reading in base.READINGS:
        x = Uses(base.load(data, reading))
        null = x.null(reading)
        for case, plant, rate, passed in cells:
            g, results = generator(f"{reading}:{case}"), []
            for _ in range(COPIES):
                obs = x.stats(x.shuffled(g) if plant is None else plant(x, g, rate))
                results.append((obs, *p_values(obs, null)))
            add(reading, case, x, results, passed, rate)
    write("gate.csv", rows)

def run(data):
    with open(OUT / "gate.csv") as f:
        checks = list(csv.DictReader(f))
    assert len(checks) == 12, len(checks)
    if any(r["passed"] == "False" for r in checks):
        write("verdict.csv", [dict(reading="both", verdict="control-failed")]); return
    can_refute = all(int(r["refuted"]) >= 150 for r in checks if r["case"] == "unplanted")
    rows, found = [], []
    for reading in base.READINGS:
        x = Uses(base.load(data, reading))
        obs, null = x.stats(x.v, True), x.null(reading, True)
        up, down = p_values(obs, null)
        arms = [("main", len(x.i)), ("next-page", x.next_same[2][-1] + 1),
                *((name, m.sum()) for name, m in x.subsets.items()), ("page-habit", len(x.i))]
        rows += [dict(reading=reading, arm=arm, pairs=int(n), D=f"{obs[k]:.5f}", sd=f"{null[:, k].std():.5f}",
                      p=f"{up[k]:.5f}", p_rev=f"{down[k]:.5f}") for k, (arm, n) in enumerate(arms)]
        found.append((obs, up, down, read(obs, up, down)))
    words = [f[3] for f in found]
    met = all(w in ("supported", "explained") for w in words)
    if met and "explained" in words: verdict = "explained-by-control"
    elif met: verdict = "supported"
    elif all(w == "reversed" for w in words): verdict = "refuted (direction reversed)"
    elif all(f[0][0] < REFUTE for f in found) and can_refute: verdict = "refuted"
    else: verdict = "undecided"
    write("arms.csv", rows)
    write("verdict.csv", [dict(reading="both", verdict=verdict)])

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser())
