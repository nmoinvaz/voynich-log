"""Compare every number in t588.md, controls.md, plan.md's page lists, F660 and voynich.json with the recount.
Usage: python3.14 -B -s scripts/t1565_checks.py OUT.csv"""
import csv, json, math, re, sys
from pathlib import Path

MD = "results/t588/t588.md"
CT = "results/t588/controls.md"
PL = "results/t588/plan.md"
rec = json.loads(Path("results/t1565/recount.json").read_text())
gen = json.loads(Path("results/t1565/generator.json").read_text())
M = rec["measures"]
rows = []
FLOOR = {"edge": .02, "R": .02, "reset": .15, "wordmi": .01, "near": .05, "oneedit": .03, "halves": .03, "types": 300,
         "MF": .03, "CV": .03, "Rlast": .03}
LABEL = {"Edge MI excess": "edge", "R (edge / within-word)": "R", "Line reset (across / within)": "reset",
         "Word-pair MI excess": "wordmi", "Near-repeat excess": "near", "Types with a one-edit neighbor": "oneedit",
         "Halves MI / entropy": "halves", "Vocabulary drift (rho, p)": "drift", "Types per 10k tokens": "types",
         "Types per 10k": "types", "End lock MF": "MF", "Word-length CV (signs)": "CV", "Last-sign share R_last": "Rlast"}
DRAWN = {"edge", "R", "reset", "wordmi", "near", "halves", "MF", "Rlast", "gates_edge"}


def add(name, target, got, tol, ok, deciding=True):
    rows.append([name, target, got, tol, "yes" if deciding else "no", "pass" if ok else "FAIL"])


def exact(name, target, got, deciding=True):
    add(name, target, got, "exact", target == got, deciding)


def half_digit(text):
    t = text.lstrip("+-").rstrip("%").replace(",", "")
    places = len(t.split(".")[1]) if "." in t else 0
    return .5 * 10 ** -places / (100 if text.endswith("%") else 1)


def number(text):
    return float(text.rstrip("%").replace(",", "")) / (100 if text.endswith("%") else 1)


def show(value, like):
    """The recount's value printed the way the target prints it."""
    t = like.rstrip("%").replace(",", "")
    places = len(t.split(".")[1]) if "." in t else 0
    sign = "+" if like.startswith("+") or (like.startswith("-") and value >= 0) else ""
    comma = "," if "," in like or (places == 0 and abs(value) >= 1000) else ""
    return format(value * (100 if like.endswith("%") else 1), f"{sign}{comma}.{places}f") + ("%" if like.endswith("%") else "")


def num(name, target, value, se=0.0, deciding=True):
    tol = 4 * math.sqrt(2) * se + half_digit(target)
    add(name, target, show(value, target), f"{tol:.6g}" + (" draw" if se else ""),
        abs(value - number(target)) <= tol + 1e-12, deciding)


def get(section, half, key):
    """Value and SE of one measure."""
    m = M[section][str(half)]
    if key == "gates_edge": return m["gates"]["edge"], m["se"]["gates_edge"]
    if key in ("single", "h2c", "h2g", "tokens"): return m["gates"][key], 0.0
    if key == "split": return m["split"], 0.0
    return m["t448"][key], m["se"].get(key, 0.0) if key in DRAWN else 0.0


def band(key, value):
    return max(.25 * abs(value), FLOOR[key])


def drifts(v):
    return v[0] >= .1 and v[1] < .01


def differs(section, ref, other):
    a, b = M[section][str(ref)]["t448"], M[section][str(other)]["t448"]
    return [k for k in [*dict.fromkeys(LABEL.values())]
            if (drifts(a[k]) != drifts(b[k]) if k == "drift" else abs(b[k] - a[k]) > band(k, a[k]))]


def table_cell(where, section, half, key, target):
    if key == "drift":
        rho, p = M[section][str(half)]["t448"]["drift"]
        a, b = re.fullmatch(r"([+-][\d.]+), p ([\d.]+)", target).groups()
        num(f"{where} rho", a, rho)
        hits = round(p * 201) - 1
        pbar = (2 * hits + 1) / 402
        se = math.sqrt(pbar * (1 - pbar) / 200)
        num(f"{where} p", b, p, se)
    elif key == "tokens":
        exact(where, target, f"{M[section][str(half)]['gates']['tokens']:,}")
    else:
        v, se = get(section, half, key)
        num(where, target, v, se)


def cells(line):
    return [c.strip().strip("*") for c in line.strip().strip("|").split("|")]


# controls.md tables
section = None
GATE = {"Edge excess (gates)": "gates_edge", "Singletons": "single", "Split share": "split", "h2 chars": "h2c",
        "h2 glyphs": "h2g", "Words": "tokens"}
