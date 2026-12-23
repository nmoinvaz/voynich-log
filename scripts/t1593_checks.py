"""Compare T450's numbers with the recount. usage: t1593_checks.py OUTDIR (run from the worktree root)"""
import csv
import json
import math
import re
import sys

LABELS = {"Edge MI excess": "edge", "R (edge / within-word)": "R",
          "Line reset (across / within)": "reset", "Word-pair MI excess": "wordmi",
          "Near-repeat excess": "near", "Types with a one-edit neighbor": "oneedit",
          "Halves MI / entropy": "halves", "Vocabulary drift (rho, p)": "drift",
          "Types per 10k tokens": "types", "End lock MF": "MF", "Word-length CV (signs)": "CV",
          "Last-sign share R_last": "Rlast"}
VARIANTS = ["TableSeq", "TableCol", "TableRand", "FigRot", "FigRand"]

out = sys.argv[1].rstrip("/")
R = json.load(open(out + "/recount.json"))
V = {x: R["layout"][x]["values"] for x in "AB"}
MISS = {x: {n: len(m) for n, m in R["layout"][x]["missed"].items()} for x in "AB"}
SEEDS = {}
for line in open(out + "/drift_seeds.tsv"):
    mode, x, name, rho, p = line.rstrip("\n").split("\t")
    if mode != "average":
        SEEDS.setdefault((x, name), []).append((float(rho), float(p)))
ROWS = []
GATED = ["Voynich", "Bible plain", "Timm"]


def row(name, logged, mine, tolerance, ok, decides="yes"):
    ROWS.append([name, logged, mine, tolerance, "yes" if ok else "no", decides])


def exact(name, logged, mine, decides="yes"):
    row(name, logged, mine, "exact", logged == mine, decides)


def rounded(name, logged, mine, decides="yes"):
    """logged is the printed text; a trailing % means a share."""
    text = logged.replace(",", "").replace("+", "").replace("%", "")
    scale = 100 if "%" in logged else 1
    half = 0.5 * 10 ** -len(text.partition(".")[2])
    ok = abs(mine * scale - float(text)) <= half + 1e-9
    row(name, logged, f"{mine * scale:.6f}", f"half last digit {half:g}", ok, decides)


def spread(name, x, text, logged, half, decides):
    values = [s[0] for s in SEEDS[(x, text)]]
    low, high = min(values), max(values)
    width = high - low
    ok = low - max(width, half) <= logged <= high + max(width, half)
    row(name, repr(logged), f"{low:.7f}..{high:.7f}", "hash-seed spread", ok, decides)


def p_spread(name, x, text, logged, half, decides):
    values = [s[1] for s in SEEDS[(x, text)]]
    low, high = min(values), max(values)
    width = high - low
    ok = low - max(width, half) - 1e-12 <= logged <= high + max(width, half) + 1e-12
    row(name, repr(logged), f"{low:.6f}..{high:.6f}", "hash-seed spread", ok, decides)


