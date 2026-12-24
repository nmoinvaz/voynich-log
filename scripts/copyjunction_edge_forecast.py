"""Planted-control forecast for the edge-tuned test: beta of T213's junction step is set on the edge trait alone,
then the copying scribe with and without the step is scored on the other 25 traits. No Voynich value is used.
Usage: python3.14 -B -s scripts/copyjunction_edge_forecast.py"""
import concurrent.futures, json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copyjunction as C  # noqa: E402
import scorecard as SC  # noqa: E402

BETAS = (.25, .5, .75, 1, 1.25, 1.5, 2)
TARGETS = {"combined": (1, 1), "copying": (0, 1)}
REST = [k for k in C.TUNE + C.TEST if k != "sc:edge"]


def pick_beta(sec, edge):
    med = {b: statistics.median(SC.edge(C.glyph_pages(sec.write(b, 1, s))) for s in C.FIT_SEEDS) for b in BETAS}
    return min(BETAS, key=lambda b: (abs(med[b] - edge), b)), med


def run(job):
    name, label, tseed = job
    sec = C.Section(C.setup(), name)
    t = sec.traits(sec.write(*TARGETS[label], tseed))
    beta, med = pick_beta(sec, t["sc:edge"])
    held = {}
    for model, cell in {"copying": (0, 1), "combined": (beta, 1)}.items():
        count = {k: 0 for k in REST}
        for s in C.TEST_SEEDS:
            r = sec.traits(sec.write(*cell, s))
            for k in REST: count[k] += not C.match(k, r[k], t[k], name, True)
        held[model] = sorted(k for k, n in count.items() if n >= 3)
    m = {k: len(v) for k, v in held.items()}
    verdict = "supported" if m["combined"] <= m["copying"] - 2 else "refuted" if m["combined"] >= m["copying"] else "undecided"
    print(name, label, tseed, "beta", beta, m, verdict, flush=True)
    return f"{name}, {label}, seed {tseed}", {"beta": beta, "edge_by_beta": med, "missed": held, "verdict": verdict}


def main():
    jobs = [(n, l, s) for n in ("B", "A") for l in TARGETS for s in (97, 99, 101)]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        out = dict(pool.map(run, jobs))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
