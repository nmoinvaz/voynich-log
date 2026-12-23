"""Compare report cells and repeated statements with the independent recount."""
from collections import Counter
import csv
from math import hypot, sqrt
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1333_count as b

ROOT = Path(__file__).resolve().parents[1]
REPORT = "t737"


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def run(dl, out):
    r = out/"review"
    text = {s: (ROOT/f"results/t737/{s}.md").read_text().splitlines() for s in (REPORT, "notes")}
    f = next(n for n, line in enumerate((ROOT/"findings.csv").read_text().splitlines(), 1)
             if line.startswith("F825,"))
    checks = []
    scores = {(x["edition"], x["mode"], x["test"]): x for x in read(r/"scores.csv")}
    comp = {(x["edition"], x["mode"], x["pair"]): x for x in read(r/"components.csv")}
    units = read(r/"units.csv")
    edges = read(r/"edges.csv")
    inventory = {x["edition"]: x for x in read(r/"inventory.csv")}
    pages = {(x["edition"], x["page"]): x for x in read(r/"pages.csv")}
    decisions = {x["edition"]: x["call"] for x in read(r/"decision.csv")}

    def cells(n):
        return [v.strip() for v in text[REPORT][n-1].strip("|").split("|")]

    def add(n, key, expected, own, decides=False, row=None, field="", source=REPORT):
        file = "findings.csv" if source == "F825" else f"results/t737/{source}.md"
        se_old = se_new = tol = 0
        s = str(expected).lstrip("+")
        if s in ("-", "refuted", "mixed", "supported"):
            ok = s == str(own)
        else:
            target = float(s)
            if "." in s:
                tol = .5*10**(-len(s.split(".")[1]))
            if row and field in ("p", "mean", "sd", "low", "high"):
                se_new = float(row["se_"+field])
                se_old = se_new
                if field == "p":
                    pr = orig_p[row["edition"], row["mode"], row["test"]]
                    se_old = sqrt(max(pr, 1/10001)*max(1-pr, 1/10001)/10000)
                if field == "mean":
                    se_old = orig_sd[row["edition"], row["mode"], row["test"]]/100
                tol += 4*hypot(se_old, se_new)
            ok = abs(float(own)-target) <= tol+(1e-12 if tol else 0)
        checks.append((f"{source}.{n}.{key}", expected, own, tol, int(decides), int(ok),
                       f"{file}:{n}", se_old, se_new))

    modes = ("primary", "openers_ring", "openers", "stem", "labels")
    nulls = (("primary", "pooled"), ("primary", "strict"), ("adjacent", "pooled"),
             ("same_type", "pooled"), ("starts_only", "pooled"))
    orig_p, orig_sd = {}, {}
    source = csv.reader(sys.stdin, delimiter="\t")
    for ed in ("ZL3b", "IT2a"):
        for mode, test in [*((m, "exchange") for m in (*modes, *b.VARIANTS[1:])), *nulls]:
            name, p, sd = next(source)
            b.check(name == ed, "original uncertainty input")
            orig_p[ed, mode, test] = float(p)
            if sd:
                orig_sd[ed, mode, test] = float(sd)

    for j, ed in enumerate(("ZL3b", "IT2a")):
        inv = inventory[ed]
        for key, value in zip(list(inv)[1:], cells(16+j)[1:], strict=True):
            add(16+j, key, value, inv[key], key not in ("adjacent", "same_type", "starts_only", "openers_ring"))
        items = [x for x in units if x["edition"] == ed]
        main = [x for x in edges if x["edition"] == ed and x["mode"] == "primary"]
        n = 19+2*j
        blocks = text[REPORT][n-1].split(". ")
        for block, name, counts in zip(blocks, ("types", "unknown", "markers", "directions"),
            (Counter(v["kind"] for v in items), Counter(v["kind"] for v in items if not v["label"]),
             Counter(v["marker"] for v in items),
             Counter(x["upper_type"]+">"+x["lower_type"] for x in main)), strict=True):
            for k, count in re.findall(r"([A-Za-z>+@]+)'?:? (\d+)", block.split(": ", 1)[1]):
                add(n, name+"."+k, count, counts[k], True)
        offset = 54*j
        for line, mode in [*enumerate(modes, 69), *enumerate(b.VARIANTS[1:], 89)]:
            n = line+offset
            row = scores[ed, mode, "exchange"]
            c = cells(n)
            for k, v in zip("pairs pages O E ratio low high p".split(), c[1:6]+c[6].split(" to ")+[c[7]], strict=True):
                add(n, mode+"."+k, v, row[k], mode == "primary", row, k)
        for line, (mode, test) in enumerate(nulls, 79):
            n = line+offset
            row = scores[ed, mode, test]
            for k, v in zip(("O", "mean", "sd", "p"), cells(n)[1:], strict=True):
                add(n, mode+"."+test+"."+k, v, row[k], line == 79, row, k)

        for line, mode in enumerate(("primary", "openers_ring", "stem", "labels"), 97+offset):
            for k, cell in zip(b.TARGET, cells(line)[1:], strict=True):
                row = comp[ed, mode, k]
                for field, value in zip(("O", "E", "ratio"), re.split(r"/| = ", cell)):
                    add(line, mode+"."+k+"."+field, value, row[field], mode == "primary")
        for line in range(106+offset, 118+offset):
            c = cells(line)
            k = c[0]*2
            for mode, values, names in (("primary", c[1:4], ("O", "E", "ratio")),
                                        ("openers_ring", c[4:7], ("O", "E", "ratio")),
                                        ("openers", c[7:], ("ratio",))):
                row = comp[ed, mode, k]
                for field, expected in zip(names, values, strict=True):
                    actual = "-" if field == "ratio" and float(row["E"]) < 1 else row[field]
                    add(line, mode+"."+k+"."+field, expected, actual, mode == "primary")
        add(65+offset, ed+".call", "refuted", decisions[ed], j == 0)
    for n in range(27, 55):
        page, ty, pairs = cells(n)
        row = pages["ZL3b", page]
        for label, amount in re.findall(r"(\w+) (\d+)", ty):
            add(n, page+"."+label, amount, row[label], True)
        add(n, page+".pairs", pairs, row["pairs"], True)

    zl = "ZL3b"
    inv = inventory[zl]
    labels = Counter(x["label"] for x in units if x["edition"] == zl and x["label"])
    page_names = ("f67v1", "f69r", "f69v", "f70r1")
    concentration = sum(int(pages[zl, page]["pairs"]) for page in page_names)
    def record(n, ed, mode, test, labels, vals, dec, src=REPORT):
        row = scores[ed, mode, test]
        for k, v in zip(labels.split(), vals, strict=True):
            add(n, ed+"."+mode+"."+test+"."+k, v, row[k], dec, row, k, src)

    def components(n, mode, pair, fields, vals, src=REPORT):
        for k, v in zip(fields.split(), vals, strict=True):
            add(n, mode+"."+pair+"."+k, v, comp[zl, mode, pair][k], mode == "primary", source=src)

    record(56, zl, "primary", "exchange", "O pairs pages E ratio low high p",
           [18, 177, 26, "17.1", "1.05", ".88", "1.25", ".4330"], True)
    record(56, zl, "primary", "pooled", "O mean sd p", [18, "17.1", "2.46", ".4402"], True)
    add(56, "decision", "refuted", decisions[zl], True)
    for n, mode, numbers in ((8, "stem", [49, "31.3649", 452]), (9, "labels", [39, "31.7336", 643])):
        record(n, zl, mode, "exchange", "O E pairs", numbers, False)
    for src, delta in (("notes", 0), (REPORT, 172)):
        record(3+delta, zl, "stem", "exchange", "O E pairs", [49, "31.4", 452], False, src)
        record(3+delta, zl, "labels", "exchange", "O E pairs", [39, "31.7", 643], False, src)
        for ed, a, c in ((zl, ".433", ".440"), ("IT2a", ".403", ".399")):
            record(4+delta, ed, "primary", "exchange", "p", [a], True, src)
            record(4+delta, ed, "primary", "pooled", "p", [c], True, src)
        record(5+delta, zl, "primary", "exchange", "E", ["17.1"], True, src)
        record(5+delta, zl, "primary", "pooled", "mean", ["17.1"], True, src)
        record(6+delta, zl, "primary", "exchange", "O", [18], True, src)
        components(6+delta, "primary", "yo", "O E", [14, "13.4"], src)
        components(6+delta, "primary", "yd", "O E", [2, "1.9"], src)
        other = sum(float(comp[zl, "primary", k]["E"]) for k in b.TARGET[2:])
        add(6+delta, "other_E", "1.8", other, True, source=src)
        add(6+delta, "q", 3, labels["q"], True, source=src)
        add(6+delta, "readable", 209, sum(labels.values()), True, source=src)
        record(7+delta, zl, "openers_ring", "exchange", "pairs pages ratio low high",
               [22, 2, "1.09", "0.00", "1.26"], False, src)
        record(7+delta, zl, "openers", "exchange", "ratio", ["1.70"], False, src)
        for page, value in zip(page_names, (16, 22, 28, 17)):
            add(8+delta, page, value, pages[zl, page]["pairs"], True, source=src)
        for key, expected in (("units", 214), ("pages", 28), ("with_pairs", 26), ("pairs", 177)):
            add(8+delta, key, expected, inv[key], True, source=src)
        for key, expected in (("Ri", 75), ("Ro", 67), ("@", 205)):
            amount = sum(v["edition"] == zl and key in (v["kind"], v["marker"]) for v in units)
            add(8+delta, key, expected, amount, True, source=src)
        add(8+delta, "concentration", 83, concentration, True, source=src)
        for k, v in (("o",120), ("y",26), ("d",21), ("s",13), ("C",9), ("X",5),
                     ("t",4), ("H",3), ("q",3), ("p",3), ("k",2)):
            add(9+delta, k, v, labels[k], True, source=src)
        for ed in inventory:
            add(10+delta, ed+".radius", 0, inventory[ed]["radius"], True, source=src)
        components(11+delta, "primary", "oo", "O E ratio", [60, "60.7", ".99"], src)
        components(11+delta, "primary", "yy", "O E", [3, "5.8"], src)
        components(11+delta, "primary", "dd", "O E", [2, "4.1"], src)
        components(11+delta, "openers", "oo", "ratio", [".22"], src)
        record(12+delta, zl, "primary", "pooled", "sd", ["2.46"], False, src)
        record(12+delta, zl, "primary", "exchange", "sd", ["2.39"], False, src)

    src = "F825"
    record(f, zl, "primary", "exchange", "pairs pages O E ratio low high p",
           [177, 26, 18, "17.1", "1.05", ".88", "1.25", ".43"], True, src)
    record(f, zl, "primary", "pooled", "p", [".44"], True, src)
    record(f, "IT2a", "primary", "exchange", "ratio p", ["1.06", ".40"], True, src)
    components(f, "primary", "oo", "ratio", [".99"], src)
    components(f, "openers", "oo", "ratio", [".22"], src)
    add(f, "concentration", 83, concentration, True, source=src)
    add(f, "pages", 28, inv["pages"], True, source=src)
    add(f, "q", 3, labels["q"], True, source=src)
    add(f, "readable", 209, sum(labels.values()), True, source=src)
    for ty, v in zip(b.TYPES, (72, 75, 67)):
        add(f, ty, v, sum(x["edition"] == zl and x["kind"] == ty for x in units), True, source=src)
    for mode, val in (("stem", "1.56"), ("labels", "1.23"), ("openers", "1.70")):
        record(f, zl, mode, "exchange", "ratio", [val], False, src)
    variants = [float(scores[zl, m, "exchange"]["ratio"]) for m in b.VARIANTS[1:]]
    add(f, "variants_min", "1.01", min(variants), source=src)
    add(f, "variants_max", "1.06", max(variants), source=src)
    add(f, "call", "refuted", decisions[zl], True, source=src)
    b.save(out, "checks.csv", "name T737 recount tolerance deciding pass source SE_T737 SE_own", checks)
    b.check(len(set(x[0] for x in checks)) == len(checks), "duplicate names")
    print("rows", len(checks), "deciding", sum(r[4] for r in checks))
    print("failures", [r for r in checks if not r[5]])
    print("refuted" if any(r[4] and not r[5] for r in checks) else "supported")


if __name__ == "__main__":
    b.cli(run)
