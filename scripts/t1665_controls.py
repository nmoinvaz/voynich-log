"""T1665 controls: Latin poured into the Voynich's lines, then the power forecast from the null. Usage: t1665_controls.py OUT.json"""
import random
import statistics
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1665_lib as lib  # noqa: E402

COPIES_LATIN, COPIES_POWER = 20, 1000


def summary(rows):
    return {"copies": len(rows), "p_below_01": sum(r["p"] < .01 for r in rows),
            "mean_O": statistics.fmean(r["O"] for r in rows), "mean_E": statistics.fmean(r["E"] for r in rows),
            "median_p": statistics.median(r["p"] for r in rows)}


if __name__ == "__main__":
    lat, pour = lib.latin_words()
    out = {"latin_words": len(lat)}
    for name, f in lib.TRANSCRIPTIONS.items():
        L = lib.lines(lib.DL / "ivtff" / f)
        T = lib.turns(L)
        planted, plain = [], []
        for k in range(COPIES_LATIN):
            off = k * (len(lat) // COPIES_LATIN)
            P = lib.poured(L, lat[off:] + lat[:off], pour)
            plain.append(lib.test(P, T))
            planted.append(lib.test(lib.plant(P, T, random.Random(f"{lib.SEED}-latin-{name}-{k}")), T))
        out[name] = {"lines": len(L), "pages": len({l[1] for l in L}), "word_slots": sum(len(l[2]) for l in L),
                     "turns": len(T), "planted_turns": round(.01 * len(T)),
                     "latin_planted": summary(planted), "latin_plain": summary(plain),
                     "latin_planted_rows": planted, "latin_plain_rows": plain}
        print(name, "turns", len(T), "latin planted", out[name]["latin_planted"]["p_below_01"],
              "plain", out[name]["latin_plain"]["p_below_01"], flush=True)
        with_plant, without = [], []
        for c in range(COPIES_POWER):
            r = random.Random(f"{lib.SEED}-forecast-{name}-{c}")
            S = lib.shuffled_firsts(L, r)
            without.append(lib.test(S, T))
            with_plant.append(lib.test(lib.plant(S, T, r), T))
        out[name]["forecast_planted"] = summary(with_plant)
        out[name]["forecast_plain"] = summary(without)
        print(name, "forecast planted", out[name]["forecast_planted"]["p_below_01"],
              "plain", out[name]["forecast_plain"]["p_below_01"], flush=True)
    gates = {}
    for name in lib.TRANSCRIPTIONS:
        gates[f"{name} Latin planted >= 18/20"] = out[name]["latin_planted"]["p_below_01"] >= 18
        gates[f"{name} Latin plain <= 1/20"] = out[name]["latin_plain"]["p_below_01"] <= 1
        gates[f"{name} forecast >= 970/1000"] = out[name]["forecast_planted"]["p_below_01"] >= 970
    out["gates"], out["passed"] = gates, all(gates.values())
    lib.dump(Path(sys.argv[1]), out)
    for g, ok in gates.items():
        print("pass" if ok else "FAIL", g)
