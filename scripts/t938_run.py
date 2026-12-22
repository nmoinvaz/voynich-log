"""T938: does a Voynich word's frequency follow its spelling more than in natural text? Plan: results/t938/plan.md.
Usage: t938_run.py DL REPO MED OUTDIR STEP
MED holds the t652_* source folders; STEP: gate | score | beside
gate reads only the manuscript's token and type counts. score and beside refuse unless plan.sha256 matches plan.md
and every gate row passed."""
import csv, hashlib, math, random, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as B
from t884_reader import bible_tokens
from t932_run import UNITS, chain, manuscript, tokens, write

SEED = 938
BAR, NBOOT, NFOLD, MINTYPES, MINMED, NCHAIN, OFFSETS = .45, 200, 10, 20, 10000, 20, (0, .4)
CODES = {"verbose": [1], "homo-flat": [1, 1, 1], "homo-skew": [6, 3, 1]}
# gate row: the call it needs in at least 95% of its texts
GATE = {"natural": "low", "noise5": "low", "codes": "low", "timm": "high"}


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def scores(types, rng):
    """Mean log2 probability per glyph, end included, of each type under a trigram chain trained on the other folds."""
    order = sorted(types); rng.shuffle(order)
    V = len({g for t in order for g in t}) + 1; out = {}
    for f in range(NFOLD):
        c1, c2, c3 = Counter(), defaultdict(Counter), defaultdict(Counter)
        for i, w in enumerate(order):
            if i % NFOLD == f: continue
            s = ("^", "^") + w + ("$",)
            for j in range(2, len(s)): c1[s[j]] += 1; c2[s[j-1]][s[j]] += 1; c3[s[j-2], s[j-1]][s[j]] += 1
        n1 = sum(c1.values()); n2 = {a: sum(c.values()) for a, c in c2.items()}; n3 = {a: sum(c.values()) for a, c in c3.items()}
        for w in order[f::NFOLD]:
            s = ("^", "^") + w + ("$",); tot = 0.0
            for j in range(2, len(s)):
                a, b, g = s[j-2:j+1]
                p = (c1[g] + .1) / (n1 + .1 * V)
                if b in c2: p = (c2[b][g] + p) / (n2[b] + 1)
                if (a, b) in c3: p = (c3[a, b][g] + p) / (n3[a, b] + 1)
                tot += math.log2(p)
            out[w] = tot / (len(w) + 1)
    return out


def rank(a):
    _, inv, n = np.unique(a, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1) / 2)[inv]


def pooled(cells):
    """Rank correlation within each cell, weighted by its type count."""
    num = den = 0.0
    for x, y in cells:
        a, b = rank(x), rank(y); a -= a.mean(); b -= b.mean(); d = math.sqrt((a @ a) * (b @ b))
        if d: num += len(x) * (a @ b) / d; den += len(x)
    return num / den


def measure(words, label):
    """(rho, se, tokens, types) of a list of glyph tuples."""
    count = Counter(words); score = scores(set(count), prand(f"fold:{label}"))
    by = defaultdict(list)
    for w in sorted(count): by[len(w)].append(w)
    cells = [(np.array([count[w] for w in ws], float), np.array([score[w] for w in ws])) for ws in by.values() if len(ws) >= MINTYPES]
    g = nrng(f"boot:{label}"); boot = []
    for _ in range(NBOOT):
        draw = [g.integers(0, len(x), len(x)) for x, _ in cells]
        boot.append(pooled([(x[i], y[i]) for (x, y), i in zip(cells, draw)]))
    return pooled(cells), float(np.std(boot, ddof=1)), len(words), len(count)


def call(rho, se):
    if rho - 2 * se > BAR: return "high"
    if rho + 2 * se < BAR: return "low"
    return "neither"


def medieval(dl, repo, med, out):
    """Words of each T652 candidate manuscript in its own spelling, after checking the source hashes."""
    keep, sys.argv = sys.argv, ["x", str(repo), str(Path(dl) / "bible-corpus/bibles"), tempfile.mkdtemp(), str(dl)]
    import t652_sources as src  # its imports read sys.argv
    sys.argv = keep
    manifest = src.manifest(Path(med))
    assert manifest == (HERE.parent / "results/t652/SHA256SUMS").read_text(), "medieval file hashes differ"
    (out / "medieval.sha256").write_text(manifest)
    raw, excluded = defaultdict(list), Counter()
    for f in (src.berlin, src.herne, src.paris): f(Path(med), raw, excluded)
    src.vienna(Path(med), raw)
    return {k: [tuple(t) for block in raw[k] for line in block for t in line[1] if t] for k in sorted(raw)}


def noise(words, p, rng):
    """One random letter changed, added or dropped in a share p of words."""
    letters = sorted({c for w in words for c in w}); out = []
    for w in words:
        if rng.random() < p:
            i, op = rng.randrange(len(w)), rng.randrange(3)
            w = w[:i] + (rng.choice(letters),) + w[i + (op == 0):] if op < 2 or len(w) == 1 else w[:i] + w[i+1:]
        out.append(w)
    return out


def code(words, kind, rng):
    """Each letter written as a fixed group of one or two signs, or as one of three such groups per token."""
    letters = sorted({c for w in words for c in w}); G = "abcdefghijklmnop"
    groups = list(G) + [a + b for a in G for b in G]; rng.shuffle(groups)
    short = [g for g in groups if len(g) == 1]; long_ = [g for g in groups if len(g) == 2]
    table = {c: [short.pop() if short and rng.random() < .35 else long_.pop() for _ in CODES[kind]] for c in letters}
    return [tuple("".join(rng.choices(table[c], CODES[kind])[0] for c in w)) for w in words]


