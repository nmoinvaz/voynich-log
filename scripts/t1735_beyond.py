"""T1735, after the failed forecast: power past the planned grid, and page size against legibility.

No z of the manuscript is computed. Usage: t1735_beyond.py DL [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1735  # noqa: E402

TOPS = (12.0, 16.0, 32.0)


def main():
    t1735.t1696.below_normal()
    args = sys.argv[1:]
    out = t1735.ROOT / "results" / "t1735"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    dl, = args
    t1735.t1712.setup()
    bench = t1735.committed_bench(dl, t1735.ROOT / "results" / "t1735")
    tokens = [float(bench.design["cells"][i]["tokens"]) for i in bench.ids]
    fields = t1735.fields_of(dl, t1735.NAME)
    study = t1735.Study(tokens, [fields[p].get("L", "?") for p in bench.pages])
    size = study.judge(bench.shares)
    power = {f"{top:.1f}": t1735.summary(bench.copies(t1735.FORECAST_SEED, t1735.COPIES, bench.growth(top)))
             for top in TOPS}
    t1735.t1696.dump(out, "beyond.json", {"tokens_against_share": size, "growth_past_the_grid": power})


if __name__ == "__main__":
    main()