def deciding():
    for x, low, high in (("A", 9, 11), ("B", 9, 10)):
        counts = [MISS[x][v] for v in VARIANTS]
        exact(f"F546 fewest missed by a variant {x}", low, min(counts))
        exact(f"F546 most missed by a variant {x}", high, max(counts))
        exact(f"F546 no variant under plain Latin {x}", True, min(counts) >= MISS[x]["Bible plain"])
        exact(f"F546 every variant over Timm {x}", True, min(counts) > MISS[x]["Timm"])
    table = {"A": [7, 9, 11, 11, 10, 9, 10], "B": [4, 8, 10, 10, 9, 10, 10]}
    for x, logged in table.items():
        for name, value in zip(["Timm", "Bible plain"] + VARIANTS, logged):
            exact(f"miss count {x} {name}", value, MISS[x][name])
    for x, edge, target in (("A", "+0.29", "+0.12"), ("B", "+0.34", "+0.23")):
        rounded(f"F546 edge MI TableSeq {x}", edge, V[x]["TableSeq"]["edge"])
        rounded(f"F546 edge MI Voynich {x}", target, V[x]["Voynich"]["edge"])
    rounded("F546 end lock TableSeq A", "0.36", V["A"]["TableSeq"]["MF"])
    rounded("F546 end lock Voynich A", "0.78", V["A"]["Voynich"]["MF"])
    for x in "AB":
        for v in VARIANTS:
            exact(f"F546 word-length CV {x} {v}", 0.0, V[x][v]["CV"])
        for k in ("wordmi", "near"):
            mine = min(V[x][v][k] / V[x]["Voynich"][k] for v in ("TableSeq", "TableCol", "FigRot"))
            row(f"F546 {k} many times too high {x} (cycling and column texts)", "> 3 times",
                f"{mine:.1f} times or more", "over 3", mine > 3)
    facts = R["control1"]
    exact("F546 distinct table cells", 816, facts["distinct"])
    exact("F546 types per 10k TableSeq A", 816, int(V["A"]["TableSeq"]["types"]))
    exact("F546 types per 10k FigRot A", 84, int(V["A"]["FigRot"]["types"]))
    exact("F546 types per 10k Voynich A", 2966, int(V["A"]["Voynich"]["types"]))
    exact("F546 types per 10k Voynich B", 2307, int(V["B"]["Voynich"]["types"]))
    cameras = facts["cameras"].split()
    exact("F546 columns assumed from column bcd", 83, facts["columns"] - (len(cameras) == 20))
    decision = R["decision"]
    exact("control 1 table reproduction passes", True, decision["control1"])
    exact("control 2 fails at 1e-9", False, decision["control2_as_written"])
    for x in "AB":
        kinds = sorted({d["trait"] for d in R["layout"][x]["gate2_differences"]})
        exact(f"control 2 differs on drift only {x}", "drift", " ".join(kinds))
        for name in GATED:
            old = STORED[x][name]["drift"][0]
            gaps = [abs(s[0] - old) for s in SEEDS[(x, name)]]
            row(f"control 2 drift gap {x} {name}", "over 1e-9, under 1e-3",
                f"{min(gaps):.2e}..{max(gaps):.2e}", "over 1e-9 and under 1e-3",
                1e-9 < min(gaps) and max(gaps) < 1e-3)
    largest = max(abs(json.load(open(f"results/t450/res_{x}.json"))[n]["drift"][0]
                      - STORED[x][n]["drift"][0]) for x in "AB" for n in GATED)
    per_seed = [max(abs(SEEDS[(x, n)][i][0] - STORED[x][n]["drift"][0])
                    for x in "AB" for n in GATED) for i in range(5)]
    width = max(per_seed) - min(per_seed)
    row("findings.csv:547 F546 drift gap to T448 about 3e-5 (T450's largest)", f"{largest:.2e}",
        f"{min(per_seed):.2e}..{max(per_seed):.2e}", "hash-seed spread",
        min(per_seed) - width <= largest <= max(per_seed) + width)
    exact("call as written", "control-failed", decision["call"])
    exact("call with drift relaxed to 1e-3", "refuted", decision["call_relaxed"])


def drift_line(x, name):
    lines = open(f"results/t450/res_{x}.json").read().split("\n")
    start = next(i for i, line in enumerate(lines) if line.strip().startswith(f'"{name}":'))
    return next(i for i in range(start, len(lines)) if '"drift"' in lines[i]) + 2


def logged_cells():
    for x in "AB":
        logged = json.load(open(f"results/t450/res_{x}.json"))
        for name, traits in logged.items():
            for k, value in traits.items():
                label = f"res_{x} {name} {k}"
                if k == "drift":
                    spread(f"res_{x}.json:{drift_line(x, name)} {name} drift rho", x, name, value[0], 0, "no")
                    p_spread(label + " p", x, name, value[1], 0, "no")
                    continue
                mine = V[x][name][k]
                both_nan = math.isnan(value) and math.isnan(mine)
                row(label, repr(value), repr(mine), "1e-9",
                    both_nan or abs(mine - value) <= 1e-9, "no")


def printed_cells():
    x, columns = None, []
    for number, line in enumerate(open("results/t450/t450.md", encoding="utf-8"), 1):
        head = re.match(r"### Layout (\w)", line)
        if head:
            x = head[1]
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Trait":
            columns = cells[1:]
        if x is None or cells[0] not in LABELS or line.startswith("### Decision"):
            continue
        k = LABELS[cells[0]]
        for name, cell in zip(columns, cells[1:]):
            text, _, mark = cell.partition(" ") if k != "drift" else (cell.rstrip(" ✓✗"), "", cell[-1:])
            label = f"t450.md:{number} {x} {name} {k}"
            mine = V[x][name][k]
            if k == "drift":
                rho, p = re.match(r"(\S+), p (\S+)", text).groups()
                spread(label + " rho", x, name, float(rho), 0.005, "no")
                p_spread(label + " p", x, name, float(p), 0.0005, "no")
            elif "nan" in text:
                exact(label, "nan", "nan" if math.isnan(mine) else repr(mine), "no")
            elif k == "types":
                rounded(label, text, mine, "no")
            else:
                rounded(label, text, mine, "no")
            if name != "Voynich":
                exact(label + " mark", "✗" if "✗" in mark else "✓",
                      "✗" if k in R["layout"][x]["missed"][name] else "✓", "no")


