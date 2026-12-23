"""T1667 checks made after the score; none of them decides. Usage: t1667_checks.py OUT.json"""
import math
import random
import statistics
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1667_lib as lib  # noqa: E402
from t1667_controls import CONTROL_COPIES, latin_copy  # noqa: E402

SHUFFLES = 200


def zero_over_zero_as_zero(ot, et, oi, ei):
    if not oi:
        return math.inf if ot else 0.0
    return (ot / et) / (oi / ei)


if __name__ == "__main__":
    lat, pour = lib.base.latin_words()
    out = {}
    for name, f in lib.base.TRANSCRIPTIONS.items():
        L = lib.base.lines(lib.base.DL / "ivtff" / f)
        T = lib.base.turns(L)
        planted, matched, literal, at_bar = [], [], [], []
        extra = round(.5 * sum(x[2] for v in lib.pairs(L).values() for x in v["turn"]))
        for c in range(SHUFFLES):
            r = random.Random(f"{lib.SEED}-check-{name}-{c}")
            S = lib.shuffled(L, r)
            matched.append(lib.measure(S))
            literal.append(lib.measure(S, literal=True))
            planted.append(lib.measure(lib.base.plant(S, T, r)))
            at_bar.append(lib.measure(lib.base.plant(S, T, random.Random(f"{lib.SEED}-bar-{name}-{c}"), extra / len(T))))
        usual, lib.ratio = lib.ratio, zero_over_zero_as_zero
        plain = [lib.measure(latin_copy(L, lat, pour, k * (len(lat) // CONTROL_COPIES)))
                 for k in range(CONTROL_COPIES)]
        lib.ratio = usual
        out[name] = {
            "shuffled_planted_lo_above_1": sum(lib.lo(m) > 1 for m in planted),
            "shuffled_planted_median_lo": statistics.median(lib.lo(m) for m in planted),
            "shuffled_matched_OE_inner": statistics.fmean(m["OE_inner"] for m in matched),
            "shuffled_literal_OE_inner": statistics.fmean(m["OE_inner"] for m in literal),
            "shuffled_literal_hi_below_15": sum(lib.hi(m) < 1.5 for m in literal),
            "shuffled_hi_below_1": sum(lib.hi(m) < 1 for m in matched),
            "bar_planted_turns": extra,
            "bar_median_R": statistics.median(float(m["R"]) for m in at_bar),
            "bar_hi_below_15": sum(lib.hi(m) < 1.5 for m in at_bar),
            "latin_plain_0_over_0_as_0_lo_above_1": sum(lib.lo(m) > 1 for m in plain),
            "latin_plain_0_over_0_as_0_includes_1": sum(lib.lo(m) <= 1 <= lib.hi(m) for m in plain)}
        print(name, out[name])
    lib.base.dump(Path(sys.argv[1]), out)
