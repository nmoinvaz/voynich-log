"""T1667 before any observed count: pair counts, the Latin control arms and the forecast. Usage: t1667_controls.py OUT.json"""
import random
import statistics
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1667_lib as lib  # noqa: E402

CONTROL_COPIES, FORECAST_COPIES = 20, 200


def summary(rows):
    return {"copies": len(rows),
            "lo_above_1": sum(lib.lo(m) > 1 for m in rows),
            "includes_1": sum(lib.lo(m) <= 1 <= lib.hi(m) for m in rows),
            "hi_below_15": sum(lib.hi(m) < 1.5 for m in rows),
            "zero_O_turn": sum(m["O_turn"] == 0 for m in rows),
            **{f"mean_{k}": statistics.fmean(m[k] for m in rows) for k in ("O_turn", "E_turn", "O_inner", "E_inner")}}


def latin_copy(L, words, pour, offset):
    return lib.base.poured(L, words[offset:] + words[:offset], pour)


if __name__ == "__main__":
    lat, pour = lib.base.latin_words()
    out = {"latin_words": len(lat)}
    for name, f in lib.base.TRANSCRIPTIONS.items():
        L = lib.base.lines(lib.base.DL / "ivtff" / f)
        T = lib.base.turns(L)
        out[name] = {"turn_pairs": len(T), "inner_pairs": len(lib.inner_pairs(L)),
                     "pages": len(lib.pairs(L)), "planted_turns": round(.01 * len(T))}
        print(name, out[name], flush=True)
        planted, plain = [], []
        for k in range(CONTROL_COPIES):
            P = latin_copy(L, lat, pour, k * (len(lat) // CONTROL_COPIES))
            plain.append(lib.measure(P))
            planted.append(lib.measure(lib.base.plant(P, T, random.Random(f"{lib.SEED}-latin-{name}-{k}"))))
        out[name].update(latin_planted=summary(planted), latin_plain=summary(plain),
                         latin_planted_rows=planted, latin_plain_rows=plain)
        print(name, "control planted lo>1", out[name]["latin_planted"]["lo_above_1"],
              "plain lo>1", out[name]["latin_plain"]["lo_above_1"], flush=True)
        planted, plain, null = [], [], []
        for c in range(FORECAST_COPIES):
            r = random.Random(f"{lib.SEED}-forecast-{name}-{c}")
            P = latin_copy(L, lat, pour, c * (len(lat) // FORECAST_COPIES))
            plain.append(lib.measure(P))
            planted.append(lib.measure(lib.base.plant(P, T, r)))
            null.append(lib.measure(lib.shuffled(L, r)))
        out[name].update(forecast_planted=summary(planted), forecast_plain=summary(plain),
                         forecast_shuffled=summary(null))
        print(name, "forecast planted lo>1", out[name]["forecast_planted"]["lo_above_1"],
              "shuffled hi<1.5", out[name]["forecast_shuffled"]["hi_below_15"], flush=True)
    gates = {}
    for name in lib.base.TRANSCRIPTIONS:
        gates[f"{name} Latin planted, lower > 1 >= 18/20"] = out[name]["latin_planted"]["lo_above_1"] >= 18
        gates[f"{name} Latin plain, lower > 1 <= 2/20"] = out[name]["latin_plain"]["lo_above_1"] <= 2
        gates[f"{name} forecast, lower > 1 >= 194/200"] = out[name]["forecast_planted"]["lo_above_1"] >= 194
    out["gates"], out["passed"] = gates, all(gates.values())
    lib.base.dump(Path(sys.argv[1]), out)
    for g, ok in gates.items():
        print("pass" if ok else "FAIL", g)
