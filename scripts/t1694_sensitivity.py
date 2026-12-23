"""T1694, after the failed forecast, not deciding: the forecast under two other designs, from margins alone.

Usage: t1694_sensitivity.py DL [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1694_run as base  # noqa: E402


def no_third(stream):
    for (page, lang, cls, twin, _), long, label in stream:
        yield (page, lang, cls, twin, 0), long, label


def main():
    args = sys.argv[1:]
    out = base.ROOT / "results" / "t1694"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    dl, = args
    base.lower_priority()
    data = {}
    for name in base.FILES:
        lines, index = base.read_lines(dl, name)
        for label, stream in (("literal word type", base.units(lines, index, "literal word type")),
                              ("no position third", no_third(base.units(lines, index)))):
            d = base.design(stream)
            record = base.power(d)
            record["counts"] = {k: v for k, v in base.counts_record(d).items() if k != "cells"}
            data[f"{name} {label}"] = record
            print(name, label, f"passed {record['passed']}/{base.COPIES}; excess for {base.NEED_COPIES} "
                  f"{record['excess_for_need']}; units that can vary {record['counts']['units_in_those']}")
    base.dump(out, "sensitivity.json", data)


if __name__ == "__main__":
    main()
