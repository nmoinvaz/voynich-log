"""Compare every number of F773 and T686's report with the recount.
Usage: t1275_checks.py OUTDIR (holding counts.json and explore.json); writes OUTDIR/checks.csv"""
import csv, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = (ROOT / "results/t686/report.md").read_text().split("\n")
TABLES = (ROOT / "results/t686/tables.md").read_text().split("\n")
SEVEN = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
rows = []


def line(start, after=""):
    """file:line of the first report line starting with start, below the line holding after."""
    begin = next(i for i, l in enumerate(REPORT) if after in l)
    return f"report.md:{next(i for i in range(begin, len(REPORT)) if REPORT[i].startswith(start)) + 1}"


def add(name, source, theirs, ours, tol="exact", deciding=False, ok=None):
    if ours is None:
        ok = "cannot run"
    elif ok is None:
        ok = theirs == ours if tol == "exact" else abs(float(theirs) - float(ours)) <= float(tol)
    if not isinstance(ok, str):
        ok = "pass" if ok else "FAIL"
    rows.append([name, source, theirs, "" if ours is None else ours, tol, "yes" if deciding else "no", ok])


def pairs(table):
    return {f"{r['a']}>{r['b']}": r for r in table}


def main(out):
    c = json.loads((out / "counts.json").read_text())
    x = json.loads((out / "explore.json").read_text())
    s = c["seed19"]

    # 4,800 lines: seeds 1, 2 and 3 are not in the named text
    main_row, own_row = line("| Timm 4,800 lines |", "## Scores"), line("| Timm 4,800 lines, own", "## Scores")
    for what, theirs in (("eligible", 116), ("powered", 60), ("excess", 0)):
        add(f"Timm 4,800 {what}", main_row, theirs, None, deciding=True)
    add("Timm own paragraphs powered", own_row, 36, None, deciding=True)
    add("Timm own paragraphs excess", own_row, 0, None, deciding=True)
    add("Nearest o>p O/E", line("| o→p"), "1.41", None, deciding=True)
    add("Nearest o>p BH-p", line("| o→p"), ".056", None, deciding=True)
    same_main = line("| Timm 4,800 lines |", "## Same-opening")
    add("Timm 4,800 same-opening O/E", same_main, ".991", None, deciding=True)
    add("Timm 4,800 opening MI z", same_main, "10.29", None, "3 SE", True)

    for name, theirs, start in (("ZL3b", 10, "| Voynich ZL3b |"), ("GC2a", 7, "| Voynich GC2a |"),
                                ("IT2a", 8, "| Voynich IT2a |")):
        v = c[name]["score"]
        src = line(start, "## Scores")
        add(f"Voynich {name} excess pairs", src, theirs, v["excess"], deciding=True)
        add(f"Voynich {name} eligible", src, 89, v["eligible"])
        add(f"Voynich {name} shortages kept", src, 0, v["short"])
        add(f"Voynich {name} shortages displaced", src, 4 if name == "ZL3b" else 3, v["displaced"])
        src = line(start, "## Excess pairs")
        listed = REPORT[int(src.split(":")[1]) - 1].split("|")[2].strip().split(", ")
        theirs_set = sorted(p.replace("→", ">") for p in listed)
        add(f"Voynich {name} excess list with observed/expected", src, ";".join(theirs_set),
            ";".join(sorted(v["excess_pairs"])))

    for lang, oe, z, mibits, n, row in (("A", ".387", 16.15, ".273", 1443, "| Voynich A |"),
                                        ("B", ".579", 15.05, ".186", 2384, "| Voynich B |")):
        v, src = c["Voynich " + lang], line(row, "## Same-opening")
        add(f"Voynich {lang} same-opening O/E", src, oe, f"{v['same']['oe']:.3f}"[1:], deciding=True)
        add(f"Voynich {lang} line pairs", src, n, v["same"]["pairs"])
        add(f"Voynich {lang} MI bits", src, mibits, f"{v['miz']['mi']:.3f}"[1:])
        add(f"Voynich {lang} MI z", src, z, round(v["miz"]["z"], 2), round(3 * v["miz"]["z_se"], 3))

    for what, theirs, ours in (("lines", 1200, s["lines"]), ("words", 10832, s["words"]),
                               ("types", 2228, s["types"]), ("mean word length", 4.705, round(s["word_length"], 3)),
                               ("mean line length", 50.49, round(s["line_length"], 2))):
        add(f"seed 19 {what}", line("| " + what.capitalize(), "## Text"), theirs, ours)
    add("seed 19 byte check against a port run", line("| Port check"), "byte for byte", None)
    gate_row = line("| First 1,200 lines (control) |", "## Gate")
    g = s["gate"]
    add("seed 19 paragraphs", gate_row, 42, s["paragraphs"])
    add("seed 19 eligible", gate_row, 64, g["eligible"])
    add("seed 19 powered", gate_row, 13, g["powered"], round(3 * g["powered_se"], 3) or "exact")
    p = g["clean"] / 20
    add("seed 19 clean shuffles", gate_row, 20, g["clean"], round(3 * math.sqrt(20 * p * (1 - p)), 2))
    seed_row = line("| seed 19 |")
    add("seed 19 line pairs", seed_row, 1158, s["same"]["pairs"])
    add("seed 19 same-opening O/E", seed_row, "1.036", f"{s['same']['oe']:.3f}")
    add("seed 19 MI bits", seed_row, ".143", f"{s['miz']['mi']:.3f}"[1:])
    add("seed 19 MI z", seed_row, 2.37, round(s["miz"]["z"], 2), round(3 * s["miz"]["z_se"], 3))

    z = c["ZL3b"]
    gate_row = line("| Voynich ZL3b (control) |", "## Gate")
    add("Voynich ZL3b paragraphs", gate_row, 712, z["paragraphs"])
    add("Voynich ZL3b lines", gate_row, 4023, z["lines"])
    add("Voynich ZL3b powered", gate_row, 51, z["gate"]["powered"], round(3 * z["gate"]["powered_se"], 3) or "exact")
    p = z["gate"]["clean"] / 20
    add("Voynich ZL3b clean shuffles", gate_row, 19, z["gate"]["clean"], round(3 * math.sqrt(20 * p * (1 - p)), 2))

    # the seven pairs
    for k in SEVEN:
        src = line("| " + k.replace(">", "→") + " |", "## The seven Voynich pairs")
        cells = [t.strip() for t in REPORT[int(src.split(":")[1]) - 1].split("|")[2:-1]]
        for name, cell in zip(READINGS, cells[:3]):
            r = pairs(c[name]["rows"])[k]
            add(f"{name} {k} O/E", src, cell.split()[0], f"{r['O'] / r['E']:.2f}")
        rate = z["gate"]["rates"][k]
        add(f"ZL3b {k} plants found of 20", src, int(cells[0].split("[")[1][:-1]), round(20 * rate, 2),
            round(3 * math.sqrt(20 * rate * (1 - rate)), 2) or "exact")

    # every row of T686's Voynich tables
    for name in READINGS:
        start = TABLES.index(f"## Voynich {name}")
        ours, differ, seen = pairs(c[name]["rows"]), [], 0
        for n in range(start + 1, len(TABLES)):
            if TABLES[n].startswith("## "):
                break
            t = [v.strip() for v in TABLES[n].strip("|").split("|")]
            if len(t) != 12 or not t[2].isdigit():
                continue
            seen += 1
            r = ours[f"{t[0]}>{t[1]}"]
            got = [str(r["O"]), f"{r['E']:.6f}", f"{r['up']:.8g}", f"{r['low']:.8g}", f"{r['p']:.8g}",
                   f"{r['q']:.8g}", "yes" if r["sign"] else "no"]
            if got != [t[2], t[3], t[5], t[6], t[7], t[8], t[9]]:
                differ.append(f"tables.md:{n + 1}")
        add(f"{name} table rows that differ (O, E, tails, p, BH-p, pass) of {seen}", f"tables.md:{start + 1}",
            0, len(differ), ok=not differ and seen == 89)

    # own paragraphs: paragraph starts are inside the generator, in no stored text
    add("Timm own paragraphs count", line("| Timm 4,800 lines, own", "## Gate"), 947, None)
    add("Timm own paragraphs eligible", own_row, 90, None)
    add("Timm own paragraphs shortages kept", own_row, 0, None)
    add("Timm own paragraphs shortages displaced", own_row, 0, None)
    for k in SEVEN:
        src = line("| " + k.replace(">", "\u2192") + " |", "## The seven Voynich pairs")
        cell = [t.strip() for t in REPORT[int(src.split(":")[1]) - 1].split("|")[2:-1]][4]
        add(f"Timm own paragraphs {k} O/E and plants found", src, cell, None)

    exploratory(x)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("name source T686 recount tolerance deciding pass".split())
        w.writerows(rows)
    count = {}
    for r in rows:
        key = (r[0].startswith("exploratory"), r[5], r[6])
        count[key] = count.get(key, 0) + 1
    for k, v in sorted(count.items()):
        print("exploratory" if k[0] else "check", "deciding" if k[1] == "yes" else "other", k[2], v)
    for r in rows:
        if r[6] == "FAIL":
            print("FAIL", r)


