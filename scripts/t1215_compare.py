"""T1215. Compare results/t1215/replay with results/t742 and with F837's numbers. Usage: t1215_compare.py; exits 1 on any mismatch."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t742", ROOT / "results/t1215/replay"
HOST = re.compile(r"(seeds 742  ·  )[^<]*")
BYTES = ("controls.json", "pre.json", "score.json", "t742.md", "pre.log", "score.log", "report.log")


def numbers(x):
    if isinstance(x, dict):
        return sum(numbers(v) for v in x.values())
    if isinstance(x, list):
        return sum(numbers(v) for v in x)
    return int(isinstance(x, (int, float)) and not isinstance(x, bool))


def main():
    bad = []

    def row(cells, ok):
        print("| " + " | ".join(map(str, cells)) + f" | {'yes' if ok else 'NO'} |")
        if not ok:
            bad.append(cells[0])

    print("| File | T742 sha256 (first 12) | Replay sha256 (first 12) | Numbers in JSON | Same |\n|---|---|---|---:|---|")
    for f in BYTES:
        a, b = (OLD / f).read_bytes(), (NEW / f).read_bytes()
        n = numbers(json.loads(a)) if f.endswith(".json") else "-"
        row((f, hashlib.sha256(a).hexdigest()[:12], hashlib.sha256(b).hexdigest()[:12], n), a == b)
    a, b = ((d / "t742.svg").read_text() for d in (OLD, NEW))
    ma, mb = (HOST.sub(r"\1HOST", s) for s in (a, b))
    row(("t742.svg, host masked", *(hashlib.sha256(s.encode()).hexdigest()[:12] for s in (ma, mb)), "-"), ma == mb)
    a, b = ((d / "freeze.txt").read_text().splitlines()[1:] for d in (OLD, NEW))
    row(("freeze.txt, 4 hash lines", *(hashlib.sha256("\n".join(s).encode()).hexdigest()[:12] for s in (a, b)), "-"), len(a) == 4 and a == b)

    pre, sc, ctl = (json.loads((NEW / f"{n}.json").read_text()) for n in ("pre", "score", "controls"))
    r = sc["readings"]
    mc = pre["map_check"]
    pb = pre["partb"]
    finding = next(x for x in csv.reader(open(ROOT / "findings.csv", encoding="utf-8")) if x[0] == "F837")
    text = " ".join(finding)

    checks = []
    for name in ("FG2a", "CD2a"):
        s = r[name]
        checks += [(f"{name} seven-pair total", {"FG2a": "636", "CD2a": "427"}[name], str(s["total"])),
                   (f"{name} expected", {"FG2a": "367.4", "CD2a": "243.8"}[name], f"{s['expected']:.1f}"),
                   (f"{name} O/E", {"FG2a": "1.73", "CD2a": "1.75"}[name], f"{s['oe']:.2f}"),
                   (f"{name} interval", {"FG2a": "1.64-1.82", "CD2a": "1.63-1.86"}[name], f"{s['lo']:.2f}-{s['hi']:.2f}"),
                   (f"{name} p", ".0001", f"{s['p']:.4f}"[1:]),
                   (f"{name} map-check share", {"FG2a": ".990", "CD2a": ".973"}[name], f"{mc[name]['share8']:.3f}"[1:]),
                   (f"{name} gate detections of 20", "20", str(pre["gates"][name]["detected"]))]
    checks += [("FG2a agreeing lines", "2,338", f"{mc['FG2a']['agree8']:,}"), ("FG2a aligned lines", "2,362", f"{mc['FG2a']['aligned']:,}")]
    checks += [(f"{n} O/E (reference)", v, f"{r[n]['oe']:.2f}") for n, v in (("ZL3b", "1.70"), ("IT2a", "1.73"), ("GC2a", "1.72"))]
    checks += [("CD2a gaps on a ZL-gap line", "258", str(pb["at_line"])), ("CD2a gaps", "260", str(pb["cd_gaps"])),
               ("share of them", ".992", f"{pb['share_line']:.3f}"[1:]), ("ZL3b total (control 1)", "647", str(ctl["c1"]["total"])),
               ("IT2a total (control 2)", "648", str(ctl["c2"]["total"]))]

    print("\n| F837 number | F837 | Replay | Same |\n|---|---:|---:|---|")
    for label, want, got in checks:
        if want not in text:
            sys.exit(f"{label}: {want} is not in F837's row")
        row((label, want, got), want == got)
    low = min(o / e for s in r.values() for o, e in zip(s["counts"], s["exp_by_pair"]))
    row(("lowest O/E of any pair in any reading", "above 1.3", f"{low:.3f}"), low > 1.3)
    row(("ZL3b rows equal T343's", "equal", "equal" if ctl["c1"]["same_rows"] else "differ"), ctl["c1"]["same_rows"])
    row(("T721 post-stem total and expectation", "reproduced", f"{ctl['c4']['total']}, {ctl['c4']['expected']:.2f}"), ctl["c4"]["passed"])

    print(f"\nmismatches: {len(bad)} {bad if bad else ''}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
