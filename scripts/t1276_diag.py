"""Why the ZL match-half gate gives more D calls than T806's: rerun it at T806's weight.

usage: python3.14 -I -B t1276_diag.py IVTFF_DIR OUT_DIR
"""
import json
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1276_gate import FIXED_DRAWS, RUNS, judged, plant, summary, tune
from t1276_recount import FILES, Text, read_pages, rows

T806_WEIGHT = 0.152069091796875  # results/t806/gate.json, ZL match-half


def main(data, out):
    text = Text(rows(read_pages(data / FILES["ZL"]), "B"))
    rng = random.Random("1276 ZL null")
    fixed = [text.moments(text.exchange(rng), text.pairs, text.frame) for _ in range(FIXED_DRAWS)]
    rng = random.Random("1276 ZL match-half at T806 weight")
    got = [judged(text, plant(text, "match", T806_WEIGHT, rng), moments=fixed) for _ in range(RUNS)]
    null1 = statistics.fmean(m[0] for m in fixed)
    v = text.moments(text.length, text.pairs, text.frame)[4]
    weights = [tune(text, "match", .035, null1, v, f"1276 pilot spread {s}") for s in range(10)]
    result = {"weight": T806_WEIGHT, **summary(got, "D"), "tuned_weights_10_seeds": weights}
    (out / "diag.json").write_text(json.dumps(result, indent=1) + "\n")
    print(result["calls"], result["mean"]["E1"], [round(w, 4) for w in weights])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
