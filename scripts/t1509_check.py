"""Compare F1376 and T1294's logged values with the T1509 recount."""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = "results/t1294/"
OWN = "results/t1509/control/"
ROWS = []


def read(path):
    with (ROOT / path).open(newline="") as f:
        return list(csv.DictReader(f))


def line_of(path, needle):
    for n, line in enumerate((ROOT / path).read_text().splitlines(), 1):
        if needle in line:
            return f"{path}:{n}"
    raise ValueError(f"{needle!r} not in {path}")


def add(name, source, target, own, ok, tolerance="exact", deciding="no"):
    ROWS.append([name, source, target, own, tolerance, "pass" if ok else "FAIL", deciding])


def same(name, source, target, own, deciding="no"):
    add(name, source, target, own, str(target) == str(own), deciding=deciding)


def draw(name, source, target, own, half, deciding, floor, n):
    """target and own are hit counts; floor is the offset the reported share adds."""
    pt, po = ((x + floor) / (n + floor) for x in (target, own))
    if {target, own} & ({0, n}):
        pt = po = (target + own + 1) / (2 * n + 2)
    tolerance = 4 * math.sqrt(pt * (1 - pt) / n + po * (1 - po) / n) * (n + floor) + half
    add(name, source, target, own, abs(target - own) <= tolerance,
        f"{tolerance:.3f} hits", deciding)


gate = {r["edition"]: r for r in read(OWN + "gate.csv")}
score = {r["edition"]: r for r in read(OWN + "score.csv")}
bounds = {r["edition"]: r for r in read(OWN + "bounds.csv")}
pairs = read(OWN + "pairs.csv")
leaves = read(OWN + "leaves.csv")
f1376 = line_of("findings.csv", "F1376,T1294,")
F = {"ZL3b": (".071", 1), "IT2a": (".077", 0)}
STRATA = {"M": ("2", "B", 4), "S": ("1", "A", 1), "T": ("3", "B", 4)}

for ed, (d, upper) in F.items():
    g, s = gate[ed], score[ed]
    same(f"{ed} matched pairs", f1376, 9, int(g["matched"]), "yes")
    for q, (hand, lang, n) in STRATA.items():
        own = sum(int(r["matched"]) for r in pairs
                  if (r["edition"], r["Q"], r["H"], r["L"]) == (ed, q, hand, lang))
        same(f"{ed} matched quire {q} hand {hand} {lang}", f1376, n, own, "yes")
    add(f"{ed} D", f1376, d, s["D"], f"{float(s['D']):.3f}"[1:] == d, "3 decimals", "yes")
    draw(f"{ed} draws at or above D", f1376, upper, int(s["upper_draws"]), .5, "yes", 1, 20000)
    draw(f"{ed} control detections of 20", f1376, 20, int(g["hits"]), .5, "yes", 0, 20)
    add(f"{ed} control gate 16 of 20", f1376, "pass", g["hits"], int(g["hits"]) >= 16,
        "at least 16", "yes")
    call = float(s["D"]) > 0 and float(s["upper_p"]) < .01
    same(f"{ed} call", f1376, "supported", "supported" if call else "not supported", "yes")

for r in read(T + "control/score.csv"):
    ed = r["edition"]
    src = line_of(T + "README.md", f"| {ed} | 0.")
    add(f"{ed} D", src, f"{float(r['D']):.10f}", f"{float(score[ed]['D']):.10f}",
        f"{float(r['D']):.10f}" == f"{float(score[ed]['D']):.10f}", "10 decimals")
    draw(f"{ed} draws at or below D", src, int(r["lower_draws"]),
         int(score[ed]["lower_draws"]), .5, "no", 1, 20000)
for r in read(T + "audit.csv"):
    ed = r["edition"]
    src = line_of(T + "README.md", f"| {ed} | {r['positive']}/9")
    same(f"{ed} positive contrasts", src, r["positive"], bounds[ed]["positive"])
    add(f"{ed} maximum pseudo-D", src, f"{float(r['max_pseudo_D']):.10f}",
        f"{float(bounds[ed]['max_pseudo_D']):.10f}",
        f"{float(r['max_pseudo_D']):.10f}" == f"{float(bounds[ed]['max_pseudo_D']):.10f}",
        "10 decimals")

