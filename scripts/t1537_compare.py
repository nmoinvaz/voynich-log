"""T1537: check the recount against T681's printed values and measure each unstated convention.

usage: t1537_compare.py DL_IVTFF RUNDIR
"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1537_recount as rc

ROOT = HERE.parent
N = rc.DRAWS
TOGGLES = (("split", "join"), ("unseen", "keep"), ("nextfirst", "any"), ("atstart", "no"),
           ("braces", "drop"), ("tilde", "join"), ("rng", "shared"))
DECIDING = ("ZL vs GC",)
DESCRIPTIVE = ("A", "B", "Earlier")


def rows_of(name):
    """(line number, cells) for every table row of a T681 file, under its heading."""
    heading = ""
    for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").split("\n"), 1):
        if line.startswith("## "):
            heading = line[3:]
        elif line.startswith("|") and not set(line) <= set("|-: "):
            yield heading, number, [c.strip() for c in line.strip().strip("|").split("|")]


def find(name, text):
    for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").split("\n"), 1):
        if text in line:
            return f"{name}:{number}"
    raise ValueError(f"{text!r} not in {name}")


def half(printed):
    return 0.5 * 10 ** -len(printed.partition(".")[2])


def share_tolerance(target, own, n_target, n_own, floor):
    """4 standard errors of the difference between two shares (hits, n)."""
    p, q = target, own
    if min(p, q) <= floor or max(p, q) >= 1:
        hits = round(p * (n_target + bool(floor))) - bool(floor)
        mine = round(q * (n_own + bool(floor))) - bool(floor)
        pooled = (hits + mine + 1) / (n_target + n_own + 2)
        p = q = pooled
    return 4 * math.sqrt(p * (1 - p) / n_target + q * (1 - q) / n_own)


def checks(result):
    out = []

    def add(name, deciding, where, target, mine, kind):
        if kind == "count":
            tolerance, ok = 0, int(target) == mine
        elif kind == "text":
            tolerance, ok = 0, target == mine
        elif kind == "digits":
            tolerance = half(target)
            ok = mine is not None and abs(float(target) - mine) <= tolerance + 1e-12
        else:
            tolerance = share_tolerance(float(target), mine, N, N, 1 / (N + 1)) + half(target)
            ok = abs(float(target) - mine) <= tolerance
        out.append([name, "yes" if deciding else "no", where, target, mine,
                    f"{tolerance:.6g}", "pass" if ok else "FAIL"])

    for _, number, c in rows_of("results/t681/plan.md"):
        if c[0] in ("A", "B"):
            mine = result["inventory"]["GC" if c[2] == "GC2a" else "IT"][c[0]]
            for key, target in zip(("lines", "paired", "readable", "same"),
                                   (c[1], c[3], c[4], c[5])):
                add(f"inventory {c[0]} {c[2]} {key}", c[2] == "GC2a",
                    f"results/t681/plan.md:{number}", target, mine[key], "count")

    classes = {"o": "o", "closer": "closer", "other": "other"}
    for heading, number, c in rows_of("results/t681/tables.md"):
        where = f"results/t681/tables.md:{number}"
        if heading == "Self comparison" and c[0] != "Reading":
            for key, target in zip(("gaps", "disagreements"), c[1:]):
                add(f"self {c[0]} {key}", True, where, target, result["self"][c[0]][key], "count")
        elif heading == "Exchanges and plants" and c[0] != "Trial":
            t = result["trials"][int(c[0]) - 1]
            add(f"trial {c[0]} null OR", False, where, c[1], t["odds"], "digits")
            add(f"trial {c[0]} p", False, where, c[2], t["p"], "draw")
            add(f"trial {c[0]} moves", False, where, c[3], t["moves"], "count")
            add(f"trial {c[0]} plant OR", False, where, c[4], t["plant_odds"], "digits")
            add(f"trial {c[0]} plant p", False, where, c[5], t["plant_p"], "draw")
        elif heading == "Comparison" and c[0] != "Base vs other":
            mine = result["comparisons"][c[0]]
            main = c[0] in DECIDING
            for key, target in zip(("lines", "variable", "target_d", "other_d", "other_gaps"),
                                   c[1:6]):
                add(f"{c[0]} {key}", main, where, target, mine[key], "count")
            add(f"{c[0]} OR", main or c[0] in DESCRIPTIVE, where, c[6], mine["odds"], "digits")
            add(f"{c[0]} p", main, where, c[7], mine["p"], "draw")
        elif heading == "Counts by left glyph" and c[0] != "Comparison":
            cells = result["comparisons"][c[0]]["cells"][classes[c[1]]]
            for key, target, mine in zip("abcd", c[2:], cells):
                add(f"{c[0]} {c[1]} cell {key}", False, where, target, mine, "count")

    primary = result["comparisons"]["ZL vs GC"]
    add("exact p", True, find("results/t681/tables.md", "by convolution"), "0.0479683",
        primary["exact_p"], "digits")
    readme = "results/t681/README.md"
    row = find("tasks.csv", "T681,2026")
    finding = find("findings.csv", "F766,T681")
    add("printed OR", True, finding, "1.48", primary["odds"], "digits")
    add("printed p", True, finding, "0.050", primary["p"], "draw")
    add("printed exact p", True, finding, "0.048", primary["exact_p"], "digits")
    add("printed variable lines", True, finding, "54", primary["variable"], "count")
    for label, printed in (("A", "1.70"), ("B", "0.50"), ("Earlier", "1.41")):
        add(f"printed {label} OR", True, finding, printed,
            result["comparisons"][label]["odds"], "digits")
    add("README OR", True, find(readme, "| ZL against GC"), "1.4844", primary["odds"], "digits")

    found, false = result["planted_found"], result["unplanted_false"]
    for name, target, mine, gate in (("planted calls", 20, found, found >= 18),
                                     ("unplanted p<.01", 0, false, false <= 1)):
        tolerance = share_tolerance(target / 20, mine / 20, 20, 20, 0) * 20 + 0.5
        ok = gate and abs(target - mine) <= tolerance
        out.append([name, "yes", find("results/t681/tables.md", "Detected 20/20"), target, mine,
                    f"{tolerance:.3g}", "pass" if ok else "FAIL"])
    add("self disagreements all zero", True, row, "0",
        sum(v["disagreements"] for v in result["self"].values()), "count")
    add("call", True, find("results/t681/tables.md", "Primary decision"), "undecided",
        primary["call"], "text")
    return out


def negative_control(result):
    broken = json.loads(json.dumps(result))
    broken["comparisons"]["ZL vs GC"]["odds"] += 0.0001
    broken["comparisons"]["ZL vs GC"]["p"] += 0.02
    broken["inventory"]["GC"]["A"]["same"] -= 1
    failed = {c[0] for c in checks(broken) if c[6] == "FAIL"}
    want = {"ZL vs GC OR", "ZL vs GC p", "inventory A GC2a same", "README OR"}
    if not want <= failed:
        raise ValueError(f"negative control missed {want - failed}")
    return sorted(failed)


def unstated(source):
    table = json.loads(rc.TABLE.read_text(encoding="utf-8"))["GC"]
    base = dict(rc.OPTS)
    out = []
    for name, value in (("judged", ""),) + TOGGLES:
        rc.OPTS.update(base)
        if value:
            rc.OPTS[name] = value
        rc.SHARED.seed(681)
        text = {k: rc.read(source / v, table if k == "GC" else None) for k, v in rc.FILES.items()}
        kept = rc.filtered(text["ZL"])
        inventory, pairs = rc.match(kept, text["GC"])
        primary = rc.rows(pairs)
        if value and name == "rng":
            first = rc.compare(primary)
            second = rc.compare(rc.rows(pairs, plain=True))
            out.append([name, value, "", "", "", "", "", "", "", "", "",
                        f"one stream: primary p {first['p']:.5f}; plain-only p {second['p']:.5f}"])
            continue
        c = rc.compare(primary)
        out.append([name, value, len(kept["A"]), len(kept["B"]), inventory["A"]["same"],
                    inventory["B"]["same"], c["lines"], c["variable"], f"{c['odds']:.4f}",
                    f"{c['p']:.5f}", c["call"], ""])
    rc.OPTS.update(base)
    return out


def write(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rc.low_priority()
    source, run = Path(sys.argv[1]), Path(sys.argv[2])
    result = json.loads((run / "results.json").read_text(encoding="utf-8"))
    table = checks(result)
    header = "check deciding target_at target recount tolerance verdict".split()
    write(run / "checks.csv", header, table)
    failed = [r for r in table if r[6] == "FAIL"]
    print(f"{len(table)} checks, {sum(r[1] == 'yes' for r in table)} deciding, "
          f"{len(failed)} failed")
    for r in failed:
        print(",".join(map(str, r)))
    print("negative control failed as planted:", ", ".join(negative_control(result)))
    toggles = unstated(source)
    write(run / "toggles.csv", "convention set_to kept_A kept_B same_A same_B lines variable "
          "OR p call note".split(), toggles)
    for r in toggles:
        print(",".join(map(str, r)))


if __name__ == "__main__":
    main()
