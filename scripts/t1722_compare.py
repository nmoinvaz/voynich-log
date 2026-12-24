"""Compare the recount's CSVs with the published T652 reports. Writes blind.csv or checks.csv."""
import csv, math, re, sys
from t1722_load import IDS, ROOT, language

OUT = ROOT / "results" / "t1722"
REP = ROOT / "results" / "t652"

def cells(row):
    return [s.strip() for s in row.split("|")[1:-1]]

def section(name, start, end):
    text = (REP / name).read_text().split(start, 1)[1]
    text = text.split(end, 1)[0] if end else text
    return [cells(r) for r in text.splitlines() if r.startswith("|")]

def num(s):
    return float(s.replace("−", "-").replace(",", ""))

def draws_ok(a, b, n=20):
    p, q = a / n, b / n
    pooled = (a + b + 1) / (2 * n + 2)
    var = lambda s: pooled * (1 - pooled) / n if s in (0, 1) else s * (1 - s) / n
    tol = 4 * math.sqrt(var(p) + var(q)) * n + 0.5
    return abs(a - b) <= tol, round(tol, 2)

def main(name):
    prefix = "blind_" if name == "blind.csv" else ""
    log = "blind_observe.log" if prefix else "observe.log"
    screen = {r["id"]: r for r in csv.DictReader(open(OUT / (prefix + "screen.csv")))}
    opening = {(r["id"], r["lines"], r["letter"]): r for r in csv.DictReader(open(OUT / (prefix + "openings.csv")))}
    adj = {r["id"]: r for r in csv.DictReader(open(OUT / (prefix + "adjacent.csv")))}
    out = []

    def add(what, deciding, target, yours, tolerance="exact", ok=None):
        out.append([what, "yes" if deciding else "no", target, yours, tolerance,
                    "pass" if (target == yours if ok is None else ok) else "fail"])

    admitted = [w for w in IDS if screen[w]["admit"] == "yes"]
    later = {w: int(screen[w]["later"]) for w in IDS}
    add("manuscripts screened", True, "36", str(len(screen)))
    powered = [w for w in IDS if screen[w]["power"] == "yes"]
    add("passed power", True, "28", str(len(powered)))
    add("passed power but short", True, "7", str(len(set(powered) - set(admitted))))
    add("admitted", True, "21", str(len(admitted)))
    add("admitted Latin", True, "5", str(sum(language(w) == "Latin" for w in admitted)))
    add("admitted later lines", True, "84556", str(sum(later[w] for w in admitted)))
    for lang, n, lines in (("French", 2, 6838), ("German", 4, 6432), ("Latin", 5, 7358),
                           ("Middle Dutch", 10, 63928)):
        ws = [w for w in admitted if language(w) == lang]
        add(lang + " witnesses", True, str(n), str(len(ws)))
        add(lang + " later lines", True, str(lines), str(sum(later[w] for w in ws)))

    for c in section("candidates.md", "## Physical lines", "## Power"):
        if c[0] in screen:
            x = screen[c[0]]
            for i, k in ((1, "physical"), (2, "first"), (3, "later"), (4, "marked"), (5, "guessed"),
                         (7, "empty")):
                add(c[0] + " " + k, k == "later", c[i], x[k])
    for c in section("candidates.md", "## Power and admission", "## Inventory"):
        if c[0] in screen:
            x, w = screen[c[0]], c[0]
            dash = lambda s: s.replace("—", "")
            for i, k in ((2, "eligible"), (3, "low"), (4, "low_z"), (5, "high"), (6, "high_z")):
                add(w + " " + k, False, dash(c[i]), x[k], "exact")
            for i, k, gate in ((7, "false", lambda v: v <= 1), (8, "found", lambda v: v >= 18)):
                ok, tol = draws_ok(int(c[i]), int(x[k]))
                if w in admitted:
                    ok = ok and gate(int(x[k]))
                add(w + " " + k + " of 20", w in admitted, c[i], x[k], "%s draws" % tol, ok)
            add(w + " power", True, c[9], x["power"])
            add(w + " admit", True, c[10], x["admit"])

    seen = set()
    for c in section("t652.md", "## Openings", "## Adjacent"):
        key = tuple(c[:3])
        if key[0] not in screen:
            continue
        seen.add(key)
        x = opening.get(key)
        for i, k in ((3, "total"), (4, "open"), (5, "expected"), (6, "oe"), (7, "z")):
            add(" ".join(key) + " " + k, key[1] == "Later", c[i].replace("−", "-"),
                x[k] if x else "missing", "last printed digit")
    for key in sorted(set(opening) - seen):
        add(" ".join(key) + " row", key[1] == "Later", "absent", "present")

    lat = [r for r in opening.values() if r["lines"] == "Later"]
    hi = max(lat, key=lambda r: int(r["open"]) / float(r["expected"]))
    short = [r for r in lat if float(r["oe"]) <= 0.4 and abs(float(r["z"])) >= 5]
    add("largest excess O/E", True, "1.669", hi["oe"], "last printed digit")
    add("largest excess row", True, "P1 l", hi["id"] + " " + hi["letter"])
    add("letters meeting the shortage rule", True, "1", str(len(short)))
    add("shortage row and O/E", True, "P1 b 0.249",
        " ".join("%s %s %s" % (r["id"], r["letter"], r["oe"]) for r in short))
    log = (OUT / log).read_text()
    m = re.search(r"voynich-sized (\d+)/(\d+): (\w+)", log)
    add("Voynich-sized among admitted", True, "0", m.group(1))
    add("call", True, "unusual", m.group(3))
    for c in section("t652.md", "## Adjacent", None):
        if c[0] in screen:
            x = adj.get(c[0])
            for i, k in ((1, "same"), (2, "expected"), (3, "oe")):
                add(c[0] + " adjacent " + k, False, c[i], x[k] if x else "missing", "last printed digit")

    if name == "blind.csv":
        rows = [r[:1] + r[2:] for r in out if r[1] == "yes"]
        head = "number target yours tolerance result".split()
    else:
        rows = [r[:-1] + ["yes" if r[-1] == "pass" else "no"] for r in out]
        head = "number deciding target yours tolerance match".split()
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    for d in ("yes", "no"):
        sub = [r for r in out if r[1] == d]
        print("deciding %s: %d compared, %d fail" % (d, len(sub), sum(r[-1] == "fail" for r in sub)))

if __name__ == "__main__":
    main(sys.argv[1])
