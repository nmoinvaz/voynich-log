"""Numbers quoted in the F493 text that results/t438/t438.md does not print. Uses T438's own loaders.
Usage: t1057_text_check.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t438_vowel_length as V  # noqa: E402

B = V.B


def shares(T):
    c = collections.Counter(t[2] for t in T); n = sum(c.values())
    return f"{100 * (n - c[1]) / n:.2f} | {100 * sum(v for k, v in c.items() if k >= 3) / n:.3f} | {n}"


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    LZ = B.lines(repo / B.FILES["ZL"])
    md = ["| Text | Glyph | Runs of 2+ (%) | Runs of 3+ (%) | Runs |", "|---|---|---:|---:|---:|"]
    for k, f in B.FILES.items():
        L = B.lines(repo / f)
        md += [f"| {k} {lg} | {g} | {shares(B.runs([l for l in L if l[0] == lg], g))} |" for lg in "AB" for g in "ei"]
    for lang in ("Finnish", "Estonian", "Czech", "Slovak", "Hungarian"):
        P = B.pour(LZ, V.corpus(bib, lang, 1.0, random.Random(V.SEED)))
        md += [f"| {lang} | {g} | {shares(B.runs(P, g))} |" for g, _ in V.cells(P)]
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
