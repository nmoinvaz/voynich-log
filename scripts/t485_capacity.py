"""T485, exploratory (added after scoring): why so few words take a readable stroke change.
Usage: t485_capacity.py REPO BIBLES WORK DL OUTDIR"""
import collections, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t485_inside as I  # noqa: E402
U, N = I.U, I.N

if __name__ == "__main__":
    U.setup(); N.Scribe = I.Inside; U.INIT = I.Inside.__init__
    md = ["## T485 exploratory: what one stroke more or fewer gives", "",
          "Every single change of every word of the v = 0 text, first match wins.", "",
          "| Layout | Changes | Reads as a word of the tables | Reads through a closing glyph | Two or more readings by stroke | Readable |", "|---|" + "---:|" * 5]
    for L in "AB":
        c = collections.Counter()
        for w in I.SC.words(I.text(L, 0)):
            for x in I.run_changes(w):
                c["word" if U.parse("".join(x)) is not None else "final" if x[-1] in U.F and U.restorations(x)
                  else "ok" if x in I.readable(w) else "many"] += 1
        n = sum(c.values())
        md.append(f"| {L} | {n:,} | " + " | ".join(f"{c[k] / n:.1%}" for k in ("word", "final", "many", "ok")) + " |")
    (U.OUT / "capacity.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
