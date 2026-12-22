"""T700: tables and verdicts from results/t700/*.json.

Usage: t700_report.py OUTDIR gate|score
"""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
READINGS = ("ZL3b", "IT2a")
HANDS = ("1", "2", "3", "4", "5")
ITEMS = {"9": ("next", "prime_plume", "prime_loop"), "11": ("G", "F")}
NAMES = {"next": "plume to next word (T619)", "prime_plume": "plume to nearby plumes", "prime_loop": "loop to nearby loops",
         "G": "G, break ignores next word", "F": "F, last word fits", "next_t383": "plume to next word (T383a z, descriptive)"}


def load(phase, reading, key):
    return json.loads((OUT / f"{phase}_{reading}_{key}.json").read_text())


def call(rows):
    ok = [r["positive"] for g, r in rows.items() if g in HANDS and r["testable"]]
    if len(ok) < 2:
        return "untestable"
    return "shared" if all(ok) else "one hand's" if sum(ok) == 1 else "mixed"


def item_call(calls):
    got = {c for c in calls if c != "untestable"}
    return "untestable" if not got else got.pop() if len(got) == 1 else "mixed"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def gate_md():
    md = []
    for reading in READINGS:
        rows = []
        for keys in ITEMS.values():
            for key in keys:
                for g, r in load("gate", reading, key).items():
                    if r.get("skipped"):
                        continue
                    rows.append((key, g, r["lines"], r["n"], r["half"], r["full"], r["removed"],
                                 "testable" if r["testable"] else "untestable"))
        md += [f"### {reading}", ""] + table(["Key", "Hand", "Lines", "n", "Half of 20", "Full of 20", "Removed of 20", "Gate"], rows) + [""]
    return "\n".join(md)


def cell(key, r):
    if r.get("skipped"):
        return "-"
    mark = "" if r["testable"] is not False else " (untestable)"
    if r.get("value") is None and r.get("z") is None:
        return "no data" + mark
    if key == "next":
        text = f"{r['value']:+.1f} pts, z {r['z']:.1f}"
    elif key == "next_t383":
        return f"z {r['z']:.1f}"
    elif key.startswith("prime"):
        text = f"O/E {r['value']:.2f}, z {r['z']:.1f}"
    else:
        text = f"{r['value']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], bar {r['bar']:+.3f}"
    return text + (", **yes**" if r["positive"] else ", no") + mark


def score_md():
    md = []
    for item, keys in ITEMS.items():
        calls = {}
        md += [f"## Item {item}", ""]
        for reading in READINGS:
            calls[reading] = {key: call(load("score", reading, key)) for key in keys}
        md += table(["Key", "ZL3b verdict", "IT2a verdict"], [(NAMES[k], calls["ZL3b"][k], calls["IT2a"][k]) for k in keys])
        md += ["", f"Item {item}: **{item_call(calls['ZL3b'].values())}** (ZL3b); {item_call(calls['IT2a'].values())} (IT2a).", ""]
        shown = keys + (("next_t383",) if item == "9" else ())
        for reading in READINGS:
            data = {k: load("score", reading, k) for k in shown}
            md += [f"### {reading}", ""]
            md += table(["Hand", *(NAMES[k] for k in shown)],
                        [(g, *(cell(k, data[k][g]) for k in shown)) for g in ("1", "2", "3", "5", "A-1")])
            md.append("")
    return "\n".join(md)


if __name__ == "__main__":
    print(gate_md() if sys.argv[2] == "gate" else score_md())
