"""Apply the original row rules to the two ZL substitutions."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t734_panel as prior
from t757_edits import ROOT, METHODS, runner, verify

panel = prior.panel
CALLS = ("replicates", "weaker", "weaker, at chance", "contradicts", "not testable")


def removed(before, after):
    return before == "replicates" and after in ("contradicts", "not testable")


def fixture(fault):
    calls = ("replicates", "weaker", "contradicts", "not testable")
    actual = [removed("replicates", c) for c in calls]
    verify(actual == [False, fault == "rule", True, True] and not removed("weaker", "contradicts"),
           "dependence classification")
    verify(panel.verdict(calls)[-1] == "in doubt" and panel.verdict(calls[:2])[-1] == "partial"
           and panel.verdict(["replicates"]*4+["weaker"])[-1] == "stands", "panel threshold")


def inspect(folder, mutate=False):
    for job in runner.JOBS:
        token = folder / job / "done"
        verify(token.is_file() and token.read_text() == "ok\n", "incomplete "+job)
    reader = prior.Jobs(folder)
    scores = {k: prior.score(reader, k) for k in panel.ROWS}
    if mutate:
        scores["7b"]["control"] = not scores["7b"]["control"]
    for key, result in scores.items():
        verify(result["call"] in CALLS and (result["call"] == "not testable") == (not result["control"]),
               "invalid control status "+key)
    return scores


def display(key, result):
    value = result["value"]
    return value.replace(" in ", " vs ") if key == "10c" else value


def report(fault):
    fixture(fault)
    original = prior.verify(False)
    scores = {"original": {k: original[k]["ZL"] for k in panel.ROWS}}
    for variant in METHODS:
        scores[variant] = inspect(ROOT / variant / "all", fault == "control")
    print("# T757 · Panel comparison")
    print("\nAll original ZL rows replicate. The T646 thresholds apply throughout.")
    print("A failed control makes a row not testable even if a value was printed.")
    print("\n## Verdicts")
    print("\n| Reading | Testable | Replicate | Weaker | Contradict | Not testable | Share | Verdict |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for name, entries in scores.items():
        counts, n, share, verdict = panel.verdict([v["call"] for v in entries.values()])
        print(f"| {name} | {n} | {counts['replicates']} | {counts['weaker']} | "
              f"{counts['contradicts']} | {counts['not testable']} | {share:.2%} | {verdict} |")
    print("\n## All scored rows")
    print("\n| Row | Claim | Original | Full | Call | Shared | Call | Flagged by full joining |")
    print("|---|---|---|---|---|---|---|---|")
    seen = []
    for line in (prior.ARCHIVE / "table.md").read_text().splitlines():
        fields = [v.strip() for v in line.split("|")[1:-1]]
        if not fields or fields[0] not in panel.ROWS:
            continue
        key, claim = fields[:2]
        seen.append(key)
        old, full, shared = [v[key] for v in scores.values()]
        verify(old["call"] == "replicates", "unexpected original call")
        flag = removed(old["call"], full["call"])
        print("| " + " | ".join([key, claim, display(key, old), display(key, full), full["call"],
                                  display(key, shared), shared["call"], "yes" if flag else "no"]) + " |")
    verify(seen == panel.ROWS, "missing or extra panel rows")
    print("\nThe 7b row uses T369's historical single-seed call. See the separate paired analysis.")
    print("T646 assigned L2 through L4 elsewhere. They stay outside this comparison.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("rule", "control"))
    report(parser.parse_args().mutate)
