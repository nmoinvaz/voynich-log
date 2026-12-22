"""T932: do longer Voynich words have shorter inner syllables? Plan: results/t932/plan.md.
Usage: t932_run.py DL REPO OUTDIR STEP
STEP: gate | score | beside
gate reads only the manuscript's type counts per syllable count. score and beside refuse unless plan.sha256 matches plan.md
and every gate row passed."""
import csv, hashlib, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t859_surprisal as B
from t884_reader import bible_tokens
from t918_run import parse

SEED = 932
READINGS = ("ZL3b", "IT2a")
UNITS = {"eva": re.compile(r"ch|sh|[a-z]"), "runs": re.compile(r"ch|sh|e+|i+|[a-z]")}
BAR, NDRAW, NCHAIN, NWORDS, OFFSETS = -.165, 300, 20, 23039, (0, .4)


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def sukhotin(types):
    adj = defaultdict(Counter)
    for t in types:
        for a, b in zip(t, t[1:]):
            if a != b: adj[a][b] += 1; adj[b][a] += 1
    score = {g: sum(c.values()) for g, c in adj.items()}; vowels = set()
    while score:
        g = max(sorted(score), key=score.get)
        if score[g] <= 0: break
        vowels.add(g); del score[g]
        for h in score: score[h] -= 2 * adj[h][g]
    return vowels


def syllables(t, vowels):
    """Syllable lengths."""
    out, start, i, n = [], 0, 0, len(t)
    while i < n:
        if t[i] in vowels:
            while i < n and t[i] in vowels: i += 1
            out.append(i - start); start = i
        else: i += 1
    if out: out[-1] += n - start
    return out


def points(words):
    """(syllable count capped at 5, mean inner syllable length) of each type with 3 or more, and the vowels."""
    types = sorted(set(words)); vowels = sukhotin(types); x, y = [], []
    for t in types:
        s = syllables(t, vowels)
        if len(s) >= 3: x.append(min(len(s), 5)); y.append(sum(s[1:-1]) / (len(s) - 2))
    return np.array(x, float), np.array(y), vowels


def slope(x, y):
    d = x - x.mean(); sxx = (d * d).sum(); b = (d * y).sum() / sxx
    res = y - y.mean() - b * d
    return float(b), float(math.sqrt((d * d * res * res).sum()) / sxx)


def call(b, se):
    if b >= BAR and b + 2 * se < 0: return "natural-like"
    if b + 2 * se < BAR or b - 2 * se > 0: return "off-natural"
    return "neither"


def chain(words, order, ntok, rng):
    nxt = defaultdict(list)
    for w in words:
        s = ("^",) * order + w + ("$",)
        for i in range(order, len(s)): nxt[s[i - order:i]].append(s[i])
    out = []
    while len(out) < ntok:
        h, w = ("^",) * order, []
        while True:
            c = rng.choice(nxt[h])
            if c == "$" or len(w) > 25: break
            w.append(c); h = h[1:] + (c,)
        out.append(tuple(w))
    return out


def manuscript(dl):
    """Per reading: (page, language, words) for every page kept."""
    out = {}
    for reading in READINGS:
        meta, pages, *_ = parse((Path(dl) / f"ivtff/{reading}-n.txt").read_text(encoding="utf-8"))
        out[reading] = [(p, meta[p]["L"], w) for p, w in pages.items()]
    return out


def tokens(pages, units, lang=None, without=None):
    return [tuple(UNITS[units].findall(w)) for p, l, ws in pages if p != without and lang in (None, l) for w in ws]


def controls(dl, repo):
    """(row, name, words) for every control text."""
    for lang in B.NAT:
        w = bible_tokens(dl, lang)[0]
        for f in OFFSETS:
            a = int(f * len(w))
            if a + NWORDS <= len(w): yield "bible", f"{lang}-{f}", [tuple(x) for x in w[a:a + NWORDS]]
    naibbe = [tuple(B.TOK.findall(x)) for l in B.naibbe(repo) for x in l]
    for f in OFFSETS:
        a = int(f * len(naibbe))
        yield "naibbe", f"naibbe-{f}", naibbe[a:a + NWORDS]
    latin = [tuple(x) for x in bible_tokens(dl, "Latin")[0][:NWORDS]]
    for order in (1, 2, 3):
        yield f"chain{order}", f"chain{order}-latin", chain(latin, order, NWORDS, prand(f"chain{order}-latin"))
    for i, t in enumerate(B.timm()):
        yield "timm", f"timm-{i}", [tuple(B.TOK.findall(x)) for l in t for x in l][:NWORDS]


def redraw(x, y, margins, rng):
    calls = Counter()
    for _ in range(NDRAW):
        idx = np.concatenate([rng.choice(np.flatnonzero(x == k), n, replace=True) for k, n in margins.items() if (x == k).any()])
        calls[call(*slope(x[idx], y[idx]))] += 1
    return calls["natural-like"] / NDRAW, calls["off-natural"] / NDRAW


