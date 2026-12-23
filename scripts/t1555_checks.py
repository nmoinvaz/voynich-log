"""T1555: compare the recount with results/t290.md.
Usage: t1555_checks.py RUN.json CHECKS.csv"""
import ast, csv, json, math, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = "results/t290.md"
COLS = ["style", "share", "median glyph", "median start", "median end", "median word"] + \
       [f"D {24 * 2 ** j}" for j in range(9)] + ["rise"]
HALF = dict(zip(COLS, [.005, .005] + [.05] * 4 + [.005] * 10))


def cells(line):
    c = [x.strip() for x in line.split("|")[2:-1]]
    vals = [c[0], c[1][:-1], *c[2].split("/"), *c[3:]]
    out = [float(x) for x in vals]; out[1] = out[1] / 100
    return dict(zip(COLS, out))


def shown(k, v):
    if k == "share": return f"{v:.0%}"
    if k.startswith("median"): return f"{v:.1f}"
    return f"{v:+.2f}" if k == "rise" else f"{v:.2f}"


def own(e):
    d = e["drift"]
    return dict(zip(COLS, [d["style"], d["share"], *d["gm"], *[d["cv"][str(24 * 2 ** j)] for j in range(9)], d["rise"]]))


def main():
    run = json.loads(Path(sys.argv[1]).read_text()); text = (ROOT / SRC).read_text().split("\n")
    rows, lists = [], {}

    def add(name, target, got, tol, deciding, ok, line):
        rows.append([name, target, got, tol, "yes" if deciding else "no", "yes" if ok else "no", f"{SRC}:{line}"])

    def printed(prefix, t, o, deciding, line):
        for k in COLS:
            add(f"{prefix} {k}", shown(k, t[k]), shown(k, o[k]), "exact as printed", deciding, shown(k, t[k]) == shown(k, o[k]), line)

    def missed(prefix, t, o, line):
        add(f"{prefix} missed", " ".join(t) or "-", " ".join(o) or "-", "exact", False, t == o, line)

    mine, placed = dict(run["weights_stated"]), dict(run["weights_by_position"])
    theirs = [x.rsplit(" ", 1) for x in text[0].split(": ", 1)[1].split(", ")]
    for k, v in theirs:
        add(f"weight {k}", v, mine[k], "exact", True, int(v) == mine[k], 1)
    for k, v in theirs:
        add(f"weight {k} counted per position", v, placed[k], "exact", False, int(v) == placed[k], 1)
    add("number of weights", len(theirs), len(mine), "exact", True, len(theirs) == len(mine), 1)

    tests, trial = [], None
    for n, line in enumerate(text, 1):
        if line.startswith("| Voynich B"):
            v = run["voynich"]
            printed("Voynich B", cells(line), own({"drift": v}), True, n)
        elif m := re.match(r"\| trial (\d+) ", line):
            trial = run["trials"][int(m[1])]
            printed(f"trial {m[1]}", cells(line), own(trial), False, n)
        elif m := re.match(r"<!-- trial (\d+): S79 misses (\d+) (\[.*?\]), drift misses (\[.*?\]) -->", line):
            t = run["trials"][int(m[1])]
            add(f"trial {m[1]} S79 misses", m[2], len(t["s79_missed"]), "exact", False, int(m[2]) == len(t["s79_missed"]), n)
            missed(f"trial {m[1]} S79", ast.literal_eval(m[3]), t["s79_missed"], n)
            missed(f"trial {m[1]} drift", ast.literal_eval(m[4]), t["drift_missed"], n)
        elif line.startswith("Best settings:"):
            for k, v in json.loads(line.split(": ", 1)[1]).items():
                add(f"best {k}", repr(v), repr(run["best"][k]), "exact", True, v == run["best"][k], n)
        elif m := re.match(r"\| test seed (\d+) ", line):
            e = run["tests"][int(m[1]) - 21]; tests.append((n, cells(line), own(e)))
            printed(f"test seed {m[1]}", cells(line), own(e), False, n)
        elif m := re.match(r"- Search: best trial S79 misses (\d+) \((.*)\), drift misses (.*)", line):
            b = run["trials"][run["best_trial"]]
            add("search best trial S79 misses", m[1], len(b["s79_missed"]), "exact", False, int(m[1]) == len(b["s79_missed"]), n)
            missed("search best S79", m[2].split(", "), b["s79_missed"], n)
            missed("search best drift", [] if m[3] == "-" else m[3].split(", "), b["drift_missed"], n)
        elif line.startswith("- Test seeds"):
            lists["test"] = (n, line)
        elif line.startswith("- Verdict:"):
            lists["call"] = (n, line.split(": ", 1)[1])

    def draw(name, t, o, half, line, deciding=True):
        tm, om = statistics.mean(t), statistics.mean(o)
        tol = 4 * math.sqrt(statistics.variance(t) / 3 + statistics.variance(o) / 3) + half
        add(name, f"{tm:.4f}", f"{om:.4f}", f"{tol:.4f}", deciding, abs(tm - om) <= tol, line)

    first = tests[0][0]
    for k in COLS:
        draw(f"test mean {k}", [t[k] for _, t, _ in tests], [o[k] for _, _, o in tests], HALF[k], first)

    n, line = lists["test"]
    m = re.match(r"- Test seeds 21-23: S79 misses (\d+), (\d+), (\d+) \(mean ([\d.]+); (.*)\); drift bars held: page style (\d)/3, rise (\d)/3, curve (\d)/3", line)
    t = [int(x) for x in m.groups()[:3]]; o = [len(e["s79_missed"]) for e in run["tests"]]
    for seed, a, b in zip((21, 22, 23), t, o):
        add(f"test seed {seed} S79 misses", a, b, "exact", False, a == b, n)
    draw("test mean S79 misses", t, o, 0, n)
    add("printed mean S79 misses", m[4], f"{run['mean_misses']:.1f}", "judged by the mean row", False, m[4] == f"{run['mean_misses']:.1f}", n)
    union = sorted({x for e in run["tests"] for x in e["s79_missed"]})
    missed("test union S79", m[5].split(", "), union, n)
    for i, k in enumerate(("page style", "rise", "curve")):
        a, b = int(m[6 + i]), run["held_counts"][k]
        pa, pb = a / 3, b / 3
        if a in (0, 3) or b in (0, 3):
            p = (a + b + 1) / 8; sa = sb = math.sqrt(p * (1 - p) / 3)
        else:
            sa, sb = math.sqrt(pa * (1 - pa) / 3), math.sqrt(pb * (1 - pb) / 3)
        tol = 4 * math.hypot(sa, sb)
        add(f"{k} bar held (of 3)", a, b, f"{3 * tol:.2f}", True, abs(pa - pb) <= tol, n)
        add(f"{k} bar holds in >= 2/3", a >= 2, b >= 2, "exact", True, (a >= 2) == (b >= 2), n)
    n, call = lists["call"]
    add("call", call, run["call"], "exact", True, call == run["call"], n)
    add("T287 mean S79 misses quoted in F293", "5", "5.0 (results/t287.md)", "quote only", False,
        "(mean 5.0;" in (ROOT / "results/t287.md").read_text(), n)
    for k in ("debut_de_ligne_bits", "fin_de_ligne_bits"):
        got = sum(k in e["s79_missed"] for e in run["tests"])
        add(f"F293 {k} missed in test seeds", "named as missed", f"{got}/3", "at least one seed", False, got > 0, n)

    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T290", "recount", "tolerance", "deciding", "pass", "source"]); w.writerows(rows)
    bad = [r for r in rows if r[5] == "no"]
    print(len(rows), "rows;", sum(r[4] == "yes" for r in rows), "deciding;", len(bad), "differ,",
          sum(r[4] == "yes" for r in bad), "of them deciding")
    for r in bad:
        if r[4] == "yes": print(" ", r[0], r[1], r[2], r[3])


if __name__ == "__main__":
    main()
