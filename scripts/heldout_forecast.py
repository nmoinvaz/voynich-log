"""Planted-control forecast for the held-out score: can it tell copying scribes with different junction strengths
apart? Targets are the copying scribe's own text, written from a real section's pages at a known beta; candidates
learn from the target's odd pages only and are scored on its even pages. No manuscript page is scored.
Usage: python3.14 -B -s scripts/heldout_forecast.py"""
import statistics, sys
from pathlib import Path
ARGS = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import heldout as H  # noqa: E402
import copyjunction as C  # noqa: E402

BETAS, CAND_SEEDS, TARGET_SEEDS = (0, 1, 2), (11, 12, 13, 14, 15), (97, 98, 99, 100, 101)


def main():
    mods = C.setup()
    for sec in ("B", "A"):
        real = H.manuscript(mods, sec)
        full = H.Scribe(mods, real)
        for bt in BETAS:
            for ts in TARGET_SEEDS:
                target = full.write(bt, 1, ts)
                fit, test = H.halves(target)
                g = {b: H.gap(mods, fit, test, b, 1, CAND_SEEDS) for b in BETAS}
                best = min(g, key=lambda b: g[b][0])
                gaps = " ".join(f"b{b} {g[b][0]:+.4f} (spread {g[b][1]:.4f})" for b in BETAS)
                print(f"{sec} target beta {bt} seed {ts}: {gaps}; picked {best} {'right' if best == bt else 'WRONG'}", flush=True)


if __name__ == "__main__":
    main()
