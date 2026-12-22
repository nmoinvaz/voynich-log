"""T743: list every logged seven-pair unit with its fixed gate and logged side, from committed result files only.

Usage: python3 -I t743_units.py   (writes results/t743/units.json and units.md)
"""
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUT = RESULTS / "t743"
UNITS = []


def read(task, name):
    return json.loads((RESULTS / task / f"{name}.json").read_text())


def add(finding, task, reading, unit, level, pairs=None, e=None, plant=None, cut=None, detected=None, gate=None, p=None, o=None):
    if p is None:
        side = "not read"
    else:
        side = "excess" if p < level and o > e else "null"
    UNITS.append(dict(id=f"{task} {reading} {unit}", finding=finding, task=task, reading=reading, unit=unit, level=level, pairs=pairs, E=e,
                      plant=plant, cut=cut, detected=detected, gate=gate or ("testable" if detected >= 16 else "untestable"), p=p, O=o, side=side))


def add_record(finding, task, reading, unit, level, g, s=None, n=None, gate=None):
    """g is a logged gate record, s the logged score of the same unit."""
    total = None if s is None or s.get("p") is None else s["total"]
    add(finding, task, reading, unit, level, pairs=g.get("pairs", g.get("adjacent")) if n is None else n, e=g["expected"], plant=g["target"],
        cut=g["cut"], detected=g["detected"], gate=gate, p=None if s is None else s.get("p"), o=total)


def turn():
    for name in ("ZL3b", "IT2a", "GC2a"):
        for kind, g in read("t662", f"gate_{name}")["classes"].items():
            add("F743", "t662", name, kind, .01, pairs=g["pairs"], e=g["expected"], plant=f"+{g['target']}", cut=g["cut"], detected=g["detected"])


def hands():
    for name, tag in (("ZL3b", ""), ("IT2a", ""), ("ZL3b", "_davis")):
        gate, score = read("t668", f"gate_{name}{tag}")["groups"], read("t668", f"score_{name}{tag}")["groups"]
        for key, g in gate.items():
            if g.get("skipped") or (tag and g["expected"] == read("t668", f"gate_{name}")["groups"].get(key, {}).get("expected")):
                continue
            add_record("F760", "t668", name + tag, key, .01, g, score[key])


def sections():
    for name in ("ZL3b", "IT2a"):
        gate, score = read("t701", f"gate_{name}")["groups"], read("t701", f"score_{name}")["groups"]
        seen = set()
        for key, g in gate.items():
            mark = (g.get("adjacent"), g.get("expected"), g.get("cut"))
            if "detected" not in g or mark in seen:
                continue
            seen.add(mark)
            add_record("F780", "t701", name, key, .01, g, score[key])


def quires():
    for name in ("ZL3b", "IT2a"):
        score = read("t712", f"score_{name}")["groups"]
        for hand in "123":
            for key, g in read("t712", f"gate_{name}_h{hand}")["groups"].items():
                if "detected" in g:
                    add_record("F800", "t712", name, key, .05, g, score[key])


def paragraph_break():
    for name in ("ZL3b", "IT2a"):
        g = read("t705", f"gate_{name}")
        add_record("F788", "t705", name, "cross-break", .05, g, read("t705", f"score_{name}")["break_all"], n=g["breaks"])


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def positions():
    score = {}
    for line in (RESULTS / "t707/tables.md").read_text().splitlines():
        c = cells(line)
        if len(c) > 12 and c[1] == "AB":
            score[c[0], c[2]] = (int(c[5]), float(c[11]))
    for line in (RESULTS / "t707/gate.md").read_text().splitlines():
        c = cells(line)
        if len(c) == 14 and c[1] in ("1→2", "2→3", "Middle", "Last"):
            o, p = score[c[0], c[1]]
            add("F795", "t707", c[0], c[1], .05, pairs=int(c[2]), e=float(c[3]), plant=int(c[6]), cut=int(c[7]), detected=int(c[12]), p=p, o=o)


def midline():
    g, s = read("t708", "controls_c"), read("t708", "score_ZL3b")
    add("F796", "t708", "ZL3b", "mid-line words", .05, pairs=s["rows"], e=g["expected"], plant=g["target"], cut=g["cut"], detected=g["passed"],
        p=s["seven"]["p"], o=s["seven"]["total"])


