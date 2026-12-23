"""T1629: T1622's grille with a table sized to Currier B's vocabulary. Method: results/t1629/plan.md.

Usage: t1629.py check | pilot DL | time DL | control DL | measure DL reset|flow | score DL  [--out DIR]
"""
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1622  # noqa: E402

SEED, PILOT_TABLES, STEP, MAX_ROWS = 1629, 20, 40, 2400
T1622_SHA = "e75978ea3a88cab85b113c0f6c15467ef3125bbe6df3ad7c2ccefc67afc8b7d6"


def load_b(dl):
    if t1622.sha256(ROOT / "scripts" / "t1622.py") != T1622_SHA:
        raise ValueError("scripts/t1622.py differs from the plan")
    return t1622.currier_b(dl)


def distinct(text):
    return len({w for _, _, words in text for w in words})


def enough(median, target):
    return 10 * median >= 9 * target


def counts_at(rows, pools, template, variant):
    t1622.ROWS = rows
    return [distinct(t1622.generate(t1622.draw_table(pools, random.Random(f"{SEED}:pilot:{rows}:{k}")),
                                    template, variant)) for k in range(PILOT_TABLES)]


def run_pilot(dl, out):
    template = load_b(dl)
    pools = t1622.pools_of(template)
    target = distinct(template)
    sizes, chosen = [], None
    for rows in range(STEP, MAX_ROWS + 1, STEP):
        counts = counts_at(rows, pools, template, "reset")
        median = statistics.median(counts)
        sizes.append({"rows": rows, "cells": rows * t1622.COLUMNS, "median": median,
                      "min": min(counts), "max": max(counts), "counts": counts})
        if enough(median, target):
            chosen = rows if 10 * median <= 11 * target else None
            break
    data = {"tokens": sum(len(words) for _, _, words in template), "target": target,
            "columns": t1622.COLUMNS, "sizes": sizes, "rows": chosen}
    if chosen:
        data["flow_counts"] = counts_at(chosen, pools, template, "flow")
    t1622.dump(out, "pilot.json", data)
    md = ["# T1629 table-size pilot", "", "Distinct word counts alone. No drift is computed.", "",
          f"Currier B: {target:,} word types on {data['tokens']:,} tokens. A size qualifies when the median of "
          f"{PILOT_TABLES} reset texts is at least 90% of that.", ""]
    if chosen:
        md += [f"**Chosen size: {chosen} rows x {t1622.COLUMNS} columns.** Flow texts from the same seeds have "
               f"a median of {statistics.median(data['flow_counts']):,.1f} distinct words.", ""]
    else:
        md += ["**No size qualifies.**", ""]
    md += ["| Rows | Cells | Median distinct | Min | Max | Median / target |", "|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {s['rows']} | {s['cells']:,} | {s['median']:,.1f} | {s['min']:,} | {s['max']:,} | "
           f"{100 * s['median'] / target:.1f}% |" for s in sizes]
    (out / "pilot.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def apply_size(out):
    rows = json.loads((out / "pilot.json").read_text())["rows"]
    if not rows:
        raise SystemExit("no table size qualifies")
    t1622.ROWS, t1622.SEED = rows, SEED
    return rows


def retitle(path, extra=()):
    text = path.read_text(encoding="utf-8").replace("# T1622 ", "# T1629 ", 1)
    path.write_text(text + "".join(f"\n{line}\n" for line in extra), encoding="utf-8")


def check():
    t1622.check()
    assert enough(3784.5, 4205) and not enough(3784, 4205)
    pools = [["", "o", "qo"], ["ch", "sh", "k", ""], ["y", "ol", ""]]
    template = [("B", "2", [""] * 15)] * 50
    t1622.ROWS = 80
    table = t1622.draw_table(pools, random.Random(1))
    assert len(table) == 80
    wide = [[(f"{r}.{c}", "", "") for c in range(t1622.COLUMNS)] for r in range(80)]
    assert distinct(t1622.generate(wide, template, "reset")) == 50 * t1622.COLUMNS
    assert counts_at(40, pools, template, "reset") == counts_at(40, pools, template, "reset")
    t1622.ROWS = 40
    print("t1629 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1629"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args[:2]
    out.mkdir(parents=True, exist_ok=True)
    if phase == "pilot":
        return run_pilot(dl, out)
    rows = apply_size(out)
    if phase == "time":
        template = load_b(dl)
        pools = t1622.pools_of(template)
        start = time.time()
        table = t1622.draw_table(pools, random.Random(f"{SEED}:time"))
        t1622.measure(t1622.generate(table, template, "reset"))
        print(f"one table of {rows} rows: {time.time() - start:.2f} s")
        return
    load_b(dl)
    if phase == "control":
        t1622.run_control(dl, out)
        data = json.loads((out / "control.json").read_text())
        twins = sum(r["twins"] >= t1622.t1600.MIN_PAIRS for r in data["planted"])
        retitle(out / "control.md", [f"Table: {rows} rows x {t1622.COLUMNS} columns. Planted tables with 5 or more "
                                     f"twin pairs: {twins} of {t1622.CONTROLS} (at least 18 needed)."])
    elif phase == "measure":
        t1622.run_measure(dl, out, args[2])
    else:
        t1622.run_score(dl, out)
        retitle(out / "score.md", [f"Table: {rows} rows x {t1622.COLUMNS} columns."])


if __name__ == "__main__":
    main()
