"""T439b3 (exploratory, after T439b2): does Timm's generator end paragraphs near half a line too?
Timm's own lines: a paragraph-final line is a line under 53 characters that follows a full line (as T434l). fill = its
length over the mean length of the full lines (55 characters by design). Share per tenth of fill, and the share in
[.4, .7) and at .9 or more, beside the Voynich B values of T439b2 and the own-word pour.
Usage: t439b3_timm_last_lines.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    tl = T.timm_lines(repo); ln = [len(" ".join(l)) for l in tl]; full = [bool(l) and n >= 53 for l, n in zip(tl, ln)]
    ref = statistics.mean(n for n, f in zip(ln, full) if f)
    fin = [ln[i] / ref for i in range(1, len(tl)) if tl[i] and not full[i] and full[i - 1]]
    c = collections.Counter(min(int(f * 10), 9) for f in fin); n = len(fin)
    md = ["## T439b3 (exploratory): Timm's paragraph-final lines\n", f"{n} paragraph-final lines; full lines average {ref:.1f} characters.\n",
          "| Text | " + " | ".join(f"{k / 10:.1f}" for k in range(10)) + " | [.4, .7) | >= .9 |", "|---|" + "---:|" * 12,
          "| Timm, own lines | " + " | ".join(f"{c[k] / n:.3f}" for k in range(10)) + f" | {sum(.4 <= f < .7 for f in fin) / n:.3f} | {sum(f >= .9 for f in fin) / n:.3f} |", "",
          "Voynich B (T439b2, ZL / IT2a): [.4, .7) .557 / .558, >= .9 .062 / .081; own-word pour .315 / .311, .108 / .108.", ""]
    (outd / "t439b3.md").write_text("\n".join(md)); print("\n".join(md))
