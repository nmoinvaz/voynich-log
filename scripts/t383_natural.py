"""T383a reference, exploratory (added after T383a): what does a natural letter contrast look like under T383a's statistic? T383a's
null is a pure free variant (the mark depends on the frame only). A letter that tells two words apart (Latin terram / terras) also
fails that null, because two different words have different neighbours. Here: Latin and German Bible text poured into the Voynich
lines, with a real letter pair taken as the "mark" (frame = word with both letters written as one symbol), through T383a's measure.
Usage: t383_natural.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
import t383_context as tc  # noqa: E402

PAIRS = {"Latin": [("a", "o"), ("e", "i"), ("m", "s"), ("s", "t")], "German": [("n", "r"), ("e", "i"), ("s", "t")]}

if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else 300; r = random.Random(3838); L = lines(repo / src)
    md = [f"## T383a reference, exploratory: natural letter contrasts under T383a's statistic ({src})\n",
          "Bible text poured into the Voynich lines; a real letter pair x/y as unmarked/marked; z of I(mark; context | frame), "
          f"{nperm} permutations within (frame, page).\n",
          "| Text | Pair | Slots | In mixed frames | " + " | ".join(f"z {v}" for v in tc.VARS) + " |", "|---|---|---:|---:|" + "---:|" * len(tc.VARS)]
    for lang, pairs in PAIRS.items():
        B = pour(L, [w for w in (clean(x) for x in bible_u(bib, lang)) if w])
        for x, y in pairs:
            m = tc.measure(tc.tokens(B, {x: ("X", 0), y: ("X", 1)}), r, nperm)
            md.append(f"| {lang} | {x}/{y} | {m['tokens']} | {m['mixed_tokens']} | " + " | ".join(f"{m['vars'][v]['z']:.1f}" for v in tc.VARS) + " |")
            print(lang, x, y, flush=True)
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
