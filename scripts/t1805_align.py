"""T1805: align a book's entries to the recipe paragraphs, on planted sections only (results/t1805/plan.md).
Usage: python3.14 -B -s scripts/t1805_align.py dev|control|run REPO
REPO holds voynich_20261028. Only the recipe section's layout is read from the manuscript."""
import csv
import itertools
import math
import os
import random
import re
import sys
import types
from itertools import accumulate
from multiprocessing import Pool
from operator import add
from pathlib import Path
from statistics import NormalDist, mean, median, pstdev

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1805"
BOOKS = ("antidotarium", "circa")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
ROUNDS, PERMS, SEEDS, DEV_SEEDS = 3, 99, range(100, 120), range(8)
SPANS, OFFSETS = (1.0, .75, .5), (0.0, .5, 1.0)
GRID = list(itertools.product((.5, .8), (5, 20), (0.0, .5)))  # r, a, b


# words, key and paragraphs as in scripts/t889_order.py
def words(text):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", re.sub(r"[{}]", "", text)) if w]


def key(word):
    u = UNIT.findall(word)
    if u and u[0] in ("k", "t", "p", "f"):
        u = u[1:]
    elif u and u[0] in ("cth", "ckh", "cph", "cfh"):
        u[0] = "ch"
    return "".join(u[:2])


def paragraphs(path):
    out, meta, cur = [], {}, None
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        m = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
        if m:
            meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\w)", m.group(2) or ""))
            cur = None
            continue
        m = re.match(r"<([^.>]+)\.[^,]*,.(.)[^>]*>\s*(.*)", line)
        if not m or m.group(2) != "P":
            continue
        page, text = m.group(1), m.group(3)
        w = words(text)
        if "<%>" in text:
            cur = dict(page=page, meta=meta[page], lines=[])
            out.append(cur)
        if cur is not None and w:
            cur["lines"].append(w)
        if "<$>" in text:
            cur = None
    return out


class Section:
    """The layout only: paragraphs per page and the word counts without their order."""

    def __init__(self):
        path = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
        P = [p for p in paragraphs(path) if p["meta"].get("I") == "S"]
        assert len(P) == 292
        self.pages = [(page, sum(1 for _ in g)) for page, g in itertools.groupby(p["page"] for p in P)]
        self.lengths = sorted(sum(map(len, p["lines"])) for p in P)
        self.quire = [k for page, k in self.pages if page != "f58r" and page != "f58v"]
        self.gap = sum(k for _, k in self.pages[:[p for p, _ in self.pages].index("f108v") + 1])


