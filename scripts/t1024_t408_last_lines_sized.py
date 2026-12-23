"""T408: T405 rerun with size-matched lines. Do paragraph-last lines use words of their own?
T405's control failed because last lines are short and JS grows as a sample shrinks. Here every compared line is cut to the same size:
in each paragraph (3+ lines) the target line's inner words are compared with the other lines', but a random line's inner words are
first subsampled to the last line's inner-word count. Real: target = the last line, kept whole; the other lines as in T405. Null: target
= a random line other than the first and the last, subsampled to the last line's inner count (lines with fewer inner words kept
whole), 500 draws. Paragraphs whose last line has no inner word are left out. First lines are scored the same way for reference.
Controls and rule as T405: Latin poured p > .05; Latin with 30% of last-line inner words from a 300-type pool p <= .01; per layout last
lines differ if p <= .01 in ZL and IT2a, ordinary if p > .05 in both, else undecided; control-failed if a control fails.
Usage: t408_last_lines_sized.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t405_last_lines import NPERM, PLANT, js, paras  # noqa: E402

SEED = 408


def score(P, pick, r):
    """pick: per paragraph (target line index, size or None). The target's inner words are subsampled to size."""
    a, b = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for p, (k, n) in zip(P, pick):
        for i, ln in enumerate(p):
            inner = ln[1:-1]
            if i == k and n is not None and len(inner) > n: inner = r.sample(inner, n)
            for w in inner: (a if i == k else b)[min(len(w), 10)][w] += 1
    tot = sum(sum(c.values()) for c in a.values()) + sum(sum(c.values()) for c in b.values())
    return sum((sum(a[l].values()) + sum(b[l].values())) / tot * js(a[l], b[l]) for l in set(a) & set(b))


def test(P, which, r):
    P = [p for p in P if len(p) >= 3 and len(p[-1]) > 2]
    size = [len(p[-1]) - 2 for p in P]
    tgt = 0 if which == "first" else None
    real = score(P, [(0, s) if which == "first" else (len(p) - 1, None) for p, s in zip(P, size)], r)
    null = [score(P, [(r.randrange(1, len(p) - 1), s) for p, s in zip(P, size)], r) for _ in range(NPERM)]
    return len(P), real, sum(null) / NPERM, (1 + sum(n >= real for n in null)) / (NPERM + 1), tgt


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); lat_all = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    LP = paras(pour(ZL, lat_all)); pool = sorted(set(map(tuple, lat_all[-10000:])))[:300]; pr = random.Random(405)
    planted = [p[:-1] + [[ln[0]] + [pr.choice(pool) if pr.random() < PLANT else w for w in ln[1:-1]] + ln[-1:] if len(ln) > 2 else ln
                         for ln in p[-1:]] for p in LP]
    texts = [("Latin in the Voynich's lines", LP), ("Latin, closing register planted in last lines", planted)]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB": texts.append((f"Voynich {k} {lg}", paras([l for l in L if l[0] == lg])))
    md = ["## T408: do paragraph-last lines use words of their own? (size-matched)\n",
          "As T405, but the null's target line is a random middle line cut to the last line's inner-word count, and the first-line row cuts "
          f"the first line the same way. {NPERM} draws.\n",
          "| Text | Paragraphs | Last line: JS | Null | p | First line (cut): JS | Null | p |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    res = {}
    for name, P in texts:
        n, lr, ln_, lp, _ = test(P, "last", r); _, fr, fn, fp, _ = test(P, "first", r); res[name] = lp
        print(name, file=sys.stderr, flush=True)
        md.append(f"| {name} | {n} | {lr:.4f} | {ln_:.10f} | {lp:.3f} | {fr:.4f} | {fn:.4f} | {fp:.3f} |")
    ok = res["Latin in the Voynich's lines"] > .05 and res["Latin, closing register planted in last lines"] <= .01
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}."]
    for lg in "AB":
        ps = [res[f"Voynich ZL {lg}"], res[f"Voynich IT {lg}"]]
        v = "control-failed" if not ok else "last lines differ" if all(p <= .01 for p in ps) else "ordinary" if all(p > .05 for p in ps) else "undecided"
        md.append(f"- {lg}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