def write(path, rows):
    with open(path, "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)


def gate(dl, repo, out):
    counts = [["reading", "units", "types", "syl3", "syl4", "syl5plus", "vowels"]]; margins = None
    for reading, pages in manuscript(dl).items():
        for units in UNITS:
            types = set(tokens(pages, units)); vowels = sukhotin(sorted(types))
            c = Counter(min(len(syllables(t, vowels)), 5) for t in types)
            counts.append([reading, units, len(types), c[3], c[4], c[5], " ".join(sorted(vowels))])
            if (reading, units) == ("ZL3b", "eva"): margins = {k: c[k] for k in (3, 4, 5)}
    write(out / "counts.csv", counts)
    texts = [["row", "text", "types3plus", "b", "se", "natural_like", "off_natural"]]; rates = defaultdict(list)
    for row, name, words in controls(dl, repo):
        x, y, _ = points(words); b, se = slope(x, y)
        nat, off = redraw(x, y, margins, nrng(f"redraw:{name}"))
        rates[row].append((nat, off))
        texts.append([row, name, len(x), f"{b:.5f}", f"{se:.5f}", f"{nat:.4f}", f"{off:.4f}"])
    write(out / "controls.csv", texts)
    rules = {"bible": lambda n, o: n >= .65 and o <= .05, "naibbe": lambda n, o: o >= .95, "chain1": lambda n, o: n <= .10}
    rows = [["row", "texts", "natural_like", "off_natural", "gate"]]
    for row, v in rates.items():
        n, o = (float(np.mean([a[i] for a in v])) for i in (0, 1))
        rows.append([row, len(v), f"{n:.4f}", f"{o:.4f}", ("pass" if rules[row](n, o) else "fail") if row in rules else "beside"])
    write(out / "gate.csv", rows)
    for r in counts + rows: print(*r)


def checked(out):
    want = (out / "plan.sha256").read_text().split()[0]
    if hashlib.sha256((out / "plan.md").read_bytes()).hexdigest() != want: sys.exit("plan.md changed")
    with open(out / "gate.csv") as f: rows = list(csv.DictReader(f))
    passed = {r["row"] for r in rows if r["gate"] == "pass"}
    return passed == {"bible", "naibbe", "chain1"} and not any(r["gate"] == "fail" for r in rows)


def measure(words):
    x, y, vowels = points(words); b, se = slope(x, y)
    return [len(x), int((x == 3).sum()), int((x == 4).sum()), int((x == 5).sum()), f"{b:.5f}", f"{se:.5f}", call(b, se),
            " ".join(sorted(vowels))]


HEAD = ["types3plus", "syl3", "syl4", "syl5plus", "b", "se", "call", "vowels"]


def score(dl, out):
    if not checked(out):
        (out / "verdict.txt").write_text("control-failed\n"); sys.exit("gate failed")
    rows = [["reading", "units"] + HEAD]
    for reading, pages in manuscript(dl).items():
        for units in UNITS: rows.append([reading, units] + measure(tokens(pages, units)))
    calls = [r[2 + HEAD.index("call")] for r in rows[1:]]
    verdict = ("supported" if all(c == "natural-like" for c in calls) else
               "refuted" if all(c == "off-natural" for c in calls) else "undecided")
    write(out / "results.csv", rows)
    (out / "verdict.txt").write_text(verdict + "\n")
    for r in rows: print(*r)
    print("verdict", verdict)


def beside(dl, out):
    if not checked(out): sys.exit("gate failed")
    ms = manuscript(dl)
    rows = [["row", "reading", "units"] + HEAD]
    chains = [["reading", "units", "chains", "b_mean", "b_min", "b_max", "natural_like", "off_natural"]]
    for reading, pages in ms.items():
        for units in UNITS:
            for lang in ("A", "B"): rows.append([lang, reading, units] + measure(tokens(pages, units, lang=lang)))
            rows.append(["no-fRos", reading, units] + measure(tokens(pages, units, without="fRos")))
            words = tokens(pages, units); got = []
            for i in range(NCHAIN):
                x, y, _ = points(chain(words, 2, len(words), prand(f"beside:{reading}:{units}:{i}"))); got.append(slope(x, y))
            b = [g[0] for g in got]; c = Counter(call(*g) for g in got)
            chains.append([reading, units, NCHAIN, f"{np.mean(b):.5f}", f"{min(b):.5f}", f"{max(b):.5f}", c["natural-like"], c["off-natural"]])
    write(out / "beside.csv", rows); write(out / "chain.csv", chains)
    for r in rows + chains: print(*r)


if __name__ == "__main__":
    dl, repo, out, step = sys.argv[1:5]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "gate": gate(dl, repo, out)
    elif step == "score": score(dl, out)
    elif step == "beside": beside(dl, out)
    else: sys.exit(__doc__)
