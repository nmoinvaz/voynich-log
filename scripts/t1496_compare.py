#!/usr/bin/env python3
"""T1496: compare the recount with every printed T864 value.
Usage: t1496_compare.py REPO RUNDIR    (writes beside RUNDIR)
"""
import ast
import copy
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import median

README = "results/t864/README.md"
PILOT = "results/t864/pilot_output.txt"
CURVES = "results/t864/curves.csv"
SUMMARY = "results/t864/summary.csv"
LEDGER = "findings.csv"
NUM = r"[-+]?\d*\.\d+"


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, where, item, reported, value, ok=None):
        """A number matches when the recount rounds to it at its printed digits."""
        if ok is None:
            digits = len(reported.split(".")[1]) if "." in reported else 0
            value_text = f"{value:.{digits}f}"
            ok = float(value_text) == float(reported)
        else:
            value_text = str(value)
        self.rows.append([where, item, reported, value_text, "pass" if ok else "FAIL"])

    def failed(self):
        return [r for r in self.rows if r[4] == "FAIL"]


def lines(repo, name):
    return (repo / name).read_text(encoding="utf-8").splitlines()


def order_text(orders, style):
    counts = sorted(Counter(orders).items())
    if len(counts) == 1 and style.endswith("in all"):
        return f"{counts[0][0]} in all"
    if len(orders) == 2:
        return ", ".join(map(str, orders))
    return ", ".join(f"{o} ({c})" for o, c in counts)


def per_text(repo, res, checks):
    seen = set()
    for row in csv.DictReader(lines(repo, CURVES)):
        kind = row["kind"]
        if kind not in ("voynich", "bible"):
            continue
        parts = [row["name"], row["size"], row["stream"]]
        key = "-".join(p for p in parts if p)
        line = 1 + next(i for i, text in enumerate(lines(repo, CURVES))
                        if text.startswith(",".join([row["idx"], kind, row["name"], row["size"],
                                                     row["stream"]]) + ","))
        where, mine = f"{CURVES}:{line}", res[key]
        seen.add(key)
        checks.add(where, f"{key} words", row["words"], mine["words"], mine["words"] == int(row["words"]))
        checks.add(where, f"{key} glyphs", row["glyphs"], mine["symbols"],
                   mine["symbols"] == int(row["glyphs"]))
        for n in range(7):
            checks.add(where, f"{key} h{n}", row[f"h{n}"], mine["h"][n])
        checks.add(where, f"{key} min order", row["min_order"], mine["min_order"],
                   mine["min_order"] == int(row["min_order"]))
        checks.add(where, f"{key} h2-h3", row["h2_minus_h3"], mine["h2_h3"])
    checks.add(CURVES, "texts recounted that curves.csv lists", str(len(res)), len(seen),
               seen == set(res))


def group(res, kind, size, stream):
    """Members of a printed group, with values cut to 4 decimals as curves.csv holds them."""
    out = []
    for key, r in res.items():
        parts = key.split("-")
        if kind == "voynich":
            ok = parts[0] in ("ZL3b", "IT2a") and parts[-1] == stream and size in ("", parts[1])
        else:
            ok = parts[0] not in ("ZL3b", "IT2a") and parts[2] == size and parts[-1] == stream
        if ok:
            out.append(r)
    return out


def stats(members, digits=4):
    cut = (lambda x: float(f"{x:.{digits}f}")) if digits else (lambda x: x)
    d = [cut(r["h2_h3"]) for r in members]
    meds = [median(cut(r["h"][n]) for r in members) for n in range(7)]
    return (min(d), median(d), max(d)), meds, [r["min_order"] for r in members]


def summary(repo, res, checks):
    for i, text in enumerate(lines(repo, SUMMARY), 1):
        row = text.split(",")
        if row[0] not in ("voynich", "bible"):
            continue
        members = group(res, row[0], row[1], row[2])
        trio, meds, orders = stats(members)
        where, tag = f"{SUMMARY}:{i}", f"{row[0]} {row[1]} {row[2]}"
        checks.add(where, f"{tag} texts", row[3], len(members), len(members) == int(row[3]))
        counts = " ".join(f"{o}:{c}" for o, c in sorted(Counter(orders).items()))
        checks.add(where, f"{tag} min order counts", row[4], counts, counts == row[4])
        for name, reported, value in zip(("min", "median", "max"), row[5:8], trio):
            checks.add(where, f"{tag} h2-h3 {name}", reported, value)
        for n in range(7):
            checks.add(where, f"{tag} median h{n}", row[8 + n], meds[n])