for n, line in enumerate(Path(CT).read_text().splitlines(), 1):
    h = re.match(r"### Section (\w)", line)
    if h: section = h[1]
    c = cells(line) if line.startswith("|") else []
    at = f"{CT}:{n}"
    if c and c[0] in LABEL:
        k = LABEL[c[0]]
        for half, t in enumerate(c[1:4]):
            table_cell(f"{at} {section} {k} half{half}", section, half, k, t)
        if k == "drift":
            exact(f"{at} {section} drift band", "drifts or not", c[4])
        else:
            v, se = get(section, 1, k)
            tol = max(.25 * (4 * math.sqrt(2) * se), half_digit(c[4]))
            add(f"{at} {section} {k} band", c[4], show(band(k, v), c[4]), f"{tol:.6g}", abs(band(k, v) - number(c[4])) <= tol + 1e-12)
        exact(f"{at} {section} {k} differs", c[5] or "no", "yes" if k in differs(section, 1, 2) else "no")
    elif c and c[0] in GATE:
        for half, t in enumerate(c[1:4]):
            table_cell(f"{at} {section} {GATE[c[0]]} half{half}", section, half, GATE[c[0]], t)
    m = re.match(r"Section (\w): (\d+) of 12 traits differ \((.*?)\); the other direction.*gives (\d+)\.", line)
    if m:
        d = differs(m[1], 1, 2)
        exact(f"{at} {m[1]} differ count", m[2], str(len(d)))
        exact(f"{at} {m[1]} differing traits", m[3], ", ".join(d))
        exact(f"{at} {m[1]} other direction", m[4], str(len(differs(m[1], 2, 1))))

stop = any(len(differs(s, 1, 2)) >= 3 for s in "AB")
reader_ok = gen["reader"] >= .985
same = gen["lines_identical"] and gen["layout_identical"] and gen["reader"] == gen["recorded"] \
    and not (gen["shared"] or gen["edges_changed"] or gen["over_cap"])

exact(f"{CT}:5 control lines identical", "True", str(gen["lines_identical"]))
exact(f"{CT}:5 control layout identical", "True", str(gen["layout_identical"]))
num(f"{CT}:5 reader", "99.2935%", gen["reader"])
num(f"{CT}:5 recorded reader", "99.2935%", gen["recorded"])
for k in ("shared", "edges_changed", "over_cap"):
    exact(f"{CT}:5 {k}", "0", str(gen[k]))

# t581 whole-section values
t581 = json.loads(Path("results/t581/t581.json").read_text())["voynich"]
whole = all(M[s]["0"]["t448"] == t581[s]["t448"] and M[s]["0"]["split"] == t581[s]["split"]
            and M[s]["0"]["gates"]["edge"] == t581[s]["gates"]["edge"] for s in "AB")
exact(f"{MD}:14 whole-section values equal T581's", "pass", "pass" if whole else "fail")

# t588.md controls table and prose
exact(f"{MD}:3 verdict", "control-failed", "control-failed" if stop or not (same and reader_ok and whole) else "pass")
made = sorted(p.name for p in Path("results/t588").iterdir())
exact(f"{MD}:4 no grid or verdict text", "none", ", ".join(x for x in made if re.search(r"grid|verdict|seed|lines|layout", x)) or "none")
exact(f"{MD}:13 T581 B seed 910 reproduced", "pass", "pass" if same else "fail")
num(f"{MD}:13 reader", "99.29%", gen["reader"])
exact(f"{MD}:15 A halves", "pass, 1 (drift)", f"{'pass' if len(differs('A', 1, 2)) < 3 else 'fail'}, {len(differs('A', 1, 2))} ({', '.join(differs('A', 1, 2))})")
exact(f"{MD}:16 B halves", "fail: wordmi, near, types", f"{'fail' if len(differs('B', 1, 2)) >= 3 else 'pass'}: {', '.join(differs('B', 1, 2))}")
exact(f"{MD}:17 reader bar", "pass", "pass" if reader_ok else "fail")
for n, line in enumerate(Path(MD).read_text().splitlines(), 1):
    c = cells(line) if line.startswith("|") else []
    if c and c[0] in LABEL and 23 <= n <= 25:
        k = LABEL[c[0]]
        for half, t in enumerate(c[1:4]):
            table_cell(f"{MD}:{n} B {k} half{half}", "B", half, k, t)
        v, se = get("B", 1, k)
        tol = max(.25 * (4 * math.sqrt(2) * se), half_digit(c[4]))
        add(f"{MD}:{n} B {k} band", c[4], show(band(k, v), c[4]), f"{tol:.6g}", abs(band(k, v) - number(c[4])) <= tol + 1e-12)
    if c and c[0] in ("A", "B"):
        half = 0 if c[1] == "whole" else int(c[1])
        for key, t in zip(("tokens", "gates_edge", "edge", "R", "single", "split", "types", "h2g"), c[2:]):
            table_cell(f"{MD}:{n} {c[0]} half{half} {key}", c[0], half, key, t)


def quire(section, half, q):
    return sum(p["words"] for p in rec["pages"][section] if p["half"] == half and p["quire"] == q)


def words(section, half):
    return sum(p["words"] for p in rec["pages"][section] if half in (0, p["half"]))


def pages(section, half):
    return [p["page"] for p in rec["pages"][section] if half in (0, p["half"])]


