"""T868: independent recount of T863 (first-word o in multiword labels).
Usage: t868_recount.py IVTFF_DIR T863_DIR OUT_DIR [--promote]
Reads transcriptions directly; uses no code from the reviewed task."""
import csv, itertools, random, re, sys
from fractions import Fraction
from math import prod
from pathlib import Path

READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
LOCUS = re.compile(r"^<(f\w+?)\.(\d+),([@+=*&~]?)L\w*>\s*(.*?)\s*$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
PROMOTE = "--promote" in sys.argv


def clean(text):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"<[-~]>", ".", text)           # drawing gap = word space
    text = text.replace("{", "").replace("}", "")
    return re.sub(r"<[^>]*>", "", text)


def load(path):
    loci = {}
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        m = LOCUS.match(line.rstrip("\n"))
        if not m:
            continue
        text = clean(m[4])
        pieces = [p for p in re.split(r"[.,]", text) if p]
        loci.setdefault((m[1], int(m[2])), []).append((ln, pieces, "," in text))
    return loci


def good(piece):
    return re.fullmatch(r"[a-z]+", piece) and len(GLYPH.findall(piece)) >= 2


def select(loci, promote=False):
    kept, loss = {}, dict(duplicate=0, under_two=0, invalid=0)
    eligible = 0
    for key, recs in loci.items():
        for _, pieces, _ in recs:
            eligible += sum(1 for p in pieces if good(p))
        if len(recs) != 1:
            loss["duplicate"] += 1
            continue
        ln, pieces, comma = recs[0]
        if len(pieces) < 2:
            loss["under_two"] += 1
            continue
        words = [p for p in pieces if good(p)]
        if len(words) != len(pieces) and not (promote and len(words) >= 2):
            loss["invalid"] += 1
            continue
        kept[key] = (tuple(words), comma, ln)
    return kept, loss, eligible


def tail_dist(probs):
    """exact distribution of a sum of independent Bernoulli(p) as Fractions"""
    d = [Fraction(1)]
    for p in probs:
        nd = [Fraction(0)] * (len(d) + 1)
        for i, v in enumerate(d):
            nd[i] += v * (1 - p)
            nd[i + 1] += v * p
        d = nd
    return d


def stats(sample):
    rows = [(len(w), sum(x.startswith("o") for x in w), w[0].startswith("o")) for w, _, _ in sample.values()]
    X = sum(r[2] for r in rows)
    later = sum(r[1] - r[2] for r in rows)
    slots = sum(r[0] - 1 for r in rows)
    d = tail_dist([Fraction(k, n) for n, k, _ in rows])
    p = sum(d[X:])
    exp = sum(Fraction(k, n) for n, k, _ in rows)
    return dict(X=X, n=len(rows), later=later, slots=slots, exp=float(exp), p=float(p), mixed=sum(0 < k < n for n, k, _ in rows))


def controls(out):
    res = []
    # C1 exhaustive toy
    toy = [(("ok", "ot"), 2), (("aa", "ab"), 0), (("ok", "aa", "ob"), 2), (("ab", "ok", "ac", "od"), 2)]
    flags = [[w.startswith("o") for w in ws] for ws, _ in toy]
    from collections import Counter
    brute = Counter()
    perms = [list(set(itertools.permutations(f))) for f in flags]
    # uniform over all n! orderings: use all permutations with multiplicity
    allp = [list(itertools.permutations(f)) for f in flags]
    for combo in itertools.product(*allp):
        brute[sum(c[0] for c in combo)] += 1
    total = sum(brute.values())
    d = tail_dist([Fraction(sum(f), len(f)) for f in flags])
    ok1 = all(d[i] == Fraction(brute[i], total) for i in range(len(d)))
    res.append(("C1", "toy exhaustive vs convolution", ok1))
    # C2 integer weights and Monte Carlo
    rng = random.Random(868)
    rows = [(rng.randint(2, 5), 0) for _ in range(60)]
    rows = [(n, rng.randint(0, n)) for n, _ in rows]
    w = [1]
    for n, k in rows:
        nw = [0] * (len(w) + 1)
        for i, v in enumerate(w):
            nw[i] += (n - k) * v
            nw[i + 1] += k * v
        w = nw
    d = tail_dist([Fraction(k, n) for n, k in rows])
    ok2 = all(d[i] == Fraction(w[i], prod(n for n, _ in rows)) for i in range(len(w)))
    mc = [sum(rng.random() < k / n for n, k in rows) for _ in range(20000)]
    mean = sum(mc) / len(mc)
    ok2 &= abs(mean - float(sum(Fraction(k, n) for n, k in rows))) < 0.2
    res.append(("C2", "convolution vs integer weights and Monte Carlo mean", ok2))
    # C3 mutation: fixture and real data
    fx = {("f1r", i): [(i, p, False)] for i, p in enumerate([["ok", "ot"], ["ch", "aa", "ob"], ["o?", "ab", "ac"], ["aa"]], 1)}
    base, _, _ = select(fx)
    mut, _, _ = select(fx, promote=True)
    res.append(("C3a", "mutation changes fixture kept count", len(base) == 1 and len(mut) == 3))
    return res


def main():
    ivtff, ref, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    ctrl = controls(out)
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["control", "what", "pass"]); w.writerows((a, b, int(c)) for a, b, c in ctrl)
    print(ctrl)
    if not all(c for _, _, c in ctrl):
        raise SystemExit("control failed; not scoring")
    samples, cov, score = {}, [], []
    for name, fn in READINGS.items():
        loci = load(ivtff / fn)
        kept, loss, elig = select(loci, PROMOTE)
        mixed = sum(0 < sum(x.startswith("o") for x in w) < len(w) for w, _, _ in kept.values())
        samples[name] = kept
        cov.append(dict(reading=name, eligible=elig, keys=len(loci), **loss, kept=len(kept), mixed=mixed))
    a, b = samples["ZL3b"], samples["IT2a"]
    common = {k for k in a if k in b and a[k][0] == b[k][0]}
    for name, kept in samples.items():
        arms = {"all": kept, "clean": {k: v for k, v in kept.items() if not v[1]},
                "shared": {k: v for k, v in kept.items() if k in common}}
        for arm, s in arms.items():
            r = stats(s)
            score.append(dict(reading=name, arm=arm, X=r["X"], labels=r["n"], later_o=r["later"], later_slots=r["slots"],
                              expected=r["exp"], p=r["p"]))
    for r in cov: print(r)
    for r in score: print(r)
    tag = "_promote" if PROMOTE else ""
    for nm, rows in (("coverage", cov), ("score", score)):
        with open(out / f"mine_{nm}{tag}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    if not PROMOTE:
        with open(out / "mine_margins.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["reading", "page", "locus", "n", "k", "line", "comma", "words"])
            for name, kept in samples.items():
                for (pg, num), (ws, comma, ln) in sorted(kept.items()):
                    w.writerow([name, pg, num, len(ws), sum(x.startswith("o") for x in ws), ln, int(comma), " ".join(ws)])


if __name__ == "__main__":
    main()
