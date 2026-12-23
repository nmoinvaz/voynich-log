"""Compare every T754 value with the recount and write checks.csv."""
import argparse
import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"
COPIES, SHOWN = 20, ("ZL", "GC2a")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def targets():
    """(name, text of the number, deciding) from tables.md."""
    section, out = "", []
    for line in (ROOT / "t754/tables.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:]
        if not line.startswith(("| ZL ", "| GC2a ")):
            continue
        c = cells(line)
        if section.startswith("Pooled"):
            for name, v in zip(("as_read", "joined", "change", "se", "ratio", "shrink"), c[2:]):
                out.append((f"{c[0]}.P.{c[1]}.{name}", v))
        elif section == "By section":
            for name, v in zip(("as_read", "joined", "change", "se", "ratio"), c[3:]):
                out.append((f"{c[0]}.{c[1]}.{c[2]}.{name}", v))
        elif section.startswith("Same-glyph"):
            out += [(f"{c[0]}.oe.{c[1]}.original", c[2]), (f"{c[0]}.oe.{c[1]}.all", c[3])]
        elif section == "Inventory":
            for name, v in zip(("doubtful", "joined", "lines", "words", "pairs"), c[3:]):
                out.append((f"inventory.{c[0]}.{c[1]}.{c[2]}.{name}", v))
    return out


def gate_copies():
    """Per-copy changes T754 printed, by reading and half."""
    out, reading = {}, None
    for line in (ROOT / "t754/gate.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            reading = line[3:]
        if re.match(r"\| \d+ ", line):
            c = cells(line)
            out.setdefault(f"{reading}.random.mi_z", []).append(float(c[2]))
            out.setdefault(f"{reading}.random.same_z", []).append(float(c[5]))
    return out


def mean_sd(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def half_digit(text):
    return .5 * 10 ** -len(text.partition(".")[2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("own", type=Path)
    args = ap.parse_args()
    own = json.loads(args.own.read_text())
    runs, reps = own["runs"], len(own["runs"])
    value, spread = {}, {}
    for key in runs[0]:
        value[key], spread[key] = mean_sd([r[key] for r in runs])
    for r in SHOWN:
        for h in ("mi_z", "same_z"):
            key = f"{r}.P.{h}"
            sign = -1 if value[key + ".as_read"] > 0 else 1
            value[key + ".shrink"] = sign * value[key + ".ratio"]
            spread[key + ".shrink"] = spread[key + ".ratio"]

    rows = []

    def draw_row(name, shown, mine, se_own, se_target):
        t = float(shown)
        tol = 4 * math.sqrt(se_own ** 2 + se_target ** 2) + half_digit(shown)
        rows.append((name, shown, f"{mine:.4f}", f"{tol:.4f}", "yes", "pass" if abs(t - mine) <= tol else "FAIL"))

    def run_row(name, shown, key):
        se_own = spread[key] / math.sqrt(reps)
        draw_row(name, shown, value[key], se_own, se_own * math.sqrt(reps))

    for name, shown in targets():
        if name.startswith("inventory."):
            mine = own["inventory"][name[len("inventory."):]]
            rows.append((name, shown, mine, "0", "yes", "pass" if int(shown) == mine else "FAIL"))
        else:
            run_row(name, shown, name)

    for name, shown, key in (
            ("F850.ZL.mi_z.as_read", "67.8", "ZL.P.mi_z.as_read"), ("F850.ZL.mi_z.joined", "53.6", "ZL.P.mi_z.joined"),
            ("F850.ZL.mi_z.ratio", "-0.77", "ZL.P.mi_z.ratio"), ("F850.ZL.same_z.as_read", "-6.77", "ZL.P.same_z.as_read"),
            ("F850.ZL.same_z.joined", "-4.23", "ZL.P.same_z.joined"), ("F850.ZL.same_z.ratio", "1.78", "ZL.P.same_z.ratio"),
            ("F850.GC2a.mi_z.ratio", "-1.26", "GC2a.P.mi_z.ratio"), ("F850.GC2a.same_z.ratio", "1.74", "GC2a.P.same_z.ratio")):
        run_row(name, shown, key)

    printed, random = gate_copies(), {}
    for key, series in own["copies"].items():
        reading, _, half = key.split(".")
        m, sd = mean_sd(series)
        base = f"{reading}.P.{half}.as_read"
        random[reading, half] = (m - value[base], sd / math.sqrt(COPIES), mean_sd(printed[key])[1] / math.sqrt(COPIES))
    for reading, half, shown in (("ZL", "mi_z", "-9.51"), ("ZL", "same_z", "1.06"), ("GC2a", "mi_z", "-11.87")):
        draw_row(f"F850.random.{reading}.{half}", shown, *random[reading, half])
    for reading, half, shown in (("ZL", "mi_z", "0.67"), ("ZL", "same_z", "0.42"),
                                 ("GC2a", "mi_z", "0.55"), ("GC2a", "same_z", "0.45")):
        r, se_r, se_rt = random[reading, half]
        key = f"{reading}.P.{half}.change"
        c, sd = value[key], spread[key]
        ratio = r / c
        se_own = abs(ratio) * math.hypot(se_r / r, sd / math.sqrt(reps) / c)
        se_target = abs(ratio) * math.hypot(se_rt / r, sd / c)
        draw_row(f"F850.caveat.random_share.{reading}.{half}", shown, ratio, se_own, se_target)

    def call(v):
        cells_ = [(v[f"{r}.P.{h}.change"], v[f"{r}.P.{h}.se"], v[f"{r}.P.{h}.shrink"])
                  for h in ("mi_z", "same_z") for r in SHOWN]
        if all(abs(c) <= s for c, s, _ in cells_):
            return "writing"
        if any(all(cells_[2 * i + k][2] > 2 for k in (0, 1)) for i in (0, 1)):
            return "readers' choice"
        return "mixed"

    mine = call(value)
    rows.append(("call", "mixed", mine, "0", "yes", "pass" if mine == "mixed" else "FAIL"))
    per_run = []
    for run in runs:
        v = dict(run)
        for r in SHOWN:
            for h in ("mi_z", "same_z"):
                v[f"{r}.P.{h}.shrink"] = (-1 if v[f"{r}.P.{h}.as_read"] > 0 else 1) * v[f"{r}.P.{h}.ratio"]
        per_run.append(call(v))
    with (ROOT / "t1347/checks.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "T754", "recount", "tolerance", "deciding", "pass"))
        w.writerows(rows)
    failed = [r for r in rows if r[-1] != "pass"]
    print(f"{len(rows)} checks, {len(failed)} fail")
    for r in failed:
        print(*r)
    print("call", mine, "per run", {c: per_run.count(c) for c in set(per_run)})


if __name__ == "__main__":
    main()