def naibbe(repo, n): return [tuple(B.TOK.findall(x)) for l in B.naibbe(repo) for x in l][:n]


def natural_texts(dl, meds, n):
    for lang in B.NAT:
        w = bible_tokens(dl, lang)[0]
        for f in OFFSETS:
            a = int(f * len(w))
            if a + n <= len(w): yield f"{lang}-{f}", [tuple(x) for x in w[a:a + n]]
    for key, w in meds.items():
        if len(w) >= MINMED: yield key, w[:n]


def controls(dl, repo, meds, n):
    """(row, name, words) for every gate text."""
    for name, w in natural_texts(dl, meds, n):
        yield "natural", name, w
        yield "noise5", name, noise(w, .05, prand(f"noise:.05:{name}"))
    for lang in B.NAT:
        w = [tuple(x) for x in bible_tokens(dl, lang)[0][:n]]
        for kind in CODES: yield "codes", f"{kind}-{lang}", code(w, kind, prand(f"{kind}:{lang}"))
    for i, t in enumerate(B.timm()):
        yield "timm", f"timm-{i}", [tuple(B.TOK.findall(x)) for l in t for x in l][:n]


HEAD = ["tokens", "types", "rho", "se", "call"]


def measured(words, label):
    rho, se, ntok, ntype = measure(words, label)
    return [ntok, ntype, f"{rho:.5f}", f"{se:.5f}", call(rho, se)]


def ntokens(ms): return len(tokens(ms["ZL3b"], "eva"))


def gate(dl, repo, med, out):
    ms = manuscript(dl); counts = [["reading", "units", "tokens", "types"]]
    for reading, pages in ms.items():
        for units in UNITS:
            t = tokens(pages, units); counts.append([reading, units, len(t), len(set(t))])
    write(out / "counts.csv", counts)
    n = ntokens(ms); meds = medieval(dl, repo, med, out)
    rows = [["row", "text"] + HEAD]; calls = defaultdict(list)
    for row, name, w in controls(dl, repo, meds, n):
        rows.append([row, name] + measured(w, f"{row}:{name}")); calls[row].append(rows[-1][-1])
    write(out / "controls.csv", rows)
    table = [["row", "texts", "needs", "high", "low", "neither", "gate"]]
    for row, need in GATE.items():
        c = Counter(calls[row]); total = len(calls[row])
        table.append([row, total, need, c["high"], c["low"], c["neither"], "pass" if 100 * c[need] >= 95 * total else "fail"])
    write(out / "gate.csv", table)
    for r in table: print(*r)


def guard(out):
    assert (out / "plan.sha256").read_text().split()[0] == hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(), "plan changed"
    with open(out / "gate.csv") as f:
        g = {r["row"]: r["gate"] for r in csv.DictReader(f)}
    if any(g[row] != "pass" for row in GATE):
        (out / "verdict.txt").write_text("control-failed\n"); sys.exit("control-failed")


def score(dl, repo, med, out):
    guard(out)
    rows = [["reading", "units"] + HEAD]; calls = []
    for reading, pages in manuscript(dl).items():
        for units in UNITS:
            rows.append([reading, units] + measured(tokens(pages, units), f"{reading}:{units}")); calls.append(rows[-1][-1])
    write(out / "results.csv", rows)
    verdict = "supported" if set(calls) == {"high"} else "refuted" if set(calls) == {"low"} else "undecided"
    (out / "verdict.txt").write_text(verdict + "\n")
    for r in rows: print(*r)
    print(verdict)


def beside(dl, repo, med, out):
    guard(out)
    ms = manuscript(dl); n = ntokens(ms); meds = medieval(dl, repo, med, out)
    rows = [["row", "text"] + HEAD]
    def add(row, name, w): rows.append([row, name] + measured(w, f"{row}:{name}"))
    latin = [tuple(x) for x in bible_tokens(dl, "Latin")[0][:n]]
    for order in (1, 2, 3):
        for i in range(NCHAIN): add(f"chain{order}-latin", i, chain(latin, order, n, prand(f"chain{order}:{i}")))
    for reading, pages in ms.items():
        train = tokens(pages, "eva")
        for i in range(NCHAIN):
            made = chain(train, 2, n, prand(f"voy:{reading}:{i}"))
            for units in UNITS:
                add(f"chain-voynich-{reading}-{units}", i, [tuple(UNITS[units].findall("".join(t))) for t in made])
    for name, w in meds.items():
        if len(w) >= MINMED: add("medieval-noise15", name, noise(w[:n], .15, prand(f"noise:.15:{name}")))
        else: add("medieval-short", name, w)
    nb = naibbe(repo, n)
    add("naibbe", "clean", nb)
    for p in (.05, .15): add(f"naibbe-noise{int(p * 100)}", "naibbe", noise(nb, p, prand(f"noise:{p}:naibbe")))
    write(out / "beside.csv", rows)
    by = defaultdict(list)
    for r in rows[1:]: by[r[0]].append((float(r[4]), r[6]))
    for k, v in by.items():
        c = Counter(x for _, x in v)
        print(k, len(v), f"{min(a for a, _ in v):.3f}", f"{max(a for a, _ in v):.3f}", "high", c["high"], "low", c["low"], "neither", c["neither"])


if __name__ == "__main__":
    dl, repo, med, out, step = sys.argv[1:6]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "score": score, "beside": beside}[step](dl, repo, med, out)