def readme(repo, res, checks):
    groups = {"Voynich A (ZL3b, IT2a)": ("voynich", "A"), "Voynich B (ZL3b, IT2a)": ("voynich", "B"),
              "Voynich (4 cells)": ("voynich", ""), "Bible A size": ("bible", "A"),
              "Bible B size": ("bible", "B")}
    stream = "space"
    for i, text in enumerate(lines(repo, README), 1):
        where = f"{README}:{i}"
        if text.startswith("## Without"):
            stream = "nospace"
        cells = [c.strip() for c in text.split("|")[1:-1]]
        if cells and cells[0] in groups:
            kind, size = groups[cells[0]]
            members = group(res, kind, size, stream)
            trio, meds, orders = stats(members)
            tag = f"{cells[0]} {stream}"
            if len(cells) == 11:
                checks.add(where, f"{tag} texts", cells[1], len(members), len(members) == int(cells[1]))
                for n in range(7):
                    checks.add(where, f"{tag} median h{n}", cells[2 + n], meds[n])
            got = order_text(orders, cells[-2])
            checks.add(where, f"{tag} min order", cells[-2], got, got == cells[-2])
            for name, reported, value in zip(("min", "median", "max"), cells[-1].split(" / "), trio):
                checks.add(where, f"{tag} h2-h3 {name}", reported, value)
        for cell, values in re.findall(r"(ZL3b-A|IT2a-A) ((?:\d\.\d+ ?){7})", text):
            for n, reported in enumerate(values.split()):
                checks.add(where, f"{cell} h{n} (checks table)", reported, res[f"{cell}-space"]["h"][n])


def pilot(repo, res, checks):
    bible = [res[k] for k in res if k.split("-")[2] == "A" and k.endswith("-space")
             and k.split("-")[0] not in ("ZL3b", "IT2a")]
    names = [k.split("-")[0] for k in res if k.split("-")[2] == "A" and k.endswith("-space")
             and k.split("-")[0] not in ("ZL3b", "IT2a")]
    h = [r["h"] for r in bible]
    sampled = {name: h[j] for j, name in list(enumerate(names))[::4]}
    for i, text in enumerate(lines(repo, PILOT), 1):
        where = f"{PILOT}:{i}"
        values = re.findall(NUM + r"|-?\d+\.(?!\d)", text)
        if text.startswith(("IT2a-A", "ZL3b-A")):
            cell = text.split()[0]
            for n, v in enumerate(values[-7:]):
                checks.add(where, f"{cell} h{n}", f"{float(v):.3f}", res[f"{cell}-space"]["h"][n])
        elif text.startswith("bible A median"):
            for n, v in enumerate(values[-7:]):
                checks.add(where, f"Bible A median h{n}", f"{float(v):.3f}", median(x[n] for x in h))
        elif text.startswith("drops median"):
            for n, v in enumerate(values[-6:]):
                checks.add(where, f"Bible A median drop {n + 1}", f"{float(v):.3f}",
                           median(x[n + 1] - x[n] for x in h))
        elif text.startswith("argmin counts"):
            got = Counter(r["min_order"] for r in bible)
            want = ast.literal_eval(re.search(r"\{.*?\}", text).group(0))
            checks.add(where, "Bible A argmin counts", str(want), dict(got), dict(got) == want)
            low, total = re.search(r"min order<=2: (\d+) of (\d+)", text).groups()
            mine = sum(r["min_order"] <= 2 for r in bible)
            checks.add(where, "Bible A stretches with min order <= 2", f"{low} of {total}",
                       f"{mine} of {len(bible)}", (mine, len(bible)) == (int(low), int(total)))
        elif text.startswith("h2-h3 min over bible"):
            inside = re.search(r"\[(.*?)\]", text).group(1).split()
            for n, (v, mine) in enumerate(zip(inside, sorted(r["h2_h3"] for r in bible))):
                checks.add(where, f"Bible A h2-h3 smallest #{n + 1}", v, mine)
        elif "[" in text:
            lang = text.split()[0]
            got = sampled[lang]
            for n, v in enumerate(values[-7:]):
                checks.add(where, f"{lang}-1-A h{n}", f"{float(v):.2f}", got[n])


