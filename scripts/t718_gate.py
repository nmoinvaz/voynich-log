"""T718 gate: 20 unplanted bases and 20 half-planted bases per cell and item. Plan: results/t718/plan.md.
Usage: t718_gate.py REPO BIBLES SCRIPTS DL OUTDIR READING CELL ITEM
CELL: 1 (hand 1, A) | 2 (hand 2, B) | 3 (hand 3, B) | 5 (hand 5, B, descriptive) | 3A (hand 3, A, descriptive). ITEM: 1 | 3.
Descriptive cells get the 20 unplanted bases only. Needs calib_READING_ITEM_LANG.json; when its calibration failed (ok=false) only the unplanted bases run and the gate is false. Writes gate_READING_CELL_ITEM.json."""
import json, sys, time
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t718_common as C  # noqa: E402
sys.argv = ARGS

CELL = {"1": ("1", "A"), "2": ("2", "B"), "3": ("3", "B"), "5": ("5", "B"), "3A": ("3", "A")}
NRUN, HITS = 20, 16
NEG, PBASE, PSEED = 718000, 718500, 718900


def percentile95(v):
    s = sorted(v); x = .95 * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def evaluators(B, hand, lang, item, q):
    S, PP = C.hand_cut(B, hand, lang); PS, PPP = C.pooled(B, lang); ids = [p for p in B["ids"][lang] if p in C.H.pages_of(B, hand, lang)]
    if item == "1":
        tab = C.core_table(PS)
        return (lambda seed: C.value1(C.base_S(S, ids, seed))["gain"],
                lambda seed, pseed: C.value1(C.plant_S(C.base_S(S, ids, seed), tab, q, pseed))["gain"], C.H.nadj(S))
    tab = C.first_table(PPP)
    return (lambda seed: C.value3(C.base_P(PP, seed))["f"],
            lambda seed, pseed: C.value3(C.plant_P(C.base_P(PP, seed), tab, q, pseed))["f"], C.H.nadj(S))


if __name__ == "__main__":
    repo, out = ARGS[1], Path(ARGS[5]); reading, cell, item = ARGS[6:9]
    hand, lang = CELL[cell]; descriptive = cell in ("5", "3A")
    C.P.setup(ARGS[1], ARGS[2], ARGS[4])
    cal = json.loads((out / f"calib_{reading}_{item}_{lang}.json").read_text())
    uncal = not cal.get("ok")
    descriptive = descriptive or uncal
    q = cal["q"]; t0 = time.time()
    B = C.load(repo, reading); base, plant, nadj = evaluators(B, hand, lang, item, q)
    neg = []
    for i in range(NRUN):
        neg.append(base(NEG + i)); print(reading, cell, item, "neg", i, round(neg[-1], 3), flush=True)
    bar = percentile95(neg); res = dict(reading=reading, cell=cell, hand=hand, lang=lang, item=item, q=q, adjacent=nadj, neg=neg, bar=bar, descriptive=descriptive, uncalibrated=uncal, detected=None, gate=False)
    if not descriptive:
        pl = []
        for i in range(NRUN):
            pl.append(plant(PBASE + i, PSEED + i)); print(reading, cell, item, "plant", i, round(pl[-1], 3), flush=True)
        det = sum(v > bar for v in pl)
        res.update(planted=pl, detected=det, gate=det >= HITS)
    (out / f"gate_{reading}_{cell}_{item}.json").write_text(json.dumps(res, indent=1))
    print(reading, cell, item, "bar", round(bar, 3), "detected", res.get("detected"), "gate", res.get("gate"), f"{time.time() - t0:.0f}s", flush=True)
