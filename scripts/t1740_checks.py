"""Compare T434c's printed values with results/t1740/reviewed.csv; write checks.csv to stdout."""
import csv, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "results/t434"
mine = {r["name"]: r for r in csv.DictReader(open(ROOT / "results/t1740/reviewed.csv"))}
rows = []


def check(name, target, deciding, source=None):
    r = mine[source or name]
    value = float(r["value"])
    t = float(target)
    half = 0.5 * 10 ** -len(target.partition(".")[2]) if "." in target else 0.0
    if r["se"] and float(r["se"]) > 0:
        tol = 4 * math.sqrt(2) * float(r["se"]) + half
    else:
        tol = half
    ok = abs(value - t) <= tol + 1e-9
    rows.append((name, target, r["value"], f"{tol:.6f}", "yes" if deciding else "no", "yes" if ok else "no"))


NUM = r"[+-]?\d*\.?\d+"


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def ci(cell):
    return re.findall(NUM, cell)


def main_report(path, tag):
    ed = None
    header = None
    for line in path.read_text().splitlines():
        m = re.match(r"### (ZL|IT2a): LS (\d+), PG (\d+), MID (\d+)", line)
        if m:
            ed = "ZL" if m[1] == "ZL" else "IT"
            for k, v in zip(("LS", "PG", "MID"), m.groups()[1:]):
                check(f"{tag}{ed} {k}_tokens", v, True, f"{ed} {k}_tokens")
            continue
        if line.startswith("| Text | D_LS"):
            ed = "own"
            continue
        if not line.startswith("|"):
            m = re.search(r"\((\d+) label words\): post-stem shift (\S+), line-start shift (\S+), labels' own shift about (\S+); R_lab (\S+)\.", line)
            if m:
                for k, v in zip(("label_words", "post_stem_shift", "line_start_shift", "own_shift", "R_lab"), m.groups()):
                    check(f"{tag}{ed} {k}", v, False, f"{ed} label_words" if k == "label_words" else f"{ed} label {k}")
            continue
        c = cells(line)
        if c[0] == "First glyph":
            header = c[1:]
            continue
        if ed == "own" and c[0].endswith(("rows", "lines")):
            gen = c[0].split(",")[0].lower()
            check(f"{tag}{gen} own_D_LS", c[1], False, f"ZL {gen} own_D_LS")
            continue
        if c[0] in ("LS", "PG", "MID", "labels"):
            for g, v in zip(header, c[1:]):
                check(f"{tag}{ed} share {c[0]} {g}", v, True, f"{ed} share {c[0]} {g}")
            continue
        which = None
        if c[0].startswith("Positive"):
            which, vals = "positive", c[1:]
        elif c[0].startswith("Negative"):
            which, vals = "negative", c[1:]
        elif c[0].startswith(("Naibbe", "Timm")):
            which, vals = c[0].split()[0].lower(), c[1:]
        elif c[0].startswith("Voynich ") and len(c) == 7:
            which, vals = f"voynich_{c[1]}", c[2:]
        if not which:
            continue
        pre = f"{ed} {which}"
        for k, v in (("pages", vals[0]), ("PG_tokens", vals[1]), ("D_LS", vals[3])):
            check(f"{tag}{pre} {k}", v, True, f"{pre} {k}")
        for names, cell in ((("D_PG", "D_PG_lo", "D_PG_hi"), vals[2]), (("R", "R_lo", "R_hi"), vals[4])):
            for k, v in zip(names, ci(cell)):
                check(f"{tag}{pre} {k}", v, True, f"{pre} {k}")


main_report(T / "t434c.md", "")
main_report(T / "t434c_controls.md", "controls_md ")