class Naibbe:
    """The published encoder, set up as scripts/t889_order.py sets it, with pandas stood in by csv."""

    def __init__(self, repo):
        def read_csv(path):
            with open(path, encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            return {k: [r[k] for r in rows] for k in rows[0]}

        sys.modules["pandas"] = types.SimpleNamespace(read_csv=read_csv)
        home = repo / "voynich_20261028/controls"
        here = os.getcwd()
        os.chdir(home)
        sys.path.insert(0, str(home))
        import naibbe_cv_vc_reuse as c
        os.chdir(here)
        c.RESPACING_MODE, c.UNAMBIGUOUS = "random", True
        c.ENABLE_SHORT_RANGE_REUSE = c.ENABLE_LONG_RANGE_REUSE = False
        self.c = c
        text = (home / "input/nathist_book16.txt").read_text()
        self.pool = sorted({w for w in map(c.clean_line, text.split()) if len(w) >= 3})

    def head(self, word):
        c = self.c
        return key(c.encrypt_naibbe(c.clean_line(word), c.naibbe_tables, c.placeholder_to_glyph, use_78=False)[0])


def normal_scores(values):
    order, out, i = sorted(range(len(values)), key=values.__getitem__), [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        z = NormalDist().inv_cdf((i + j) / 2 / len(values))
        for k in order[i:j]:
            out[k] = z
        i = j
    return out


def book(name):
    with open(OUT / f"entries_{name}.csv", encoding="utf-8") as f:
        return [(r["title"], r["initial"], int(r["words"])) for r in csv.DictReader(f)]


class Aligner:
    """Monotone alignment of one book to one section of (head key, word count) paragraphs."""

    def __init__(self, entries, section, params):
        r, self.a, b = params
        self.initials = [e[1] for e in entries]
        keys = sorted({k for k, _ in section})
        self.keys = [keys.index(k) for k, _ in section]
        self.q = [self.keys.count(k) / len(section) for k in range(len(keys))]
        w = normal_scores([n for _, n in section])
        base, f = b - .5 * math.log(1 - r * r), r * r / (2 * (1 - r * r))
        g = r / (1 - r * r)
        self.rows = [[base - f * (z * z + y * y) + g * z * y for y in w]
                     for z in normal_scores([e[2] for e in entries])]

    def vectors(self, order, pairs):
        counts = {}
        for i, j in pairs:
            counts.setdefault(self.initials[order[i]], [0] * len(self.q))[self.keys[j]] += 1
        out = {}
        for letter in set(self.initials):
            c = counts.get(letter, [0] * len(self.q))
            total = sum(c) + self.a
            h = [math.log((n + self.a * q) / total / q) for n, q in zip(c, self.q)]
            out[letter] = [h[k] for k in self.keys]
        return out

    def match(self, order, h):
        prev = [0.0] * (len(self.keys) + 1)
        D = [prev]
        for i in order:
            s = map(add, self.rows[i], h[self.initials[i]])
            prev = list(accumulate(map(max, map(add, prev, s), prev[1:]), max, initial=0.0))
            D.append(prev)
        i, j, pairs = len(order), len(self.keys), []
        while i and j:
            if D[i][j] == D[i - 1][j]:
                i -= 1
            elif D[i][j] == D[i][j - 1]:
                j -= 1
            else:
                i, j = i - 1, j - 1
                pairs.append((i, j))
        return D[-1][-1], pairs

    def best(self, order):
        n, J, top = len(order), len(self.keys), None
        for span, offset in itertools.product(SPANS, OFFSETS):
            K = round(span * n)
            s = round(offset * max(J - K, 0))
            pairs = [(int(m * n / K), s + m) for m in range(min(K, J))]
            for _ in range(ROUNDS):
                score, pairs = self.match(order, self.vectors(order, pairs))
            if top is None or score > top[0]:
                top = score, pairs
        return top


def plant(section, naibbe, entries, arm, label):
    """A section of 292 (head key, word count) paragraphs, and {paragraph: entry} for the book's entries in it."""
    rng = random.Random(f"1805:plant:{label}")
    random.seed(f"1805:naibbe:{label}")  # the encoder draws from the global generator
    counts = [k for _, k in section.pages]
    slots = sum(counts)
    lost = [] if arm["clean"] else [rng.choice(section.quire) for _ in range(4)]
    T = slots + sum(lost)
    filler = lambda: (naibbe.head(rng.choice(naibbe.pool)), rng.choice(section.lengths), None)
    out = []
    if arm["kind"] == "book":
        keep = sorted(rng.sample(range(len(entries)), round(arm["k"] * len(entries))))
        start = rng.randrange(T - len(keep) + 1)
        scale = median(section.lengths) / median(e[2] for e in entries)
        for t in range(T):
            if start <= t < start + len(keep):
                i = keep[t - start]
                length = max(1, round(entries[i][2] * scale * math.exp(arm["s"] * rng.gauss(0, 1))))
                out.append((naibbe.head(entries[i][0]), length, i))
            else:
                out.append(filler())
    elif arm["kind"] == "fillers":
        out = [filler() for _ in range(T)]
    else:  # drifting head habit, as scripts/t1797_graded.py
        bykey = {}
        for w in naibbe.pool:
            bykey.setdefault(naibbe.head(w), []).append(w)
        common = [k for k in sorted(bykey) if len(bykey[k]) >= 5]
        fav = rng.sample(common, 3)
        pages = counts[:]
        at = [p for p, _ in section.pages].index("f108v") + 1
        pages[at:at] = lost
        for k in pages:
            fav = [f if rng.random() < arm["keep"] else rng.choice(common) for f in fav]
            for _ in range(k):
                w = rng.choice(bykey[rng.choice(fav)]) if rng.random() < arm["q"] else rng.choice(naibbe.pool)
                out.append((naibbe.head(w), rng.choice(section.lengths), None))
    del out[section.gap:section.gap + sum(lost)]
    assert len(out) == slots
    return [(k, n) for k, n, _ in out], {j: i for j, (_, _, i) in enumerate(out) if i is not None}


def arm(name, kind, clean=False, **kw):
    return dict(name=name, kind=kind, clean=clean, **kw)


ARMS = ([arm("clean", "book", clean=True, k=1.0, s=0.0), arm("fillers", "fillers")]
        + [arm(f"k{k} s{s}", "book", k=k, s=s) for k in (1.0, .75, .5) for s in (.3, .6)]
        + [arm(f"drift {keep} {q}", "drift", keep=keep, q=q) for keep, q in ((.67, .5), (.9, .5))])


def blocks(entries):
    return [[i for i, _ in g] for _, g in itertools.groupby(enumerate(entries), key=lambda t: t[1][1])]


def init(repo):
    global SECTION, NAIBBE
    SECTION, NAIBBE = Section(), Naibbe(repo)


def dev_trial(job):
    name, params, seed = job
    entries = book(name)
    section, _ = plant(SECTION, NAIBBE, entries, arm("dev", "book", k=.75, s=.3), f"dev:{name}:{seed}")
    A, B, rng = Aligner(entries, section, params), blocks(entries), random.Random(f"1805:devnull:{name}:{seed}")
    score = A.best(list(range(len(entries))))[0]
    null = [A.best([i for b in rng.sample(B, len(B)) for i in b])[0] for _ in range(49)]
    return (score - mean(null)) / pstdev(null)


def trial(job):
    params, name, a, seed = job
    entries = book(name)
    section, truth = plant(SECTION, NAIBBE, entries, a, f"{a['name']}:{name}:{seed}")
    A, B = Aligner(entries, section, params), blocks(entries)
    rng = random.Random(f"1805:null:{a['name']}:{name}:{seed}")
    score, pairs = A.best(list(range(len(entries))))
    above = done = 0
    while done < PERMS and above < 5:
        above += A.best([i for b in rng.sample(B, len(B)) for i in b])[0] >= score
        done += 1
    p = (1 + above) / (1 + done)
    right = sum(truth.get(j) == i for i, j in pairs)
    return (name, a["name"], seed, f"{score:.6f}", done, above, f"{p:.4f}", int(above == 0 and done == PERMS),
            int(above < 5), right, len(truth))


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def dev(pool):
    jobs = [(name, g, s) for g in GRID for name in BOOKS for s in DEV_SEEDS]
    z = pool.map(dev_trial, jobs, chunksize=1)
    rows = [(*g, f"{mean(v for (_, p, _), v in zip(jobs, z) if p == g):.4f}",
             *(f"{mean(v for (n, p, _), v in zip(jobs, z) if p == g and n == name):.4f}" for name in BOOKS))
            for g in GRID]
    write(OUT / "dev.csv", ("r", "a", "b", "mean_z", *BOOKS), rows)


def run(pool, arms, stem):
    with open(OUT / "dev.csv") as f:
        top = max(csv.DictReader(f), key=lambda r: float(r["mean_z"]))
    params = (float(top["r"]), int(top["a"]), float(top["b"]))
    jobs = [(params, name, a, s) for a in arms for name in BOOKS for s in SEEDS]
    rows = []
    for row in pool.imap(trial, jobs, chunksize=1):
        rows.append(row)
        if len(rows) % len(SEEDS) == 0:
            print(row[1], row[0], sum(r[7] for r in rows[-len(SEEDS):]), flush=True)
    write(OUT / f"{stem}trials.csv", ("book", "arm", "seed", "score", "nulls", "nulls_above", "p", "found_01",
                               "found_05", "entries_right", "entries_present"), rows)
    summary = []
    for i in range(0, len(rows), len(SEEDS)):
        r = rows[i:i + len(SEEDS)]
        present = sum(x[10] for x in r)
        summary.append((r[0][0], r[0][1], len(r), sum(x[7] for x in r), sum(x[8] for x in r),
                        f"{sum(x[9] for x in r) / present:.4f}" if present else ""))
    write(OUT / f"{stem}summary.csv", ("book", "arm", "seeds", "found_01", "found_05", "share_entries_right"), summary)


if __name__ == "__main__":
    mode, repo = sys.argv[1], Path(sys.argv[2]).expanduser()
    with Pool(2, initializer=init, initargs=(repo,)) as pool:
        if mode == "dev":
            dev(pool)
        elif mode == "control":
            run(pool, ARMS[:1], "control_")
        else:
            run(pool, ARMS[1:], "")
