"""Build results/t1552/checks.csv from the two trees t1552_all.sh leaves in WORK.
Usage: t1552_checks.py WORK    (from the repository root)"""
from pathlib import Path
import csv
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
WORK = Path(sys.argv[1])
ROWS = []


def log(tree, name):
    return (WORK / "log" / tree / f"{name}.out").read_text()


def out(tree, rel):
    return (WORK / tree / "results" / rel).read_text()


def logged(rel):
    return (ROOT / "results" / rel).read_text()


def repro(task, finding, rel, got):
    """A committed rerun against the logged file, with the first differing line."""
    a, b = logged(rel).splitlines(), got.splitlines()
    bad = next((i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
    if bad is None and len(a) != len(b):
        bad = min(len(a), len(b)) + 1
    ROWS.append([task, finding, "reproduction", f"results/{rel}" + (f":{bad}" if bad else ""),
                 "", "", "pass" if bad is None else "FAIL", "no"])


def line_of(rel, pattern):
    for i, s in enumerate(logged(rel).splitlines(), 1):
        if re.search(pattern, s):
            return f"results/{rel}:{i}"
    return f"results/{rel}"


def value(task, finding, quantity, where, a, b, deciding=True, call=False):
    status = "same" if a == b else "CALL CHANGED" if call else "value moved"
    ROWS.append([task, finding, quantity, where, a, b, status, "yes" if deciding else "no"])


def grab(text, pattern):
    m = re.search(pattern, text, re.M)
    if not m:
        raise ValueError(f"no match for {pattern}")
    return " ".join(m.groups())


def both(task, finding, quantity, rel, read, pattern, at=None, deciding=True, call=False):
    a, b = (grab(read(t), pattern) for t in ("committed", "signs"))
    value(task, finding, quantity, line_of(rel, at or pattern), a, b, deciding, call)


PANEL = {667: "Main comparisons", 688: "Interior slopes"}  # section names read by t919_score


def table(text):
    return [[c.strip() for c in s.split("|")[1:-1]] for s in text.splitlines() if s.startswith("|")]


def records(text):
    return list(csv.DictReader(text.splitlines()))


def main():
    for task, finding, rel, name in [
            ("T641", "F721", "t641/t641.md", "t641"), ("T652", "F736", "t652/candidates.md", "t652_screen"),
            ("T652", "F736", "t652/t652.md", "t652_observe"), ("T663", "F744", "t663/tables.md", "t663"),
            ("T667", "F758", "t667/tables.md", "t667"), ("T687", "F768", "t687/tables.md", "t687"),
            ("T688", "F771", "t688/tables.md", "t688"), ("T704", "F786", "t704/tables.md", "t704"),
            ("T665", "F774", "t665/voynich.md", "t665_voynich"), ("T665", "F774", "t665/summary.md", "t665_summary"),
            ("T698", "F787", "t698/gate.md", "t698_freeze"), ("T698", "F787", "t698/tables.md", "t698_report")]:
        repro(task, finding, rel, log("committed", name))
    for task, finding, folder, names in [
            ("T665", "F774", "t665/gate", [f"{k}.{e}" for k in "F1 B2 B3 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13".split() for e in ("md", "json")]),
            ("T665", "F774", "t665/observed", [f"{k}.md" for k in "F1 H1 H3 H4 H5 H7 H11 H12 H13".split()]),
            ("T698", "F787", "t698/gate", [f"{k}.md" for k in "F1 H1 H3 H4 H5 H7 H11 H12 H13".split()]),
            ("T929", "F1018", "t929", "fixtures gate summary transitions changes totals causes call".split()),
            ("T931", "F1020", "t931", "gate letters changes witnesses call".split()),
            ("T938", "F1029", "t938", "counts.csv controls.csv gate.csv results.csv verdict.txt beside.csv medieval.sha256".split()),
            ("T953", "F1050", "t953", "natural.csv gates_IT2a-A.csv gates_IT2a-B.csv gates_ZL3b-A.csv gates_ZL3b-B.csv gates.csv lowo.csv scores.csv verdict.txt beside.csv".split()),
            ("T974", "F1072", "t974", [f"{p}_{r}-{s}.csv" for p in ("natural", "gates") for r in ("IT2a", "ZL3b") for s in "AB"] + "gates.csv scores.csv verdict.txt beside.csv".split()),
            ("T942", "F1038", "t942", ["medieval.csv"]),
            ("T694", "F785", "t694", "reference.md plant.txt trials.md gate.md tables.md matched.md".split())]:
        for n in names:
            n = n if "." in n else n + ".csv"
            repro(task, finding, f"{folder}/{n}", out("committed", f"{folder}/{n}") if folder != "t694"
                  else log("committed", {"reference.md": "t694_reference", "plant.txt": "t694_plant",
                                         "trials.md": "t694_gate", "gate.md": "t694_freeze",
                                         "tables.md": "t694_score", "matched.md": "t694_match"}[n]))
    repro("T694", "F785", "t694/comparison.md", log("committed", "t694_summary"))

    for n in ("tables.md", "permute.md", "observed.json", "permute.json"):
        repro("T716", "beside F787", f"t716/{n}", out("committed", f"t716/{n}"))

    L = lambda name: lambda t: log(t, name)
    O = lambda rel: lambda t: out(t, rel)
    both("T641", "F721", "witnesses failing the control gate (call: control-failed)", "t641/t641.md", L("t641"),
         r"Controls failed for (.*)\.$", call=True)
    for key in "L1 L3 L5 L6 L7".split():
        both("T641", "F721", f"{key} best low abs(z)", "t641/t641.md", L("t641"),
             rf"^\| {key} \| \d+ \| \d+ \| \d+ \| (\d+\.\d{{3}}) \|", rf"^\| {key} \| \d+ \| \d+ \| \d+ \| \d+\.")
        both("T641", "F721", f"{key} later lines kept", "t641/t641.md", L("t641"),
             rf"^\| {key} \|.*%.*\| (\d+) \|$", rf"^\| {key} \|.*%", deciding=False)
    both("T652", "F736", "admitted manuscripts", "t652/candidates.md", L("t652_screen"), r"^Admitted (.*)\.$")
    both("T652", "F736", "witnesses with both thresholds (call)", "t652/t652.md", L("t652_observe"),
         r"^(\w+\. \d+/\d+ witnesses passed)", call=True)
    both("T663", "F744", "texts failing the shuffle control", "t663/tables.md", L("t663"), r"failed for (\d+) texts")
    both("T663", "F744", "plant failures", "t663/tables.md", L("t663"), r"plants failed for (\d+)")
    both("T663", "F744", "observed D scored (call: control-failed)", "t663/tables.md", L("t663"),
         r"^(Stopped before observed D)", call=True)
    for key in ("H7", "H11", "H12"):
        both("T663", "F744", f"{key} shuffles passing of 20 (bar 18)", "t663/tables.md", L("t663"),
             rf"^\| {key} \| \d+ \| \d+ \| \d+\.\d+ \| [\d.]+ \| \S+ \| \S+ \| (\d+) \|")
    both("T667", "F758", "call", "t667/tables.md", L("t667"), r"^(Unusual|Ordinary|Between)\.$", call=True)
    for key in ("D4", "ZL3b-A", "ZL3b-B"):
        both("T667", "F758", f"{key} mean, low, high", "t667/tables.md", L("t667"),
             rf"^\| {key} \| Main \| \d+ \| (\S+) \| (\S+) \| (\S+) \|")
    both("T687", "F768", "D3 plants found of 20 (call: control-failed)", "t687/tables.md", L("t687"),
         r"^\| D3 \| 20 \| \S+ \| \S+ \| \S+ \| (\d+) \|", call=True)
    both("T688", "F771", "lowest manuscript", "t688/tables.md", L("t688"), r"^Lowest manuscript mean is (.*)\.$")
    for s in "AB":
        both("T688", "F771", f"ZL {s} call", "t688/tables.md", L("t688"), rf"^ZL {s} — (\w+)\.", call=True)
    both("T704", "F786", "exploratory label", "t704/tables.md", L("t704"), r"^Exploratory ZL label — (.*)\.$", call=True)
    both("T665", "F774", "call", "t665/summary.md", L("t665_summary"), r"^(.*scored manuscripts.*)$", call=True)
    g = {t: [json.loads(out(t, f"t665/gate/{k}.json")) for k in "F1 H1 H3 H4 H5 H7 H11 H12 H13".split()] for t in ("committed", "signs")}
    value("T665", "F774", "F1 H1 H3 H4 H5 H7 H11 H12 H13 powered pairs", "results/t665/plan.md",
          *(" ".join(str(x["powered"]) for x in g[t]) for t in ("committed", "signs")))
    value("T665", "F774", "F1 H1 H3 H4 H5 H7 H11 H12 H13 gate", "results/t665/plan.md",
          *(" ".join(str(x["passed"]) for x in g[t]) for t in ("committed", "signs")), call=True)
    both("T698", "F787", "call", "t698/tables.md", L("t698_report"), r"^\*\*(\w+)\*\* · (\d+) passing", call=True)
    for key in "F1 H1 H7 H11 H12 H13".split():
        both("T698", "F787", f"{key} powered pairs at 1.33x", "t698/gate.md", L("t698_freeze"),
             rf"^\| \[{key}\].*\| (\d+) \| (?:pass|set aside) \|", rf"^\| \[{key}\]")
    a, b = (sum(int(r[2]) for r in table(log(t, "t698_report").split("## Comparison")[1])[2:]) for t in ("committed", "signs"))
    value("T698", "F787", "observed pairs at O/E >= 1.33", line_of("t698/tables.md", "## Comparison"), a, b, False)
    both("T929", "F1018", "call", "t929/call.csv", O("t929/call.csv"), r"\n(\w+)", "refuted|supported", call=True)
    over = [" ".join(r["id"] for r in records(out(t, "t929/summary.csv")) if r["within_limit"] == "0") for t in ("committed", "signs")]
    value("T929", "F1018", "witnesses over 5 percent", "results/t929/summary.csv", *over)
    for key in "H2 H3 H5 H9 H11 H12".split():
        a, b = (next(r["share"] for r in records(out(t, "t929/summary.csv")) if r["id"] == key) for t in ("committed", "signs"))
        value("T929", "F1018", f"{key} moved share", line_of("t929/summary.csv", f"^{key},"), a, b)
    both("T931", "F1020", "witnesses, both, call", "t931/call.csv", O("t931/call.csv"), r"\n(\d+),(\d+),(\w+)", r"^\d", call=True)
    for name, col in (("later lines", "own_lines"), ("eligible rows", "own_eligible")):
        a, b = (sum(int(r[col]) for r in records(out(t, "t931/witnesses.csv"))) for t in ("committed", "signs"))
        value("T931", "F1020", name, "results/t931/witnesses.csv", a, b, False)
    both("T938", "F1029", "call", "t938/verdict.txt", O("t938/verdict.txt"), r"^(.*)$", ".", call=True)
    for row in ("natural", "noise5"):
        both("T938", "F1029", f"gate row {row}: texts,need,high,low,neither,result", "t938/gate.csv", O("t938/gate.csv"),
             rf"^{row},(.*)$", rf"^{row},")
    value("T953", "F1050", "call", "results/t953/verdict.txt:1",
          *(out(t, "t953/verdict.txt").splitlines()[0] for t in ("committed", "signs")), call=True)
    a, b = ([float(r["R"]) for r in records(out(t, "t953/natural.csv")) if r["used"] == "yes"] for t in ("committed", "signs"))
    value("T953", "F1050", "natural min, max", "results/t953/natural.csv", f"{min(a)} {max(a)}", f"{min(b)} {max(b)}")
    value("T974", "F1072", "call", "results/t974/verdict.txt:1",
          *(out(t, "t974/verdict.txt").splitlines()[0] for t in ("committed", "signs")), call=True)
    for r in records(out("committed", "t974/scores.csv")):
        s = next(x for x in records(out("signs", "t974/scores.csv")) if x["cell"] == r["cell"])
        value("T974", "F1072", f"{r['cell']} natural min, max, call", line_of("t974/scores.csv", f"^{r['cell']},"),
              *(f"{x['natural_min']} {x['natural_max']} {x['call']}" for x in (r, s)))
    for r, x in zip(records(out("committed", "t974/beside.csv")), records(out("signs", "t974/beside.csv"))):
        if r != x:
            value("T974", "F1072", f"beside, {r['part']}, {r['cell']}: natural max, label", "results/t974/beside.csv",
                  *(f"{y['natural_max']} {y['call_vs_this_range']}" for y in (r, x)), False)
    value("T694", "F785", "call", line_of("t694/tables.md", r"^\*\*"),
          *(grab(log(t, "t694_score"), r"^\*\*(.*)$").replace("**", "") for t in ("committed", "signs")), call=True)
    for key in ("H1", "H12"):
        both("T694", "F785", f"{key} matched-gate hits of 20", "t694/matched.md", L("t694_summary"),
             rf"^\| {key} \|(?:[^|]*\|){{5}} (\d+) \|", rf"^\| {key} \|")
    for key in ("P1", "H2"):
        both("T694", "F785", f"{key} O/E at 0, peak", "t694/tables.md", L("t694_score"),
             rf"^\| {key} \|(?:[^|]*\|){{4}} (\S+) \|(?:[^|]*\|){{4}} (\S+) \|", rf"^\| {key} \|")

    # T919 reads ordinary bounds from the T667 and T688 reports; re-apply its rule to its own intervals.
    cis = records(logged("t919/intervals.csv"))
    for level in ("page", "leaf"):
        got = []
        for t in ("committed", "signs"):
            panel = {}
            for n, size in ((667, 21), (688, 17)):
                rows = [r for r in table(log(t, f"t{n}").split("## " + PANEL[n])[1].split("\n## ")[0])[2:]
                        if "-" not in r[0]]
                data = sorted((float(r[3]), float(r[4]), r[0]) for r in rows)
                assert len(data) == size, (n, len(data))
                panel[n] = data
            floor, low, high = panel[667][0][0], panel[667][0][1], panel[667][-1][0]
            limit = panel[688][0][0]
            a = [(float(r["mean"]), float(r[f"{level}_high"])) for r in cis if r["task"] == "667"]
            end = ("unusual" if all(m < floor and h < low for m, h in a) else
                   "ordinary" if all(floor <= m <= high for m, _ in a) else "between")
            b = [(float(r[f"{level}_low"]), float(r[f"{level}_high"])) for r in cis if r["task"] == "688"]
            below = " ".join(f"{lo > 0}/{hi < 0}/{hi < limit}" for lo, hi in b)
            got.append(f"{end}; {below}")
        value("T919", "F1007", f"{level}: T667 call; T688 above 0/below 0/below floor", "results/t919/intervals.csv",
              *got, call=True)

    with (ROOT / "results/t1552/checks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("task finding quantity where committed signs_kept status deciding".split())
        w.writerows(ROWS)
    for r in ROWS:
        if r[6] not in ("pass", "same"):
            print(*r, sep=" | ")
    print(len(ROWS), "rows;", sum(r[6] == "FAIL" for r in ROWS), "reproduction failures")


if __name__ == "__main__":
    main()
