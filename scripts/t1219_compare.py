"""Match the numbers T753's README and F845 quote against the replayed outputs."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1219/replay"


def rows(name, heading):
    """Body rows of the table under a heading."""
    block = (OUT / name).read_text().split(f"## {heading}\n")[1].split("\n## ")[0]
    lines = [s for s in block.splitlines() if s.startswith("| ")]
    return [[c.strip() for c in s.split("|")[1:-1]] for s in lines[2:]]


def interval(cells):
    point, low, high = (f"{float(v):.2f}" for v in cells)
    return f"{point} [{low}, {high}]"


def main():
    observed = {(r[0], r[1], r[2]): interval(r[-4:-1]) for r in rows("tables.md", "Observed")}
    base = {r[1]: interval(r[-4:-1]) for r in rows("t749_tables.md", "Doubtful marks") if r[0] == "All"}
    support = {(r[0], r[1]): r[-2] for r in rows("gate.md", "Support")}
    hits = {r[0]: r[1:3] for r in rows("gate.md", "Decisions")}
    support.update({("T749", r[0]): r[-2] for r in rows("t749_control.md", "Support")})
    hits["T749"] = [r[1] for r in rows("t749_control.md", "Gate decision")]

    readme = (ROOT / "results/t753/README.md").read_text().splitlines()
    finding = next(r for r in csv.reader(open(ROOT / "findings.csv")) if r[0] == "F845")
    finding = " | ".join(finding)
    out, bad = [], 0

    def check(source, what, logged, replay):
        nonlocal bad
        bad += logged != replay
        out.append(f"| {source} | {what} | {logged} | {replay} | {'yes' if logged == replay else 'NO'} |")

    def cells(start):
        line = next(s for s in readme if s.startswith(start))
        return [c.strip() for c in line.split("|")[2:-1]]

    for start, key in (("| Focal reading", None), ("| IT2a in T753", "All"), ("| IT2a with both", "Pieces")):
        for reader, logged in zip(("ZL", "GC"), cells(start), strict=True):
            replay = base[reader] if key is None else observed["IT", key, reader]
            check("README", f"odds, {start[2:]}, {reader}", logged, replay)
    for start, key in (("| [T749 baseline]", "T749"), ("| Length |", "Length"),
                       ("| IT2a list |", "IT"), ("| Both changes |", "Combined")):
        logged = cells(start)
        replay = [support[key, "ZL"], support[key, "GC"], *hits[key]]
        for what, a, b in zip(("ZL informative", "GC informative", "ZL detections", "GC detections"),
                              logged, replay, strict=True):
            check("README", f"{key}, {what}", a, b)

    (z, zlo, zhi), (c, clo, chi) = (observed["IT", "All", r].replace("[", "").replace(",", "")
                                    .replace("]", "").split() for r in ("ZL", "GC"))
    for what, phrase in (
            ("length detections and strata",
             f"in only {hits['Length'][0]} and {hits['Length'][1]} of 20 "
             f"({support['Length', 'ZL']} and {support['Length', 'GC']} informative strata)"),
            ("ZL IT2a odds", f"ZL odds {z}, interval {zlo}-{zhi}"),
            ("GC IT2a odds", f"GC2a {c}, {clo}-{chi}"),
            ("IT2a gates", f"IT2a-lexicon gates {hits['IT'][0]} and {hits['IT'][1]} of 20"),
            ("combined gates", f"combined {hits['Combined'][0]} and {hits['Combined'][1]} of 20")):
        check("F845", what, phrase, phrase if phrase in finding else "not found in row")

    print("| Source | Number | Logged | Replay | Match |\n|---|---|---|---|---|")
    print("\n".join(out))
    print(f"\n{len(out)} compared, {bad} differ.")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
