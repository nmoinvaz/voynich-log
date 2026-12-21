"""T405: do paragraph-last lines use words of their own, as first lines do (F165, F206)? A scribe closing a section might switch to
a closing formula or summary; in wrapped prose the last line is ordinary.
Paragraphs of 3+ lines. Words compared: each line's inner words (first and last word of every line left out, so line-edge forms do
not count). Score = JS divergence between the target line's words and the other lines' words within word-length bins (T163's
statistic), weighted by bin size. Real: target = the last line; null: a random line other than the first, per paragraph, 500 draws; p.
First lines are scored the same way for reference (null: any random line).
Controls: Latin Bible poured into the Voynich's lines (last lines ordinary: p > .05); the same with 30% of last-line inner words
replaced by words from a pool of 300 types drawn from the last 10,000 words of the Latin Bible (a closing register: p <= .01).
Rule, fixed before running. Voynich per layout: last lines differ if p <= .01 in both transcriptions; ordinary if p > .05 in both;
else undecided. Control-failed if a control fails.
Usage: t405_last_lines.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, SEED, PLANT = 500, 405, .30


def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); d = 0.
    for w in set(a) | set(b):
        p, q = a[w] / na, b[w] / nb; m = (p + q) / 2
        if p: d += p / 2 * math.log2(p / m)
        if q: d += q / 2 * math.log2(q / m)
    return d


def paras(L):
    out, cur = [], []
    for lg, pg, ws, gaps, st, en in L:
        if st and cur: out.append(cur); cur = []
        cur.append([tuple(w) for w in ws])
        if en: out.append(cur); cur = []
    if cur: out.append(cur)
    return [p for p in out if len(p) >= 3]


def score(P, pick):
    a, b = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for p, k in zip(P, pick):
        for i, ln in enumerate(p):
            for w in ln[1:-1]: (a if i == k else b)[min(len(w), 10)][w] += 1
    tot = sum(sum(c.values()) for c in a.values()) + sum(sum(c.values()) for c in b.values())
    return sum((sum(a[l].values()) + sum(b[l].values())) / tot * js(a[l], b[l]) for l in set(a) & set(b))


def test(P, which, r):
    real = score(P, [0 if which == "first" else len(p) - 1 for p in P])
    null = [score(P, [r.randrange(len(p)) if which == "first" else r.randrange(1, len(p)) for p in P]) for _ in range(NPERM)]
    return real, sum(null) / NPERM, (1 + sum(n >= real for n in null)) / (NPERM + 1)


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); lat_all = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    LP = paras(pour(ZL, lat_all)); pool = sorted(set(map(tuple, lat_all[-10000:])))[:300]; pr = random.Random(SEED)
    planted = [p[:-1] + [[ln[0]] + [pr.choice(pool) if pr.random() < PLANT else w for w in ln[1:-1]] + ln[-1:] if len(ln) > 2 else ln
                         for ln in p[-1:]] for p in LP]
    texts = [("Latin in the Voynich's lines", LP), ("Latin, closing register planted in last lines", planted)]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB": texts.append((f"Voynich {k} {lg}", paras([l for l in L if l[0] == lg])))
    md = ["## T405: do paragraph-last lines use words of their own?\n",
          "JS divergence within word-length bins between one line's inner words and the other lines'; paragraphs of 3+ lines. "
          f"{NPERM} draws.\n", "| Text | Paragraphs | Last line: JS | Null | p | First line: JS | Null | p |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    res = {}
    for name, P in texts:
        last, first = test(P, "last", r), test(P, "first", r); res[name] = last[2]; print(name, file=sys.stderr, flush=True)
        md.append(f"| {name} | {len(P)} | {last[0]:.4f} | {last[1]:.4f} | {last[2]:.3f} | {first[0]:.4f} | {first[1]:.4f} | {first[2]:.3f} |")
    ok = res["Latin in the Voynich's lines"] > .05 and res["Latin, closing register planted in last lines"] <= .01
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}."]
    for lg in "AB":
        ps = [res[f"Voynich ZL {lg}"], res[f"Voynich IT {lg}"]]
        v = "control-failed" if not ok else "last lines differ" if all(p <= .01 for p in ps) else "ordinary" if all(p > .05 for p in ps) else "undecided"
        md.append(f"- {lg}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
