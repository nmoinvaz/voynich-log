"""T1259: switch each unstated parse step and count what moves. Usage: t1259_unstated.py DL WT OUT"""
import csv, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1259_recount as R  # noqa: E402

B = ("ZL3b-B", "IT2a-B", "GC2a-B")
SWITCHES = (("guessed", "keep"), ("continuing", "all"), ("nextline", "any"), ("lastword", "any"),
            ("opener", "first_readable"), ("pages", "all"), ("atpara", "ignore"), ("comma", "join"), ("alt", "last"))


def measure(dl):
    out = {}
    for reading in R.FILES:
        cell = R.Cell(R.sample(R.load(dl, reading), "B", "First"))
        rows, excess = cell.score()
        out[f"{reading}-B"] = (cell.L, float(excess), {x["unit"]: x for x in rows})
    return out


def main():
    dl, wt, out = map(Path, sys.argv[1:4])
    R.low_priority()
    default = dict(R.OPT)
    base = measure(dl)
    table = [["switch", "cell", "lines", "aiin_opens", "aiin_expected", "aiin_ratio", "aiin_length", "closer_excess",
              "y_ratio", "ain_ratio", "calls_changed", "exact_rows_changed", "short_rises"]]
    for key, value in (("none", ""),) + SWITCHES:
        R.OPT.clear()
        R.OPT.update(default)
        if value:
            R.OPT[key] = value
        got = measure(dl)
        for cell in B:
            L, excess, units = got[cell]
            was = base[cell][2]
            a = units["aiin"]
            calls = [u for u in sorted(set(units) | set(was))
                     if units.get(u, {}).get("call", "-") != was.get(u, {}).get("call", "-")]
            moved = sum((units.get(u, {}).get("opens"), units.get(u, {}).get("exp"))
                        != (was.get(u, {}).get("opens"), was.get(u, {}).get("exp")) for u in set(units) | set(was))
            table.append([f"{key}={value}" if value else "none", cell, L, a["opens"], f"{float(a['exp']):.2f}",
                          f"{float(a['opens'] / a['exp']):.3f}", f"{float(a['length']):+.3f}", f"{excess:+.3f}",
                          f"{float(units['y']['opens'] / units['y']['exp']):.3f}",
                          f"{float(units['ain']['opens'] / units['ain']['exp']):.3f}", " ".join(calls), moved,
                          " ".join(u for u, x in units.items() if x["cls"] == "short" and x.get("call") == "rise")])
        print(key, value, flush=True)
    with open(out / "unstated.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(table)


if __name__ == "__main__":
    main()