def prose():
    """Numbers in REPORT.md and F546 outside the deciding set."""
    steady = ["TableSeq", "TableCol", "FigRot"]
    for k, low, high in (("near", 273, 655), ("wordmi", 1.7, 5.1)):
        values = [V[x][v][k] * (100 if k == "near" else 1) for x in "AB" for v in steady]
        row(f"results/t450/REPORT.md:38 {k} range", f"{low} to {high}", f"{min(values):.1f} to {max(values):.1f}",
            "half last digit", abs(min(values) - low) <= (0.5 if k == "near" else 0.05)
            and abs(max(values) - high) <= (0.5 if k == "near" else 0.05), "no")
    values = sorted({int(V[x][v]["types"]) for x in "AB" for v in VARIANTS})
    exact("results/t450/REPORT.md:36 and findings.csv:547 types per 10k are 816 or 84", "84 816",
          " ".join(map(str, values)), "no")
    everyone = sorted({k for k in LABELS.values()
                       if all(k not in R["layout"][x]["missed"][v] for x in "AB" for v in VARIANTS)})
    exact("REPORT.md:39 only one-edit is matched by all", "oneedit", " ".join(everyone), "no")
    for x, value in (("A", 9), ("B", 10)):
        exact(f"REPORT.md results table Pliny plain {x}", value, MISS[x]["Pliny plain"], "no")
    gaps = [abs(s[0] - STORED[x][name]["drift"][0]) for x in "AB"
            for name in GATED for s in SEEDS[(x, name)]]
    row("findings.csv:547 F546 (F1230) drift gap up to 7.1e-5", "7.1e-05", f"{max(gaps):.2e}",
        "half last digit 5e-7", max(gaps) <= 7.15e-5, "no")


def report_text():
    for x, value in (("A", "0.39"), ("B", "0.35")):
        rounded(f"REPORT.md:38 Voynich CV {x}", value, V[x]["Voynich"]["CV"], "no")
    for x, mi, near in (("A", "0.06", "25%"), ("B", "0.08", "29%")):
        rounded(f"REPORT.md:38 Voynich word-pair MI {x}", mi, V[x]["Voynich"]["wordmi"], "no")
        rounded(f"REPORT.md:38 Voynich near-repeat {x}", near, V[x]["Voynich"]["near"], "no")
    for x in "AB":
        rounded(f"REPORT.md:38 TableRand edge MI {x}", "0.000", V[x]["TableRand"]["edge"], "no")
        drifting = [v for v in VARIANTS if "drift" not in R["layout"][x]["missed"][v]]
        exact(f"REPORT.md:38 no variant has drift {x}", "", " ".join(drifting), "no")
        missed = R["layout"][x]["missed"]["TableSeq"]
        exact(f"REPORT.md:37 TableSeq misses edge MI and end lock {x}", True,
              "edge" in missed and "MF" in missed, "no")
        exact(f"REPORT.md:37 TableSeq matches halves {x}", x == "B", "halves" not in missed, "no")
        hit = [v for v in VARIANTS if "MF" not in R["layout"][x]["missed"][v]]
        exact(f"REPORT.md:37 only figure variants match end lock {x}", "FigRot FigRand",
              " ".join(hit), "no")
        for v in ("FigRot", "FigRand"):
            rounded(f"results/t450/REPORT.md:37 {v} end lock {x}", "0.68", V[x][v]["MF"], "no")
            exact(f"REPORT.md:42 {v} halves undefined {x}", True, math.isnan(V[x][v]["halves"]), "no")
    rounded("REPORT.md:37 Voynich end lock B", "0.81", V["B"]["Voynich"]["MF"], "no")
    exact("REPORT.md:24 drift differs in 6 cells", 6,
          sum(len(R["layout"][x]["gate2_differences"]) for x in "AB"), "no")
    moves = max(max(s[0] for s in SEEDS[(x, n)]) - min(s[0] for s in SEEDS[(x, n)])
                for x in "AB" for n in GATED)
    row("results/t450/REPORT.md:24 and scripts/t450_lull.py:127 rho moves about 1e-5 with the seed",
        "about 1e-5", f"up to {moves:.1e}", "under 5e-5", moves < 5e-5, "no")
    # results/t450/REPORT.md:42, the undefined-halves rule
    for label, drop_for_all in (("not a miss", False), ("trait dropped for all texts", True)):
        def count(x, name):
            missed = R["layout"][x]["missed"][name]
            skip = "halves" in missed and (drop_for_all or math.isnan(V[x][name]["halves"]))
            return len(missed) - skip
        refuted = all(count(x, v) >= count(x, "Bible plain") for x in "AB" for v in VARIANTS)
        detail = f"FigRot A {count('A', 'FigRot')} vs plain {count('A', 'Bible plain')}"
        row(f"results/t450/REPORT.md:42 verdict unchanged if undefined halves: {label}", "refuted",
            f"{'refuted' if refuted else 'undecided'} ({detail})", "exact", refuted, "no")


STORED = json.load(open("results/t448/t448.json"))
deciding()
logged_cells()
printed_cells()
prose()
report_text()
with open(out + "/checks.csv", "w", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["name", "T450", "recount", "tolerance", "pass", "decides"])
    writer.writerows(ROWS)
for decides in ("yes", "no"):
    group = [r for r in ROWS if r[5] == decides]
    print(f"decides={decides}: {len(group)} rows, {sum(r[4] == 'no' for r in group)} fail")
for r in ROWS:
    if r[4] == "no":
        print(" | ".join(map(str, r)))
