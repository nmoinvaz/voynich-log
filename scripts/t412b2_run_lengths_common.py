"""T412b2 (exploratory robustness check for T412b, written after seeing T412b's results): frames seen once count as fully
determined in both the observed and the shuffled data, so T412b's frame share R is capped by the share of runs that sit in
common frames, and that share differs between texts. Here R is recomputed on tokens whose frame occurs >= 10 times in the text
(cap near 1 for every text); the share of runs kept is reported. Same null (within-page shuffle, 100x) and half-page interval.
No rule: T412b's verdict stands; this checks whether the gap to natural double letters survives the restriction.
Usage: t412b2_run_lengths_common.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t412b_run_lengths as b  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402

MINF = 10


def common(T):
    c = collections.Counter(t[1] for t in T); return [t for t in T if c[t[1]] >= MINF]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(41222)
    LZ = lines(repo / b.FILES["ZL"])
    md = ["## T412b2: run-length frame share on common frames only (exploratory)\n",
          f"Tokens whose frame occurs >= {MINF} times. R as in T412b; 95% interval from half-page subsamples.\n",
          "| Text | Letter | Runs kept | Share kept | R all frames | R common frames (95%) |", "|---|---|---:|---:|---:|---|"]
    for lang in ("Latin", "Italian", "German"):
        P = pour(LZ, [w for w in (norm(x) for x in bible_u(bib, lang)) if w]); cnt = collections.Counter()
        for l in P:
            for w in l[2]:
                for m in re.finditer(r"(.)\1+", "".join(w)): cnt[m[1]] += 1
        for g, k in cnt.most_common():
            if k < b.MINRUN: break
            T = b.runs(P, g); C = common(T); Ra = b.share(T, rnd, boot=False)[0]; R, lo, hi = b.share(C, rnd)
            md.append(f"| {lang} | {g} | {len(C)} | {len(C) / len(T):.2f} | {Ra:.3f} | {R:.3f} ({lo:.3f} to {hi:.3f}) |")
        print(lang, file=sys.stderr, flush=True)
    for k, f in b.FILES.items():
        L = LZ if k == "ZL" else lines(repo / f)
        for lg in "AB":
            for g in "ei":
                T = b.runs([l for l in L if l[0] == lg], g); C = common(T); Ra = b.share(T, rnd, boot=False)[0]; R, lo, hi = b.share(C, rnd)
                md.append(f"| Voynich {k} {lg} | {g} | {len(C)} | {len(C) / len(T):.2f} | {Ra:.3f} | {R:.3f} ({lo:.3f} to {hi:.3f}) |")
        print(k, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