TABLE = {"M": (10, 5, 4, 20), "S": (4, 2, 1, 2), "T": (10, 4, 4, 20)}
FOLIOS = {"M": ("79-80 78-81 77-82 76-83", "75-84"), "S": ("100-101", "99-102"),
          "T": ("108-111 107-112 106-113 105-114", "")}
for ed in F:
    for q, target in TABLE.items():
        rows = [r for r in pairs if r["edition"] == ed and r["Q"] == q]
        eligible = sum(r["edition"] == ed and r["Q"] == q and not r["exclusion"] for r in leaves)
        own = (eligible, sum(int(r["conjugate"]) for r in rows),
               sum(int(r["matched"]) for r in rows),
               sum(len(r["controls"].split()) for r in rows if int(r["matched"])))
        same(f"{ed} quire {q} eligible/conjugates/matched/comparators",
             line_of(T + "README.md", f"| {q} | {STRATA[q][0]} |"),
             "/".join(map(str, target)), "/".join(map(str, own)))
        for kind, want, matched in zip(("matched", "unmatched"), FOLIOS[q], (True, False)):
            chosen = []
            for r in rows:
                if int(r["conjugate"]) and bool(int(r["matched"])) == matched:
                    chosen += r["targets"].split()
            same(f"{ed} quire {q} {kind} folios",
                 line_of(T + "README.md", f"| {q} | f" if q != "T" else "| T | f108"),
                 want, " ".join(chosen))

theirs = read(T + "control/pairs.csv")
for n, (a, b) in enumerate(zip(theirs, pairs, strict=True), 2):
    same(f"pairs row {n}", f"{T}control/pairs.csv:{n}", ";".join(a.values()), ";".join(b.values()))
theirs = read(T + "control/leaves.csv")
KEYS = "edition folio Q rank B F panels zl_lines tokens recto verso".split()
for n, (a, b) in enumerate(zip(theirs, leaves, strict=True), 2):
    same(f"leaf {a['edition']} f{a['folio']}", f"{T}control/leaves.csv:{n}",
         ";".join(a[k] for k in KEYS) + ";" + str(not a["exclusion"]),
         ";".join(b[k] for k in KEYS) + ";" + str(not b["exclusion"]))
for n, (a, b) in enumerate(zip(read(T + "control/plants.csv"), read(OWN + "plants.csv"),
                               strict=True), 2):
    src = f"{T}control/plants.csv:{n}"
    name = f"{a['edition']} plant {a['trial']}"
    add(name + " D", src, a["D"], b["D"], abs(float(a["D"]) - float(b["D"])) < 1e-10, "1e-10")
    same(name + " words drawn/changed/detected", src,
         f"{a['draws']}/{a['changes']}/{a['detected']}",
         f"{b['draws']}/{b['changes']}/{b['detected']}")
mine = {(r["edition"], r["pair"]): r for r in read(OWN + "contrasts.csv")}
theirs = read(T + "contrasts.csv")
assert len(theirs) == len(mine)
for n, a in enumerate(theirs, 2):
    b = mine[a["edition"], a["pair"]]
    keys = ("cosine", "pool_mean", "pool_max", "difference")
    add(f"{a['edition']} contrast {a['pair']}", f"{T}contrasts.csv:{n}",
        ";".join(f"{float(a[k]):.10f}" for k in keys),
        ";".join(f"{float(b[k]):.10f}" for k in keys),
        all(abs(float(a[k]) - float(b[k])) < 1e-10 for k in keys),
        "1e-10")

sheet = {(r["Q"], r["F"]): (min(ord(r["F"]) - 96, 123 - ord(r["F"])), int(r["B"])) for r in leaves}
bad = [k for k, (want, got) in sheet.items() if want != got]
add("sheet numbers run inward from 1", line_of(T + "plan.md", "sheet numbers run inward"),
    f"{len(sheet)} leaves", f"{len(sheet) - len(bad)} leaves", not bad)

with Path(sys.argv[1]).open("w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow("name source T1294 recount tolerance pass deciding".split())
    out.writerows(ROWS)
fails = [r for r in ROWS if r[5] == "FAIL"]
decide = [r for r in ROWS if r[6] == "yes"]
print(len(ROWS), "rows,", len(fails), "fail;", len(decide), "deciding,",
      sum(r[5] == "FAIL" for r in decide), "fail")
for r in fails:
    print(r)
