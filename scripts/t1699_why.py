"""Why the T1699 forecast failed: how much of the planted line lean the strata can hold. Counts only.

Run after the forecast, not deciding. The manuscript's agreements are never read. Usage: t1699_why.py FILE DL [--out DIR]
"""
import random
import sys
from pathlib import Path

import t1699 as s

LEVELS = (("twin x page x third (planned)", 4), ("twin x page", 3), ("twin", 2))
COPIES = 200


def coarsen(design, fields):
    strata = {}
    for key, slots in zip(design["keys"], design["strata"]):
        strata.setdefault(key[:fields], []).extend(slots)
    return {**design, "strata": [strata[k] for k in sorted(strata)]}


def measure(design, name, level):
    ones = s.t.margins(design, design["seen"])
    size = {slot: (len(slots), k) for slots, k in zip(design["strata"], ones) for slot in slots}
    units = s.deciding_units(design)
    free = {slot for slot, (n, k) in size.items() if 0 < k < n}
    rows = [s.approx(design, units, s.copy_labels(design, ones, random.Random(f"{s.SEED}:why:{name}:{level}:{k}"), s.SD))
            for k in range(COPIES)]
    return {"level": level, "strata": len(design["strata"]),
            "tokens": len(size), "tokens_free_to_change": len(free),
            "units": len(units), "units_both_words_free": sum(u["a"] in free and u["b"] in free for u in units),
            "planted_mean_excess_share": sum(e for e, _ in rows) / COPIES,
            "planted_mean_z": sum(z for _, z in rows) / COPIES,
            "copies_p_below_01": sum(z > s.Z01 for _, z in rows), "copies": COPIES}


def main():
    args = sys.argv[1:]
    out = s.ROOT / "results" / "t1699"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    name, dl = args
    design = s.committed_design(dl, name, s.ROOT / "results" / "t1699")
    s.t.dump(out, f"why_{name}.json", [measure(coarsen(design, f), name, level) for level, f in LEVELS])


if __name__ == "__main__":
    main()
