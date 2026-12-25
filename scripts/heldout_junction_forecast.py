"""Planted-control forecast: does junction weighting improve held-out prediction over a redraw-only scribe?
Targets: the copying scribe writing from a real section's pages at beta 0, 1 or 2 (c 1). Candidates read the
target's odd pages and write each even page continuing from the real page before it (heldout.continued);
candidates are redraw only (beta 1e-9), beta 1 and beta 2. D = gap(redraw only) - min(gap beta 1, gap beta 2).
Usage: python3.14 -B -s scripts/heldout_junction_forecast.py SECTION [swap]
With swap: fit on the even pages, score the odd ones (less the first), candidate seeds 21 to 25."""
import json, sys
from pathlib import Path
ARGS = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import heldout as H  # noqa: E402
import copyjunction as C  # noqa: E402

CANDS, SEEDS, TARGET_SEEDS = (1e-9, 1, 2), (11, 12, 13, 14, 15), (97, 98, 99, 100, 101)


def main(sec, swap=False):
    seeds = (21, 22, 23, 24, 25) if swap else SEEDS
    mods = C.setup()
    full = H.Scribe(mods, H.manuscript(mods, sec))
    for bt in (0, 1, 2):
        for ts in TARGET_SEEDS:
            target = full.write(bt, 1, ts)
            g = {b: H.cgap(mods, target, b, 1, seeds, swap)[:2] for b in CANDS}
            D = g[1e-9][0] - min(g[1][0], g[2][0])
            print(json.dumps(dict(section=sec, swap=swap, beta=bt, seed=ts, D=round(D, 5),
                                  gaps={f"{b:g}": [round(x, 5) for x in v] for b, v in g.items()})), flush=True)


if __name__ == "__main__":
    main(ARGS[0], ARGS[1:] == ["swap"])
