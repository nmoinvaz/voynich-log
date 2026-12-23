"""T1561: compare T520's logged values with the recount. Args: outdir."""
import ast
import csv
import json
import math
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
N = 20
CELL = re.compile(r"(\w+) <\.01 (\d+)/20 <\.05 (\d+)/20 med ([\d.]+)")


def count_tol(a, b):
    pa, pb = a / N, b / N
    if a in (0, N) or b in (0, N):
        pbar = (a + b + 1) / (2 * N + 2)
        sa = sb = math.sqrt(pbar * (1 - pbar) / N)
    else:
        sa, sb = math.sqrt(pa * (1 - pa) / N), math.sqrt(pb * (1 - pb) / N)
    return N * 4 * math.hypot(sa, sb) + 0.5


def boot_se(p):
    rng = random.Random("t1561:boot")
    return statistics.stdev(sorted(rng.choices(p, k=len(p)))[len(p) // 2] for _ in range(2000))


def main():
    outdir = Path(sys.argv[1])
    runs = {n: json.loads((outdir / f"counts_{n}.json").read_text())
            for n in ("code_own", "code_same", "plan", "oldbrace")}
    target = ROOT / "results/t520"
    saved = {"v2": json.loads((target / "control.json").read_text()),
             "v1": json.loads((target / "control_v1.json").read_text())}
    rows = []

    def add(name, t, values, tol, ok, deciding, source):
        rows.append([name, t, *values, tol, "yes" if ok else "no", "yes" if deciding else "no",
                     source])

    def exact(name, t, get, deciding, source):
        values = [get(runs[n]) for n in runs]
        add(name, t, values, "exact", values[0] == t, deciding, source)

    def count(name, t, kind, f, fam, key, deciding, source):
        values = [runs[n]["control"][kind][f][fam][key] for n in runs]
        tol = count_tol(t, values[0])
        add(name, t, values, f"{tol:.2f}", abs(values[0] - t) <= tol, deciding, source)

    exact("pages", 32, lambda r: r["anchors"]["pages"], True, "results/t520/control_v2.log:1")
    exact("lines", 377, lambda r: r["anchors"]["lines"], True, "results/t520/control_v2.log:1")
    exact("final classes", "g l m n r s y", lambda r: " ".join(r["classes"]), True,
          "results/t520/control_v2.log:1")

    for log, version in (("control_v2.log", "v2"), ("control_v1.log", "v1")):
        for number, line in enumerate((target / log).read_text().splitlines(), 1):
            m = re.match(r"control (\w+) f=([\d.]+): (.*)", line)
            if not m:
                continue
            kind, f, body = m.groups()
            run_kind = "finalv1" if version == "v1" and kind == "final" else kind
            source = f"results/t520/{log}:{number}"
            for cell in body.split(" | "):
                fam, p01, p05, median = CELL.match(cell).groups()
                if version == "v1" and fam not in runs["code_own"]["control"][run_kind][f]:
                    continue
                v2 = version == "v2"
                oa = fam == "oa" and kind == "oa"
                deciding = v2 and (
                    (oa and f in ("0.00", "0.05", "0.10", "0.20"))
                    or (fam in ("raw", "aonly", "slot") and f in ("0.00", "0.05"))
                    or (kind in ("erun", "final") and f == "0.00"))
                tag = f"{version} {kind} {fam} f={f}"
                count(tag + " <.01", int(p01), run_kind, f, fam, "p01", deciding, source)
                count(tag + " <.05", int(p05), run_kind, f, fam, "p05", deciding and oa and
                      f == "0.00", source)
                values = [runs[n]["control"][run_kind][f][fam]["median_p"] for n in runs]
                index = [r["f"] for r in saved[version][kind]["rows"]].index(float(f))
                theirs = boot_se(saved[version][kind]["rows"][index][fam]["p"])
                own = boot_se(runs["code_own"]["control"][run_kind][f][fam]["p"])
                tol = 4 * math.hypot(theirs, own) + 0.00005
                add(tag + " median p", median, [f"{v:.4f}" for v in values], f"{tol:.4f}",
                    abs(values[0] - float(median)) <= tol, False, source)

    for number, line in enumerate((target / "power.log").read_text().splitlines(), 1):
        m = re.match(r"power f=([\d.]+) (\{.*\})", line)
        for fam, k in ast.literal_eval(m[2]).items():
            count(f"power {fam} f={m[1]} <.01", k, "oa", m[1], fam, "p01",
                  fam == "oa" and m[1] == "0.09", f"results/t520/power.log:{number}")

    spread = (target / "spread.log").read_text().splitlines()

    def printed(name, pattern, key, deciding=False):
        for number, line in enumerate(spread, 1):
            m = re.search(pattern, line)
            if m:
                text = m[1]
                digits = len(text.split(".")[1])
                values = [f"{r['spread'][key]:.{digits}f}" if key in r["spread"] else ""
                          for r in runs.values()]
                add(name, text, values, "last digit", abs(float(values[0]) - float(text)) < 1e-12 if digits > 12
                    else values[0] == f"{float(text):.{digits}f}",
                    deciding, f"results/t520/spread.log:{number}")
                return
        raise SystemExit("missing " + pattern)

    contexts = {"raw": "raw", "pos": "pos", "prev": "prev", "prev,next": "prev,next",
                "prev,next,pos": "full"}
    for g in "oae":
        for theirs, ours in contexts.items():
            printed(f"spread {g} {theirs}", rf"^{g} {theirs} sd resid ([\d.]+)", f"{g}-glyph {ours}",
                    g == "a" and theirs in ("prev,next", "prev,next,pos"))
    printed("o mean", r"^o mean ([\d.]+)", "o mean")
    printed("a mean", r"^a mean ([\d.]+)", "a mean")
    printed("ratio mean", r"^ratio a/\(o\+a\) mean ([\d.]+)", "ratio mean")
    printed("ratio sd", r"^ratio a/\(o\+a\) mean [\d.]+ sd ([\d.]+)", "ratio sd")
    printed("binomial sd o", r"^binom sd o ([\d.]+)", "binom sd o")
    printed("binomial sd ratio", r"^binom sd ratio ([\d.]+)", "binom sd ratio")

    key = "a leave-page-out with backoff"
    values = [f"{r['spread'].get(key, r['spread']['a leave-page-out full cell']):.3f}"
              for r in runs.values()]
    add("F594 a sd against the estimator as run", ".006", values, "last digit",
        values[0] == "0.006", False, "findings.csv:595")

    def gate(name, t, get, source):
        values = [get(r["control"]) for r in runs.values()]
        add(name, t, values, "outcome", values[0] == t, True, source)

    for name, kind, fam in (("oa", "oa", "oa"), ("aonly", "oa", "aonly"), ("slot", "oa", "slot"),
                            ("erun", "erun", "erun"), ("final", "final", "final")):
        gate(f"gate {name} positive at .05", "fail",
             lambda c: "pass" if c[kind]["0.05"][fam]["p01"] >= 16 else "fail",
             "results/t520/control_v2.log")
    gate("gate oa negative", "pass",
         lambda c: "pass" if c["oa"]["0.00"]["oa"]["p01"] <= 1
         and c["oa"]["0.00"]["oa"]["p05"] <= 2 else "fail", "results/t520/control_v2.log")
    gate("call", "control-failed",
         lambda c: "control-failed" if c["oa"]["0.05"]["oa"]["p01"] < 16 else "score",
         "findings.csv:595")

    with open(outdir / "checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T520", "recount", "same_plant_seeds", "plan_loader",
                         "old_brace_loader", "tolerance", "pass", "deciding", "source"])
        writer.writerows(rows)
    deciding = [r for r in rows if r[8] == "yes"]
    print("rows", len(rows), "pass", sum(r[7] == "yes" for r in rows))
    print("deciding", len(deciding), "pass", sum(r[7] == "yes" for r in deciding))
    for r in rows:
        if r[7] == "no":
            print("FAIL", "deciding" if r[8] == "yes" else "other", r[0], r[1], r[2:6], r[6], r[9])
    exact_same = [r for r in rows if r[6] != "exact" and r[0].endswith(("<.01", "<.05"))]
    print("same-seed counts equal", sum(str(r[1]) == str(r[3]) for r in exact_same), "of",
          len(exact_same), "largest gap",
          max(abs(int(r[1]) - int(r[3])) for r in exact_same))


main()