# exploratory values from t434r.md
section, ed = 0, None
for line in (T / "t434r.md").read_text().splitlines():
    m = re.match(r"### (\d)\.", line)
    if m:
        section = int(m[1])
    m = re.match(r"(ZL|IT2a), (\d+) pages:", line)
    if m and section == 5:
        ed = "ZL" if m[1] == "ZL" else "IT"
        check(f"{ed} weighted pages", m[2], False)
    if not line.startswith("|"):
        continue
    c = cells(line)
    if section == 3 and c[0] in ("ZL", "IT2a"):
        e = "ZL" if c[0] == "ZL" else "IT"
        for k, v in zip(("PG_tokens", "LS_tokens", "PG_shift", "LS_shift"), c[1:5]):
            check(f"{e} given_rest {k}", v, False)
        for k, v in zip(("R", "R_lo", "R_hi"), ci(c[5])):
            check(f"{e} given_rest {k}", v, False)
    if section == 5:
        if c[0] == "Position":
            header = c[1:]
        elif c[0] in ("LS", "PG", "MID"):
            for g, v in zip(header, c[1:]):
                check(f"{ed} weighted {c[0]} {g}", v, False)
        elif c[0].startswith("labels"):
            for g, v in zip(header, c[1:]):
                check(f"{ed} weighted labels {g}", v, False, f"{ed} share labels {g}")
    if section == 6 and c[0] in ("ZL", "IT2a"):
        e = "ZL" if c[0] == "ZL" else "IT"
        check(f"{e} tall {c[1]}", c[2], False)
        for g, v in zip("ktl", c[3:]):
            check(f"{e} o_second {c[1]} {g}", v, False)

# values as printed in finding F496 and summary.md
for src, items in (
    ("F496", (("ZL voynich_all R", ".670"), ("ZL voynich_all R_lo", ".553"), ("ZL voynich_all R_hi", ".804"),
              ("IT voynich_all R", ".641"), ("IT voynich_all R_lo", ".535"), ("IT voynich_all R_hi", ".756"),
              ("ZL given_rest R", ".59"), ("IT given_rest R", ".57"), ("ZL positive R", ".63"), ("IT positive R", ".53"),
              ("ZL negative R", "-.01"), ("IT negative R", "-.01"))),
    ("summary", (("ZL given_rest R_hi", ".73"), ("IT given_rest R_lo", ".42"), ("ZL weighted PG d", ".17"),
                 ("ZL weighted MID d", ".11"), ("ZL weighted LS d", ".18"), ("ZL weighted PG y", ".14"),
                 ("ZL weighted MID y", ".04"), ("ZL weighted LS y", ".14"), ("ZL weighted PG s", ".10"),
                 ("ZL weighted MID s", ".04"), ("ZL weighted LS s", ".09"), ("ZL weighted PG q", ".04"),
                 ("ZL weighted MID q", ".11"), ("ZL weighted LS q", ".16"), ("ZL weighted PG t", ".002"),
                 ("ZL weighted MID t", ".02"), ("ZL weighted LS t", ".08"), ("ZL weighted PG k", ".002"),
                 ("ZL weighted MID k", ".05"), ("ZL weighted LS k", ".02"), ("ZL weighted PG o", ".24"),
                 ("ZL weighted MID o", ".17"), ("ZL weighted LS o", ".17"), ("ZL tall PG", ".37"), ("ZL tall MID", ".30"))),
):
    for name, target in items:
        check(f"{src} {name}", target, False, name)
for src, target, parts in (("summary ZL o_second PG k+t", ".70", "PG"), ("summary ZL o_second MID k+t", ".59", "MID")):
    v = sum(float(mine[f"ZL o_second {parts} {g}"]["value"]) for g in "kt")
    rows.append((src, target, f"{v:.6f}", "0.005000", "no", "yes" if abs(v - float(target)) <= .005 else "no"))

# gates and call, from the recount alone
val = lambda n: float(mine[n]["value"])
call = True
for e in ("ZL", "IT"):
    gate = (val(f"{e} positive R") >= .3 and val(f"{e} positive R_lo") > 0
            and val(f"{e} negative R_lo") <= 0 <= val(f"{e} negative R_hi")
            and all(val(f"{e} {g} D_PG_lo") <= 0 <= val(f"{e} {g} D_PG_hi") for g in ("naibbe", "timm")))
    rows.append((f"{e} control_gate", "pass", "pass" if gate else "FAIL", "", "yes", "yes" if gate else "no"))
    call &= gate and val(f"{e} voynich_all R") >= .25 and val(f"{e} voynich_all R_lo") > 0
rows.append(("call", "supported", "supported" if call else "not supported", "", "yes", "yes" if call else "no"))

w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(("name", "target", "recount", "tolerance", "deciding", "pass"))
w.writerows(rows)
