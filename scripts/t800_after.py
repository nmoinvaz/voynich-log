"""T800, exploratory, after the score: where the end contrast on last lines comes from.

Usage: t800_after.py IVTFF_DIR TIMM OUTDIR
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t800_padding as P  # noqa: E402


def mean_se(x):
    return {"mean": float(x.mean()), "se": float(x.std(ddof=1) / np.sqrt(len(x))), "lines": len(x)}


def look(d):
    match = d.matches()
    e = match - d.base
    r = e - d.x @ (d.solve @ e[~d.final])
    lines = len(d.words)
    out = {"halves": {}, "halves_raw": {}}
    for name, rows in (("last", d.long[d.line] & d.final), ("other", d.long[d.line] & ~d.final)):
        for half, pick in (("first", rows & ~d.late), ("second", rows & d.late)):
            out["halves"][f"{name} {half}"] = float(r[pick].mean())
            out["halves_raw"][f"{name} {half}"] = float(e[pick].mean())
    contrast = np.bincount(d.line, d.weight * r, lines)
    raw = np.bincount(d.line, d.weight * e, lines)
    for label, values in (("fitted", contrast), ("raw", raw)):
        bands = {}
        for band, low, high in (("4-7", 4, 7), ("8-9", 8, 9), ("10+", 10, 99)):
            size = (d.words >= low) & (d.words <= high)
            bands[band] = {"last": mean_se(values[size & d.last]), "other": mean_se(values[size & ~d.last])}
        # last lines against other lines of the same word count
        total, weight, var = 0., 0, 0.
        for n in np.unique(d.words[d.long & d.last]):
            x, y = values[(d.words == n) & d.last], values[(d.words == n) & ~d.last]
            if len(y) < 2 or len(x) < 2:
                continue
            total += len(x) * (x.mean() - y.mean())
            var += len(x) ** 2 * (x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
            weight += len(x)
        matched = {"effect": float(total / weight), "se": float(np.sqrt(var) / weight), "last_lines": int(weight)}
        out[label] = {"bands": bands, "same_word_count": matched}
    return out


def main():
    data, _ = P.designs(Path(sys.argv[1]), Path(sys.argv[2]))
    out = {key: look(d) for key, d in data.items()}
    (Path(sys.argv[3]) / "after.json").write_text(json.dumps(out, indent=1) + "\n")
    for key, v in out.items():
        print(key)
        print("  residual by half (points): " + ", ".join(f"{k} {100 * x:+.1f}" for k, x in v["halves"].items()))
        print("  match minus chance (points): " + ", ".join(f"{k} {100 * x:+.1f}" for k, x in v["halves_raw"].items()))
        for label in ("fitted", "raw"):
            for band, b in v[label]["bands"].items():
                print(f"  {label} contrast, {band} words: " + ", ".join(
                    f"{n} {100 * m['mean']:+.1f} ({100 * m['se']:.1f}, {m['lines']} lines)" for n, m in b.items()))
            m = v[label]["same_word_count"]
            print(f"  {label} contrast, same word count: {100 * m['effect']:+.1f} "
                  f"(SE {100 * m['se']:.1f}, {m['last_lines']} last lines)")


if __name__ == "__main__":
    main()
