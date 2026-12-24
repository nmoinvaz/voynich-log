"""The T1711 forecast at .4 under the other reading, shared words kept in both pairs. Not deciding.

Added after the deciding forecast was seen. Counts only: no correlation of the manuscript is computed.

Usage: t1711_kept.py FILE DL [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1663  # noqa: E402
import t1711  # noqa: E402


def main():
    args = sys.argv[1:]
    out = t1711.ROOT / "results" / "t1711"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    name, dl = args
    t1711.configure()
    design = t1711.design_of(dl, name, once=False)[1]
    picks = t1711.groups_of(design, t1711.layout(design))["all"]
    null = t1711.null_values(design, {"all": picks})["all"]["mean"]
    q99 = t1663.quantile(null, 99)
    values = t1711.planted_means(design, picks, t1711.SHARED, t1711.FORECAST_SEED, t1711.COPIES)
    t1663.dump(out, f"kept_{name}.json", {"null_q99": q99, "shared_shift": t1711.SHARED, "need": t1711.NEED_COPIES,
                                          "planted": t1711.summary(values, q99)})


if __name__ == "__main__":
    main()
