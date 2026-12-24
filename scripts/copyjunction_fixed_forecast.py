"""Planted-control forecast for the untuned test: the copying scribe with and without T213's junction step at beta 2.
No model is held against a Voynich value.
Usage: python3.14 -B -s scripts/copyjunction_fixed_forecast.py"""
import concurrent.futures, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copyjunction as C  # noqa: E402

MODELS = {"copying": (0, 1), "combined": (2, 1), "junction": (2, 0)}
TARGETS = {"combined": (2, 1), "copying": (0, 1)}
KEYS = C.TUNE + C.TEST


def run(job):
    name, label, tseed = job
    sec = C.Section(C.setup(), name)
    t = sec.traits(sec.write(*TARGETS[label], tseed))
    held = {}
    for model, cell in MODELS.items():
        count = {k: 0 for k in KEYS}
        for s in C.TEST_SEEDS:
            r = sec.traits(sec.write(*cell, s))
            for k in KEYS: count[k] += not C.match(k, r[k], t[k], name, True)
        held[model] = sorted(k for k, n in count.items() if n >= 3)
    m = {k: len(v) for k, v in held.items()}
    verdict = "supported" if m["combined"] <= m["copying"] - 2 else "refuted" if m["combined"] >= m["copying"] else "undecided"
    print(name, label, tseed, m, verdict, flush=True)
    return f"{name}, {label}, seed {tseed}", {"missed": held, "verdict": verdict}


def main():
    jobs = [(n, l, s) for n in ("B", "A") for l in TARGETS for s in (97, 99, 101)]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        out = dict(pool.map(run, jobs))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
