#!/usr/bin/env python3
"""T1452: check T413e's report table against the recount under the rules in plan.md.

usage: t1452_compare.py REPORT.md JUDGED/recount.json REPLAY/recount.json CHECKS.csv
Exit status 1 if a deciding check fails.
"""
import csv
import json
import math
import sys

TEXT = {"control: dip cycle 35": "dip35", "control: dip cycle 70": "dip70",
        "control: uniform": "uniform", "control: line ends": "lineend", "Voynich": "voynich"}


def read_report(path):
    rows, flags, calls = {}, {}, {}
    with open(path, encoding="utf-8") as fh:
        for no, line in enumerate(fh, 1):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 7 and cells[0] in ("ZL", "IT2a"):
                if cells[1] == "controls":
                    flags[cells[0]] = (no, cells[6])
                else:
                    rows[cells[0], TEXT[cells[1]]] = (no, cells[2:])
            elif line.startswith(("Calls:", "Verdict:")):
                calls[line.split(":")[0]] = (no, line.strip())
    return rows, flags, calls


def passes(kind, p):
    return p <= .01 if kind.startswith("dip") else p > .05


def call(p):
    return "periodic" if p <= .01 else "none" if p > .05 else "undecided"


def lines(run):
    ok = {n: all(passes(k, r[k]["p"]) for k in TEXT.values() if k != "voynich")
          for n, r in run["rows"].items()}
    calls = {n: call(r["voynich"]["p"]) for n, r in run["rows"].items()}
    if not ok["ZL"]:
        verdict = "control-failed"
    elif ok["IT2a"]:
        verdict = calls["ZL"] if calls["ZL"] == calls["IT2a"] else "undecided"
    else:
        verdict = calls["ZL"] + " (ZL alone; IT2a controls failed)"
    word = {True: "pass", False: "FAIL"}
    text = "Calls: " + ", ".join(f"{n} {calls[n]} (controls {word[ok[n]]})" for n in ("ZL", "IT2a"))
    return {n: word[v] for n, v in ok.items()}, {"Calls": text + ".", "Verdict": f"Verdict: {verdict}."}


def pooled_se(p_t, own):
    n = own["draws"]
    floor = 1 / (n + 1)
    hits_t = round(p_t * (n + 1)) - 1
    if min(p_t, own["p"]) > floor + 5e-5 and max(p_t, own["p"]) < 1:
        return None
    pbar = (hits_t + own["hits"] + 1) / (2 * n + 2)
    return math.sqrt(pbar * (1 - pbar) / n)


def main():
    report, judged_path, replay_path, out = sys.argv[1:]
    rows, flags, calls = read_report(report)
    with open(judged_path) as fh:
        judged = json.load(fh)
    with open(replay_path) as fh:
        replay = json.load(fh)
    checks = []

    def add(rule, name, kind, what, no, target, own, tol, deciding=True):
        if tol is None:
            good = str(target) == str(own)
        else:
            good = abs(float(target) - own) <= tol
        checks.append([rule, name, kind, what, f"{report}:{no}", target,
                       own if isinstance(own, (int, str)) else f"{own:.6f}",
                       "exact" if tol is None else f"{tol:.6f}",
                       "ok" if good else "FAIL", "yes" if deciding else "no"])

    for (name, kind), (no, cells) in rows.items():
        events, pairs, s, best, p = cells
        own = judged["rows"][name][kind]
        seed = replay["rows"][name][kind]
        real = judged["rows"][name]["voynich"]["events"]
        add(1, name, kind, "events", no, int(events), real, None)
        if kind == "voynich":
            add(1, name, kind, "pairs", no, int(pairs), own["pairs"], None)
            add(1, name, kind, "best P", no, int(best), own["best_p"], None)
            se_p = pooled_se(float(p), own) or own["se_p"]
            add(2, name, kind, "S", no, s, own["S"], 4 * math.sqrt(2) * own["se_S"] + .005)
            add(2, name, kind, "p", no, p, own["p"], 4 * math.sqrt(2) * se_p + .00005)
        else:
            sd = {k: own["spread_" + k]["sd"] for k in ("S", "p", "pairs")}
            se_p = pooled_se(float(p), own) or own["se_p"]
            add(3, name, kind, "S", no, s, own["S"],
                4 * math.sqrt(2) * math.hypot(own["se_S"], sd["S"]) + .005)
            add(3, name, kind, "p", no, p, own["p"],
                4 * math.sqrt(2) * math.hypot(se_p, sd["p"]) + .00005)
            add(3, name, kind, "pairs", no, int(pairs), own["pairs"],
                4 * math.sqrt(2) * sd["pairs"] + .5)
            add(4, name, kind, "pairs, seed replay", no, int(pairs), seed["pairs"], None)
            add(4, name, kind, "best P, seed replay", no, int(best), seed["best_p"], None)
        for what, target, value in (("S", s, f"{seed['S']:.2f}"), ("p", p, f"{seed['p']:.4f}")):
            add(0, name, kind, what + ", seed replay", no, target, value, None, False)
    for rule_run, run, deciding in ((5, judged, True), (0, replay, False)):
        label = "" if deciding else ", seed replay"
        got_flags, got_calls = lines(run)
        for name, (no, target) in flags.items():
            add(rule_run, name, "controls", "outcome" + label, no, target, got_flags[name], None, deciding)
        for key, (no, target) in calls.items():
            add(rule_run, "both", key.lower(), "line" + label, no, target, got_calls[key], None, deciding)

    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["plan_rule", "transcription", "text", "quantity", "report_line", "report",
                    "recount", "tolerance", "result", "deciding"])
        w.writerows(checks)
    deciding = [c for c in checks if c[9] == "yes"]
    failed = [c for c in deciding if c[8] == "FAIL"]
    other = [c for c in checks if c[9] == "no" and c[8] == "FAIL"]
    print(f"deciding {len(deciding)}, failed {len(failed)}; other {len(checks) - len(deciding)}, "
          f"failed {len(other)}")
    for c in failed + other:
        print(*c[1:5], "report", c[5], "recount", c[6])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