def restarts():
    for name in ("ZL3b", "IT2a"):
        score = read("t721", f"score_{name}")
        add_record("F811", "t721", name, "post-stem", .05, read("t721", f"gate_{name}"), score["post"])
        s = score["last"]
        add("F811", "t721", name, "last word before stem", .05, pairs=s["n"], e=s["expected"], gate="not gated", p=s["p"], o=s["total"])
    for name in ("ZL3b", "IT2a"):
        gate, score = read("t724", f"gate_{name}"), read("t724", f"score_{name}")
        for key, label in (("post", "(i) post-stem above"), ("open", "(ii) line n opener"), ("own", "(iii) own line opener")):
            add_record("F814", "t724", name, label, .05, gate["partners"][key], score["partners"][key], n=gate["pairs"])


def labels():
    for name in ("ZL3b", "IT2a"):
        score = read("t726", f"score_{name}")
        add_record("F821", "t726", name, "label pairs", .05, read("t726", f"gate_{name}"), score["label"])
        s = score["above"]
        add("F821", "t726", name, "label under line", .05, pairs=s["n"], e=s["expected"], gate="not gated", p=s["p"], o=s["total"])


def no_split():
    for name in ("ZL3b", "IT2a"):
        gate, score = read("t730", f"gate_{name}"), read("t730", f"score_{name}")
        for key, label in (("above", "(i) word above"), ("open", "(ii) line n opener")):
            add_record("F840", "t730", name, label, .05, gate["partners"][key], score["partners"][key], n=gate["pairs"])


def transfer():
    score = read("t732", "score")
    for name, on in (("ZL3b", "M"), ("GC2a", "M"), ("IT2a", "M3")):
        add_record("F822", "t732", name, f"on {on}", .05, read("t732", f"gate_{name}"), score[f"{name} on {on}"])


def groups():
    for name in ("ZL3b", "IT2a"):
        score = read("t736", f"score_{name}")["groups"]
        for g in read("t736", f"gate_{name}"):
            if "detected" not in g:
                continue
            add_record("F824", "t736", name, g["group"], .05, g, score[g["group"]])


def rings():
    for name in ("ZL3b", "IT2a"):
        add_record("F825", "t737", name, "ring pairs", .05, read("t737", f"gate_{name}"), read("t737", f"score_{name}")["ring"])


VERDICT = dict(F743="T662 control-failed", F760="T668 supported", F780="T701 supported", F788="T705 undecided", F795="T707 undecided",
               F796="T708 undecided", F800="T712 supported", F811="T721 supported", F814="T724 supported", F821="T726 supported",
               F822="T732 exploratory", F824="T736 undecided", F825="T737 refuted", F840="T730 undecided")


def main():
    for f in (turn, hands, sections, paragraph_break, positions, midline, quires, restarts, labels, transfer, groups, rings, no_split):
        f()
    if len({u["id"] for u in UNITS}) != len(UNITS):
        raise ValueError("duplicate unit ids")
    OUT.mkdir(exist_ok=True)
    (OUT / "units.json").write_text(json.dumps(UNITS, indent=1) + "\n")
    md = ["# T743: logged seven-pair units, their fixed gates and logged sides\n",
          "Read from committed result files by `scripts/t743_units.py`, before any binomial run. Detected is of 20 plants.",
          "Side is the logged observed call at the unit's own level: excess, null (read, no excess) or not read.\n",
          "| Finding | Verdict | Reading | Unit | Level | Pairs | E | Fixed plant | Cut | Detected | Fixed gate | Logged p | Side |",
          "|" + "---|" * 13]
    dash = lambda x: "-" if x is None else x
    for u in UNITS:
        p = "-" if u["p"] is None else f"{u['p']:.4f}"
        md.append(f"| {u['finding']} | {VERDICT[u['finding']]} | {u['reading']} | {u['unit'].replace('|', ' / ')} | {u['level']} | {dash(u['pairs'])} | {u['E']:.2f} | "
                  f"{dash(u['plant'])} | {dash(u['cut'])} | {dash(u['detected'])} | {u['gate']} | {p} | {u['side']} |")
    (OUT / "units.md").write_text("\n".join(md) + "\n")
    print(f"{len(UNITS)} units")


if __name__ == "__main__":
    main()
