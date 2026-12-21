"""T434t (exploratory, after T434a-b): Timm's generator in its own lines, with its paragraph-final lines set aside.

Timm's generator (SelfCitationTextGenerator.generateLine) fills each line to text.max_line_length = 55 characters, trimming
or swapping a word that doesn't fit, and gives a paragraph's last line a random shorter limit. T434a and T434b scored his
own lines with those last lines mixed in, which buries both statistics in noise. Here a line shorter than 53 characters
is taken as paragraph-final (the full lines sit at 53-56: 981 of 1,201), as in T434a/b's Voynich line sets. No rule.

Usage: t434t_timm_own_lines.py REPO BIBLES WORK DL OUT_DIR
"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    tl = T.timm_lines(repo); n = len(tl); pages = [i // 29 for i in range(n)]
    full = [bool(l) and len(" ".join(l)) >= 53 for l in tl]
    pidx = [i for i in range(n - 1) if pages[i] == pages[i + 1] and full[i] and len(tl[i]) >= 2 and len(tl[i + 1]) >= 2]
    rnd = random.Random(A.SEED); sg = A.gstat(A.rows_from(tl, pages, pidx), rnd)
    tg = [(i, [j for j in (i - 1, i + 1) if 0 <= j < n and pages[j] == pages[i] and full[j] and (j < i or full[i])])
          for i in range(n) if full[i] and len(tl[i]) >= 3]
    tg = [(i, nb) for i, nb in tg if nb]; sf = B.fstat(B.rows(tl, pages, tg), random.Random(B.SEED))
    lens = [len(" ".join(tl[i])) for i in range(n) if full[i]]
    md = ["## T434t (exploratory): Timm's own lines without paragraph-final lines\n",
          f"Full lines: {sum(full)} of {n}; their length {min(lens)}-{max(lens)} characters, SD {statistics.pstdev(lens):.2f}.\n",
          "| Statistic | Lines or pairs | Value (95% CI) | Voynich ZL / IT2a (T434a, T434b) |", "|---|---:|---|---|",
          f"| T434a lookahead G | {sg['n']} | {A.fmt(sg)} | -0.115 / -0.068 |",
          f"| T434b last-word fill F | {sf['n']} | {B.fmt(sf)} | +0.218 / +0.179 |", ""]
    (outd / "t434t.md").write_text("\n".join(md)); print("\n".join(md))
