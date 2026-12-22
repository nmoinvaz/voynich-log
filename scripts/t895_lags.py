"""T895, added after scoring, no verdict: the four arms for words 1 to 5 places apart in the same line, same null.
Usage: t895_lags.py REPO OUTDIR"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t895_run as R

LAGS = range(1, 6)


def joined(repo):
    """The same readings with doubtful spaces closed up."""
    got = {}
    for r in R.READINGS:
        text = (Path(repo) / f"voynich_20261028/data/{r}-n.txt").read_text(encoding="utf-8")
        text = re.sub(r"(?m)^(<f[^>]*\.\d+,[^>]*>)(.*)$", lambda m: m[1] + m[2].replace(",", ""), text)
        pages = R.T865.parse(text)[0]
        got[f"{r} commas joined"] = [(L, lines) for L in ("A", "B") for lines in pages[L]]
    return got


def main(repo, out):
    rows = [["reading", "lag", "arm", "pairs", "excess", "null_sd", "p"]]
    for reading, pages in (R.load(repo) | joined(repo)).items():
        c = R.Cell(pages)
        lines = [len(l) for _, page in pages for l in page]
        starts = np.cumsum([0] + lines[:-1])
        at = {k: np.array([s + j for s, n in zip(starts, lines) for j in range(n - k)]) for k in LAGS}

        def stats(order):
            got = []
            for k in LAGS:
                x, y = order[at[k]], order[at[k] + k]
                code = c.tid[x] * c.T + c.tid[y]
                keep = c.near[np.minimum(np.searchsorted(c.near, code), len(c.near) - 1)] != code
                x, y = x[keep], y[keep]
                d = c.length - c.length.mean()
                row = [float((d[x] * d[y]).mean() / c.length.var())]
                for name, v in c.cat.items():
                    hit = (v[x] & v[y]) > 0 if name in c.binary else v[x] == v[y]
                    row.append(float(hit.mean()))
                got.append(row + [len(x)])
            return np.array(got)

        rng = R.nrng(f"lags:{reading}")
        drawn = np.array([stats(c.draw(rng)) for _ in range(R.DRAWS)])
        seen = stats(np.arange(c.n))
        mean = drawn.mean(0)
        for i, k in enumerate(LAGS):
            for j, arm in enumerate(c.features):
                e, null = (v - mean[i, j] if arm == "length" else v / mean[i, j] - 1 for v in (seen[i, j], drawn[:, i, j]))
                p = (1 + int((null >= e).sum())) / (1 + len(null))
                rows.append([reading, k, arm, int(seen[i, -1]), f"{e:+.4f}", f"{null.std(ddof=1):.4f}", f"{p:.5f}"])
    R.write(Path(out) / "lags.csv", rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