def ledger(repo, res, checks):
    i, text = next((i, t) for i, t in enumerate(lines(repo, LEDGER), 1) if t.startswith("F955,"))
    where = f"{LEDGER}:{i}"
    m = re.search(r"h2 - h3 (\S+) ZL A, (\S+) IT2a A, (\S+) and (\S+) B\)", text)
    zl_a, it_a, *pair = m.groups()
    b_cells = sorted(("ZL3b-B", "IT2a-B"), key=lambda c: res[f"{c}-space"]["h2_h3"])
    named = [("ZL3b-A", zl_a), ("IT2a-A", it_a), *zip(b_cells, sorted(pair, key=float))]
    for cell, reported in named:
        checks.add(where, f"F955 {cell} h2-h3", reported, res[f"{cell}-space"]["h2_h3"])
    low, high = re.search(r"\(h2 - h3 (\+\S+) to (\+[\d.]*\d)\)", text).groups()
    bibles = [r for k, r in res.items() if k.split("-")[0] not in ("ZL3b", "IT2a")
              and k.endswith("-space")]
    checks.add(where, "F955 Bible h2-h3 lowest", low, min(r["h2_h3"] for r in bibles))
    checks.add(where, "F955 Bible h2-h3 highest", high, max(r["h2_h3"] for r in bibles))
    orders = sorted({r["min_order"] for r in bibles})
    checks.add(where, "F955 76 Bible stretches at order 3 or 4", "76 at 3 or 4",
               f"{len(bibles)} at {orders}", len(bibles) == 76 and set(orders) <= {3, 4})
    for key, r in res.items():
        if key.split("-")[0] in ("ZL3b", "IT2a"):
            checks.add(where, f"{key} bottoms at order 2", "2", r["min_order"], r["min_order"] == 2)


def run(repo, res):
    checks = Checks()
    for part in (per_text, summary, readme, pilot, ledger):
        part(repo, res, checks)
    return checks


def margins(res):
    """Closest any value comes to flipping a 4-decimal rounding or a minimizing order."""
    values = [x for r in res.values() for x in (*r["h"], r["h2_h3"])]
    edge = min(abs((x * 1e4) % 1 - .5) / 1e4 for x in values)
    gap = min(sorted(r["h"])[1] - min(r["h"]) for r in res.values())
    return edge, gap


def main():
    repo, rundir = Path(sys.argv[1]), Path(sys.argv[2])
    res = {}
    for name in ("voynich", "bible"):
        res.update(json.loads((rundir / f"{name}.json").read_text(encoding="utf-8")))
    checks = run(repo, res)
    with open(rundir.parent / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["where", "item", "reported", "recount", "result"])
        w.writerows(checks.rows)
    bad = copy.deepcopy(res)
    bad["ZL3b-A-space"]["h"][2] += .001
    caught = len(run(repo, bad).failed())
    by_file = Counter(r[0].split(":")[0] for r in checks.rows)
    edge, gap = margins(res)
    out = [f"checks {len(checks.rows)}, failed {len(checks.failed())}"]
    out += [f"  {k}: {n}, failed {sum(r[0].split(':')[0] == k for r in checks.failed())}"
            for k, n in by_file.items()]
    out += [f"negative control (ZL3b-A h2 + .001): {caught} failures",
            f"closest value to a 4-decimal rounding edge: {edge:.2e}",
            f"smallest gap between the two lowest h_n: {gap:.6f}"]
    (rundir.parent / "compare.txt").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(out))
    for r in checks.failed()[:40]:
        print(",".join(r))


if __name__ == "__main__":
    main()