exact(f"{MD}:28 B differing with half-2 band", "2", str(len(differs("B", 2, 1))))
exact(f"{MD}:30 quire 13 in B half 1", "True", str(quire("B", 1, 13) > 0 and quire("B", 2, 13) == 0))
exact(f"{MD}:30 quire 20 in B half 2", "True", str(quire("B", 2, 20) > 0 and quire("B", 1, 20) == 0))
exact(f"{MD}:31 B half words", "8,689 / 14,307", f"{words('B', 1):,} / {words('B', 2):,}")
for half, t in ((1, "+.139"), (2, "+.146")):
    num(f"{MD}:46 A half {half} edge excess", t, *get("A", half, "gates_edge"))
    num(f"{MD}:46 A half {half} R", ".084", *get("A", half, "R"))
exact(f"{MD}:46 A half words", "7,776 / 3,418", f"{words('A', 1):,} / {words('A', 2):,}")
for s, ts in (("A", ("33.2%", "26.7%", "25.9%")), ("B", ("41.2%", "32.9%", "31.9%"))):
    for half, t in zip((0, 1, 2), ts):
        num(f"{MD}:48 {s} split half{half}", t, *get(s, half, "split"))
    exact(f"{MD}:48 {s} halves below whole", "True", str(max(get(s, 1, "split")[0], get(s, 2, "split")[0]) < get(s, 0, "split")[0]))

# plan.md page lists
for n, line in enumerate(Path(PL).read_text().splitlines(), 1):
    m = re.match(r"- (\w) half (\d): (\d+) pages, ([\d,]+) words, quires ([\d ]+): (.*)", line)
    if not m: continue
    s, half = m[1], int(m[2])
    at = f"{PL}:{n} {s} half {half}"
    exact(f"{at} pages", m[3], str(len(pages(s, half))))
    exact(f"{at} words", m[4], f"{words(s, half):,}")
    exact(f"{at} quires", m[5], " ".join(map(str, sorted({p["quire"] for p in rec["pages"][s] if p["half"] == half}))))
    exact(f"{at} page list", m[6], " ".join(pages(s, half)))
logged = json.loads(Path("results/t588/pages.json").read_text())
for s in "AB":
    exact(f"results/t588/pages.json {s} rows (page, quire, half, words)", "equal", "equal" if logged[s] == rec["pages"][s] else "differ")

# F660
F = "findings.csv:661 F660"
exact(f"{F} A pages", "114", str(len(pages("A", 0))))
exact(f"{F} B half pages", "38 / 44", f"{len(pages('B', 1))} / {len(pages('B', 2))}")
for half, q, share, count, total in ((1, 13, "78%", "6,786", "8,689"), (2, 20, "76%", "10,820", "14,307")):
    exact(f"{F} quire {q} words in B half {half}", f"{count} of {total}", f"{quire('B', half, q):,} of {words('B', half):,}")
    num(f"{F} quire {q} share of B half {half}", share, quire("B", half, q) / words("B", half))
exact(f"{F} B traits differing", "3", str(len(differs("B", 1, 2))))
exact(f"{F} A traits differing", "1 (drift)", f"{len(differs('A', 1, 2))} ({', '.join(differs('A', 1, 2))})")
exact(f"{F} B differing with half-2 band", "2", str(len(differs("B", 2, 1))))
for half, mi, near, types in ((1, "+.122", "+20.9%", "2,218"), (2, "+.063", "+35.7%", "2,916")):
    num(f"{F} B half {half} word MI", mi, *get("B", half, "wordmi"))
    num(f"{F} B half {half} near", near, *get("B", half, "near"))
    num(f"{F} B half {half} types", types, *get("B", half, "types"))
for half, t in ((1, "+.139"), (2, "+.146")):
    num(f"{F} A half {half} edge excess", t, *get("A", half, "gates_edge"))
for s, ts in (("A", ("33.2%", "26.7%", "25.9%")), ("B", ("41.2%", "32.9%", "31.9%"))):
    for half, t in zip((0, 1, 2), ts):
        num(f"{F} {s} split half{half}", t, *get(s, half, "split"))
num(f"{F} reader", "99.29%", gen["reader"])
exact(f"{F} T581 B seed 910 byte for byte", "True", str(same))
exact(f"{F} whole-section values equal T581's", "True", str(whole))
exact(f"{F} status", "control-failed", "control-failed" if stop else "pass")

# fields only in the JSON files: full precision, deciding nothing
voy = json.loads(Path("results/t588/voynich.json").read_text())
for s in "AB":
    for h in "012":
        for group in ("t448", "gates"):
            for k, v in voy[s][h][group].items():
                exact(f"results/t588/voynich.json {s} {h} {group}.{k} full precision", repr(v), repr(M[s][h][group][k]), False)
        for k in ("near", "split", "mean_len"):
            exact(f"results/t588/voynich.json {s} {h} {k} full precision", repr(voy[s][h][k]), repr(M[s][h][k]), False)

with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "t588", "recount", "tolerance", "deciding", "pass"])
    w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
bad = [r for r in rows if r[5] == "FAIL"]
print(f"{len(rows)} rows, {len(dec)} deciding, {sum(r[5] == 'FAIL' for r in dec)} deciding failing, {len(rows) - len(dec)} other, {len(bad)} failing in all")
for r in bad:
    print(r)
