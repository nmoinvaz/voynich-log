"""Planted-control forecast for the copying-plus-junction generator: no model is held against a Voynich value.
Usage: python3.14 -B -s scripts/copyjunction_forecast.py"""
import concurrent.futures, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copyjunction as C  # noqa: E402

TARGETS = {"combined (beta 2, c 1)": (2, 1), "copying only (beta 0, c 1)": (0, 1), "junction only (beta 2, c 0)": (2, 0)}


def misses(r, t, keys, sec):
    return [k for k in keys if not C.match(k, r[k], t[k], sec, True)]


def run(job):
    name, label = job
    sec = C.Section(C.setup(), name)
    C.self_test(sec)
    t = sec.traits(sec.write(*TARGETS[label], 99))
    cells = [(b, c) for b in C.BETAS for c in C.COPIES if (b, c) != (0, 0)]
    fit = {cell: sum(len(misses(sec.traits(sec.write(*cell, s)), t, C.TUNE, name)) for s in C.FIT_SEEDS) / 3 for cell in cells}
    pick = lambda ok: min((cell for cell in cells if ok(*cell)), key=lambda cell: (fit[cell], cell))
    chosen = {"combined": pick(lambda b, c: b and c), "copying": pick(lambda b, c: not b), "junction": pick(lambda b, c: not c)}
    held = {}
    for model, cell in chosen.items():
        count = {k: 0 for k in C.TEST}
        for s in C.TEST_SEEDS:
            for k in misses(sec.traits(sec.write(*cell, s)), t, C.TEST, name): count[k] += 1
        held[model] = sorted(k for k, n in count.items() if n >= 3)
    m = {k: len(v) for k, v in held.items()}
    best = min(m["copying"], m["junction"])
    verdict = "supported" if m["combined"] <= best - 2 else "refuted" if m["combined"] >= best else "undecided"
    print(name, label, chosen, m, verdict, flush=True)
    return f"{name}, {label}", {"fit": {f"{b},{c}": v for (b, c), v in fit.items()}, "chosen": chosen,
                                "held_out_missed": held, "verdict": verdict}


def main():
    jobs = [(name, label) for name in ("B", "A") for label in TARGETS]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        out = dict(pool.map(run, jobs))
    print(json.dumps({"tune": C.TUNE, "test": C.TEST, "targets": out}, indent=1))


if __name__ == "__main__":
    main()
