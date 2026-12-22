"""T811: every row's ZL, GC2a, FG2a and CD2a values side by side, and the issue's call for FG2a. Plan: results/t811/plan.md.

Usage: t811_table.py
Reads results/t646/scores.json and the frozen scorer's results/t811/score_fg/scores.json and score_cd/scores.json,
where "GC" holds the served reading. Writes results/t811/t811.md.
"""
import json
from collections import Counter
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results"
TESTABLE = ("replicates", "weaker", "contradicts")


def load(path):
    return json.loads((RES / path).read_text(encoding="utf-8"))


def claims():
    out = {}
    for line in (RES / "t646/plan.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("| ") and len(c) == 6:
            out.setdefault(c[0], (c[1], c[4]))
    return out


def value(cell):
    return cell.get("value", "not run: a control of its job failed")


def tally(calls):
    c = Counter(x.split(",")[0] for x in calls)
    n = sum(c[k] for k in TESTABLE)
    share = c["replicates"] / n if n else 0
    return c, n, share, "replicated" if share >= .8 and not c["contradicts"] else "not replicated"


def main():
    old, fg, cd = load("t646/scores.json"), load("t811/score_fg/scores.json"), load("t811/score_cd/scores.json")
    name = claims()
    rows = [k for k in old if old[k]["GC"]["call"] != "covered elsewhere"]
    for k in old:
        if not old[k]["ZL"] == fg[k]["ZL"] == cd[k]["ZL"]:
            raise SystemExit(f"row {k}: ZL differs between scorer runs")
    c, n, share, verdict = tally([fg[k]["GC"]["call"] for k in rows])
    gc = tally([old[k]["GC"]["call"] for k in rows])
    md = ["# T811 · Do the structure items hold in FG2a with the scorer frozen? (#414)\n",
          f"**{verdict.capitalize()}**, by the fixed rule: {c['replicates']} of {n} testable rows replicate in FG2a ({share:.0%}, bar 80%), "
          f"{c['weaker']} are weaker and {c['contradicts']} contradict.\n",
          "| Reading | Testable | Replicates | Weaker | Contradicts | Not testable | Not run | Share |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, (cc, nn, ss, _) in (("GC2a (T646)", gc), ("FG2a", (c, n, share, verdict))):
        md.append(f"| {label} | {nn} | {cc['replicates']} | {cc['weaker']} | {cc['contradicts']} | {cc['not testable']} | {cc['not run']} | {ss:.0%} |")
    md += ["", "CD2a is shown beside the others and gets no call: it lacks 66 language tags (F883).\n",
           "| Row | Claim | ZL value | GC2a value | FG2a value | CD2a value (beside) | Bar | GC2a call | FG2a call |",
           "|---|---|---|---|---|---|---|---|---|"]
    for k in rows:
        md.append(f"| {k} | {name[k][0]} | {value(old[k]['ZL'])} | {value(old[k]['GC'])} | {value(fg[k]['GC'])} | {value(cd[k]['GC'])} | "
                  f"{name[k][1]} | {old[k]['GC']['call']} | {fg[k]['GC']['call']} |")
    md += ["", "Rows L2-L4 were covered by T651 and T660 before T646 was scored and are not tallied. The claims that need a drawing "
           "gap's place (items 4 and 8) and `g` as a line-end sign (T421a) were set aside before scoring ([T646's list](../t646/plan.md)); "
           "FG2a marks no drawing gaps and has no `g`, so they are untestable here too, not misses."]
    (RES / "t811/t811.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
