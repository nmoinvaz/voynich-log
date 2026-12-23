"""The mean arm's expected E per pair, from the mid-line fit and last-word counts. No last-word form is read.

Usage: t1636_expected.py DL  [--out DIR]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1636_lastword as t  # noqa: E402


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1636"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    lines = t.read(args[0], "GC2a")
    mid, end = t.build(lines, t.stored(ROOT / "results" / "t1636", "GC2a", "last", lines), "last")
    md = ["# T1636 expected mean-arm effect", "", "Worked out after the control, to explain it. Not deciding.", "",
          "| Pair | Mid-line rise | Mean r, by twin | Expected E |", "|---|---:|---|---:|"]
    expected = []
    for g in mid:
        fitted = t.fit(mid[g][0], [1] * len(lines), mid[g][1])
        predicted = t.predict(fitted, 1.0)
        expected.append(sum(fitted[1][k] - predicted[k] for _, k, _ in end[g]) / len(end[g]))
        places = ", ".join(f"{p:.3f}" for p in fitted[2])
        md.append(f"| {t.LABEL[g]} | {t.fmt(fitted[0])} | {places} | {t.fmt(expected[-1])} |")
    md.append(f"| mean | | | {t.fmt(t.mean(expected))} |")
    out.mkdir(parents=True, exist_ok=True)
    t.markdown(out, "expected.md", md)


if __name__ == "__main__":
    main()