def exploratory(x):
    """The 4,800 lines rebuilt from stored runs. Never deciding."""
    def e(name, source, theirs, ours, tol="exact"):
        add("exploratory: " + name, source, theirs, ours, tol)

    t, g, seen = x["score"], x["gate"], pairs(x["rows"])
    src = line("| Timm 4,800 lines |", "## Scores")
    e("Timm 4,800 eligible", src, 116, t["eligible"])
    e("Timm 4,800 powered", src, 60, g["powered"], round(3 * g["powered_se"], 3) or "exact")
    e("Timm 4,800 excess", src, 0, t["excess"])
    e("Timm 4,800 shortages kept", src, 2, t["short"])
    e("Timm 4,800 shortages displaced", src, 0, t["displaced"])
    for k, o, exp in (("k>p", 5, "20.6"), ("p>k", 6, "22.9")):
        e(f"shortage {k} observed/expected", line("Shortages kept in"), f"{o}/{exp}",
          f"{seen[k]['O']}/{seen[k]['E']:.1f}" if seen[k]["sign"] < 0 else "not called")
    for k, o, exp, oe, q in (("o>p", 66, "46.7", "1.41", ".056"), ("p>ch", 115, "93.2", "1.23", ".056"),
                             ("ch>k", 103, "82.3", "1.25", ".086"), ("k>a", 80, "62.9", "1.27", ".086")):
        r = seen[k]
        e(f"nearest {k} observed/expected, O/E, BH-p", line("| " + k.replace(">", "→")), f"{o}/{exp} {oe} {q}",
          f"{r['O']}/{r['E']:.1f} {r['O'] / r['E']:.2f} {f'{r[chr(113)]:.3f}'[1:]}")
    near = sorted((r for r in x["rows"] if r["O"] > r["E"]), key=lambda r: (r["q"], -r["O"] / r["E"]))[:4]
    e("the four nearest pairs", line("| o→p"), "ch>k;k>a;o>p;p>ch",
      ";".join(sorted(f"{r['a']}>{r['b']}" for r in near)))
    gate_row = line("| Timm 4,800 lines |", "## Gate")
    e("Timm 4,800 paragraphs", gate_row, 168, x["paragraphs"])
    e("Timm 4,800 lines", gate_row, 4800, x["lines"])
    p = g["clean"] / 20
    e("Timm 4,800 clean shuffles", gate_row, 20, g["clean"], round(3 * math.sqrt(20 * p * (1 - p)), 2))
    e("Timm 4,800 classes", "gate.md:14", "ch o a k d p y sh q t f", " ".join(x["classes"]))
    src = line("| Timm 4,800 lines |", "## Same-opening")
    e("Timm 4,800 line pairs", src, 4632, x["same"]["pairs"])
    e("Timm 4,800 same-opening O/E", src, ".991", f"{x['same']['oe']:.3f}"[1:])
    e("Timm 4,800 MI bits", src, ".110", f"{x['miz']['mi']:.3f}"[1:])
    e("Timm 4,800 MI z", src, 10.29, round(x["miz"]["z"], 2), round(3 * x["miz"]["z_se"], 3))
    for seed, oe, bits, z in (("19", "1.036", ".143", 2.37), ("1", ".987", ".174", 5.04),
                              ("2", ".954", ".180", 3.62), ("3", ".985", ".205", 3.05)):
        v, src = x["seeds"][seed], line(f"| seed {seed} |")
        got = f"{v['same']['oe']:.3f}"
        e(f"seed {seed} same-opening O/E", src, oe, got if oe[0] == "1" else got[1:])
        e(f"seed {seed} MI bits", src, bits, f"{v['miz']['mi']:.3f}"[1:])
        e(f"seed {seed} MI z", src, z, round(v["miz"]["z"], 2), round(3 * v["miz"]["z_se"], 3))
    for k in SEVEN:
        src = line("| " + k.replace(">", "→") + " |", "## The seven Voynich pairs")
        cell = [t.strip() for t in REPORT[int(src.split(":")[1]) - 1].split("|")[2:-1]][3]
        if cell == "not eligible":
            e(f"Timm {k} eligible", src, "not eligible", "not eligible" if k not in seen else "eligible")
            continue
        r, rate = seen[k], g["rates"][k]
        e(f"Timm {k} O/E", src, cell.split()[0], f"{r['O'] / r['E']:.2f}")
        found = int(cell.split("[")[1][:-1])
        se = math.sqrt(20 * rate * (1 - rate))
        e(f"Timm {k} plants found of 20", src, found, round(20 * rate, 2), round(3 * se, 2) or "exact")


READINGS = ("ZL3b", "GC2a", "IT2a")
if __name__ == "__main__":
    main(Path(sys.argv[1]))
