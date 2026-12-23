"""Compare every number in results/t325.md and F323 with the recount. Usage: t1564_check.py REPO"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

N = 200
SEEDS = range(5)
REPO = Path(sys.argv[1])
OUT = REPO / "results" / "t1564"
PAIR = {"word i -> word i+1": "h1", "word i -> word i+2": "h2", "word i -> word i+3": "h3",
        "line start -> next line start": "ss", "line start -> start two lines down": "ss2",
        "line end -> next line end": "ee", "line end -> next line start": "es",
        "word above -> word below (same rank)": "ab"}
TEXTS = ("voynich", "latin", "planted", "neg1", "neg2", "neg3", "linestyle")
DRAWN = ("planted", "neg1", "neg2", "neg3", "linestyle")
NEGS = [(f"neg{k}", lg) for k in (1, 2, 3) for lg in "AB"]


def read(folder, seed):
    docs = {}
    for t in TEXTS:
        for lg in "AB":
            d = json.loads((OUT / folder / f"{t}_{lg}_s{seed}.json").read_text())
            d["row"] = {(r["pair"], r["feat"]): r for r in d["rows"]}
            d["cell"] = {(c["pair"], c["feat"], c["cell"]): c for c in d["cells"]}
            docs[t, lg] = d
    return docs


blind = read("blind", 0)
runs = [read("code", s) for s in SEEDS]
replay = read("code", "replay")
judged = runs[0]
checks = []


def seed_sd(f):
    return statistics.stdev(f(r) for r in runs)


def se_z(z, sd=0.0):
    return max(math.sqrt((1 + z * z / 2) / N), sd)


def tol_z(target, own, sd=0.0, half=0.05):
    return 4 * math.hypot(se_z(target, sd), se_z(own, sd)) + half


def add(name, source, t325, own, tol, ok, old="", first=""):
    checks.append({"name": name, "T325": t325, "recount": own, "tolerance": tol,
                   "pass": "yes" if ok else "no", "replay": old, "blind": first, "source": source})


def near(name, source, printed, get, tol, digits):
    target, own = float(printed), get(judged)
    add(name, source, printed, f"{own:.{digits}f}", f"{tol:.3f}", abs(own - target) <= tol,
        f"{get(replay):.{digits}f}", f"{get(blind):.{digits}f}")


def z_check(name, source, printed, get, drawn=False):
    sd = seed_sd(get) if drawn else 0.0
    near(name, source, printed, get, tol_z(float(printed), get(judged), sd), 1)


def count(name, source, target, get):
    sd = seed_sd(get)
    tol = 4 * math.sqrt(2) * sd
    add(name, source, target, get(judged), f"{tol:.2f}", abs(get(judged) - target) <= tol,
        get(replay), get(blind))


def odd(text, lang):
    return lambda r: r[text, lang]["odd"]


def rhyme(text, lang, pair):
    return lambda r: r[text, lang]["row"][pair, "L-L"]["same_z"]


def gates(r):
    found = all(rhyme("planted", lg, "h1")(r) >= 4 and rhyme("planted", lg, "ee")(r) <= -4
                for lg in "AB")
    false = sum(r[k]["odd"] for k in NEGS)
    return found, false <= 3


def cells_table(source, cols):
    pairing, feats, lang, pair, obs, exp, oe, z = cols
    p, f = PAIR[pairing], feats.replace(" -> ", "-")
    key = (p, f, "same" if pair == "same word" else pair.replace(" -> ", ">"))
    name = f"cell {p} {f} {lang} {key[2]}"
    own = judged["voynich", lang]["cell"].get(key)
    if own is None:
        add(name, source, f"listed z {z}", "expected < 5", "", False)
        return
    old = replay["voynich", lang]["cell"].get(key)
    first = blind["voynich", lang]["cell"].get(key)

    def show(c, k, d):
        return f"{c[k]:.{d}f}" if c else "none"

    add(f"{name} observed", source, obs, own["obs"], "exact", own["obs"] == int(obs),
        old["obs"] if old else "none", first["obs"] if first else "none")
    obs_t, exp_t, z_t = float(obs), float(exp), float(z)
    sd_t = abs(obs_t - exp_t) / abs(z_t)
    tol = 4 * math.hypot(sd_t, own["sd"]) / math.sqrt(N) + 0.05
    add(f"{name} expected", source, exp, show(own, "exp", 1), f"{tol:.3f}",
        abs(own["exp"] - exp_t) <= tol, show(old, "exp", 1), show(first, "exp", 1))
    rel = own["sd"] / own["exp"]
    tol = 4 * math.hypot(float(oe) * rel, own["oe"] * rel) / math.sqrt(N) + 0.005
    add(f"{name} O/E", source, oe, show(own, "oe", 2), f"{tol:.3f}",
        abs(own["oe"] - float(oe)) <= tol, show(old, "oe", 2), show(first, "oe", 2))
    tol = tol_z(z_t, own["z"])
    add(f"{name} z", source, z, show(own, "z", 1), f"{tol:.3f}", abs(own["z"] - z_t) <= tol,
        show(old, "z", 1), show(first, "z", 1))
    short = max(4 - abs(own["z"]), 0.0)
    inside = max(min(own["obs"] - own["lo"], own["hi"] - own["obs"]), 0) if (
        own["lo"] <= own["obs"] <= own["hi"]) else 0
    ok = own["odd"] or (short <= tol and inside <= tol * own["sd"])
    add(f"{name} odd", source, "listed", "odd" if own["odd"] else "not odd", f"{tol:.3f}", ok,
        "odd" if old and old["odd"] else "not odd", "odd" if first and first["odd"] else "not odd")


listed = set()
report = (REPO / "results" / "t325.md").read_text().splitlines()
section = ""
for number, line in enumerate(report, 1):
    source = f"results/t325.md:{number}"
    if line.startswith("###"):
        section = line
    cols = [c.strip() for c in line.strip("|").split("|")] if line.startswith("|") else []
    if "Controls" in section and cols and cols[0] in DRAWN:
        text, lang, n, a, b = cols
        count(f"odd cells {text} {lang}", source, int(n), odd(text, lang))
        z_check(f"rhyme z {text} {lang}", source, a, rhyme(text, lang, "h1"), True)
        z_check(f"right margin z {text} {lang}", source, b, rhyme(text, lang, "ee"), True)
    elif "Every relation" in section and cols and cols[0] in PAIR:
        p, f = PAIR[cols[0]], cols[1].replace(" -> ", "-")
        for i, (text, lang) in enumerate((("voynich", "A"), ("voynich", "B"),
                                          ("latin", "A"), ("latin", "B"))):
            mi, same = cols[2 + 2 * i], cols[3 + 2 * i]

            def get(r, k, text=text, lang=lang):
                return r[text, lang]["row"][p, f][k]

            name = f"{p} {f} {text} {lang}"
            if mi:
                z_check(f"{name} MI z", source, mi, lambda r: get(r, "mi_z"))
            if same:
                oe, z = same.replace("(", "").replace(")", "").split()
                own = judged[text, lang]["row"][p, f]
                rel = own["same_sd"] / own["same_exp"]
                tol = 4 * math.hypot(float(oe) * rel, own["same_oe"] * rel) / math.sqrt(N) + 0.005
                near(f"{name} same O/E", source, oe, lambda r: get(r, "same_oe"), tol, 2)
                z_check(f"{name} same z", source, z, lambda r: get(r, "same_z"))
    elif "Odd cells" in section and cols and cols[0] in PAIR:
        cells_table(source, cols)
        listed.add((cols[2], PAIR[cols[0]], cols[1].replace(" -> ", "-"),
                    "same" if cols[3] == "same word" else cols[3].replace(" -> ", ">")))
    elif line.startswith("- Planted rhyme"):
        add("planted rhyme and margin found", source, "True", str(gates(judged)[0]), "gate",
            gates(judged)[0], str(gates(replay)[0]), str(gates(blind)[0]))
        count("odd cells in the 6 negatives", source, 78,
              lambda r: sum(r[k]["odd"] for k in NEGS))
        add("negative control", source, "FAIL", "pass" if gates(judged)[1] else "FAIL", "gate",
            not gates(judged)[1], "pass" if gates(replay)[1] else "FAIL",
            "pass" if gates(blind)[1] else "FAIL")
    elif line.startswith("- Controls"):
        add("controls", source, "FAIL", "pass" if all(gates(judged)) else "FAIL", "gate",
            not all(gates(judged)))
        for text, lang, n in (("voynich", "A", 59), ("voynich", "B", 107),
                              ("latin", "A", 46), ("latin", "B", 65)):
            count(f"odd cells {text} {lang}", source, n, odd(text, lang))

for (lang, p, f, cell), c in sorted(
        ((lg, *k), c) for lg in "AB" for k, c in judged["voynich", lg]["cell"].items() if c["odd"]):
    if (lang, p, f, cell) in listed:
        continue
    tol = tol_z(c["z"], c["z"])
    beyond = max(c["lo"] - c["obs"], c["obs"] - c["hi"])
    ok = abs(c["z"]) - 4 <= tol or beyond <= tol * c["sd"]
    old = replay["voynich", lang]["cell"].get((p, f, cell))
    add(f"cell {p} {f} {lang} {cell} extra", "results/t325.md:not listed", "not listed",
        f"odd z {c['z']:.2f}", f"{tol:.3f}", ok, "odd" if old and old["odd"] else "not odd")

row = next(f"findings.csv:{i}" for i, ln in enumerate(
    (REPO / "findings.csv").read_text().splitlines(), 1) if ln.startswith("F323,"))
for lang, a, b in (("A", "41.5", "-8.4"), ("B", "47.4", "-12.9")):
    z_check(f"F323 planted rhyme z {lang}", row, a, rhyme("planted", lang, "h1"), True)
    z_check(f"F323 planted right margin z {lang}", row, b, rhyme("planted", lang, "ee"), True)
count("F323 negatives odd cells", row, 78, lambda r: sum(r[k]["odd"] for k in NEGS))
count("F323 fewest odd cells in a negative", row, 10, lambda r: min(r[k]["odd"] for k in NEGS))
count("F323 most odd cells in a negative", row, 16, lambda r: max(r[k]["odd"] for k in NEGS))


def cells_of(r, k, test):
    return sum(c["odd"] and test(c) for c in r[k]["cells"])


for k in NEGS:
    count(f"F323 nw->nw odd cells {k[0]} {k[1]}", row, 10,
          lambda r, k=k: cells_of(r, k, lambda c: c["feat"] == "nw-nw"))
# F323 names these cells without a number, so the target is the count in T325's own log
LOG = [json.loads(line) for name in ("neg1_neg2", "neg3")
       for line in (REPO / "results" / f"t325_{name}.jsonl").read_text().splitlines()]
for label, pairing, p, f in (
        ("word above/below F->F", "word above -> word below (same rank)", "ab", "F-F"),
        ("word above/below L->L", "word above -> word below (same rank)", "ab", "L-L"),
        ("word above/below same word", "word above -> word below (same rank)", "ab", "word-word"),
        ("line-start endings", "line start -> next line start", "ss", "L-L")):
    logged = sum(len(d["cells"]) for d in LOG
                 if d["pairing"] == pairing and f"{d['fx']}-{d['fy']}" == f)
    count(f"F323 negatives odd cells, {label}", row, logged,
          lambda r, p=p, f=f: sum(cells_of(r, k, lambda c: c["pair"] == p and c["feat"] == f)
                                  for k in NEGS))
count("F323 horizontal odd cells in negatives", row, 0,
      lambda r: sum(cells_of(r, k, lambda c: c["pair"] in ("h1", "h2", "h3")) for k in NEGS))


def top_line_style(r):
    return max(x["mi_z"] for lg in "AB" for x in r["linestyle", lg]["rows"]
               if x["pair"] in ("h1", "h2", "h3") and x["mi_z"] is not None)


z_check("F323 line-style horizontal MI z up to", row, "5.8", top_line_style, True)
add("F323 call", row, "control-failed", "control-failed" if not all(gates(judged)) else "scored",
    "gate", not all(gates(judged)))

with open(OUT / "checks.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(checks[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(checks)


def same_text(c):
    return str(c["T325"]) == str(c["replay"])


failed = [c for c in checks if c["pass"] == "no"]
print(len(checks), "checks,", len(failed), "failed")
for c in failed:
    print(c["source"], c["name"], "T325", c["T325"], "recount", c["recount"], "tol", c["tolerance"],
          "replay", c["replay"])
numbers = [c for c in checks if c["replay"] != "" and c["tolerance"] != "gate"
           and c["T325"] not in ("listed", "not listed")]
differ = [c for c in numbers if not same_text(c)]
print(len(numbers), "printed numbers,", len(differ), "differ in the replay")
for c in differ:
    print(c["source"], c["name"], "T325", c["T325"], "replay", c["replay"])
