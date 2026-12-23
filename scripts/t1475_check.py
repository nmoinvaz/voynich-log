"""T1475: compare counts with the logged T412c values. Usage: t1475_check.py counts.json [loader]"""
import csv, json, math, statistics, sys

# report table: PP pairs, D, z, BP pairs, D, z, ratio, BB pairs, D, z
MAIN = {
 "ZL AB": (23796, ".057", "10.9", 5018, ".044", "3.4", "0.78", 370, ".064", "1.6"),
 "ZL A": (4570, ".070", "5.9", 1834, ".031", "1.5", "0.44", 228, ".028", "0.6"),
 "ZL B": (19226, ".054", "9.1", 3184, ".053", "3.4", "0.97", 142, ".141", "2.0"),
 "IT AB": (23917, ".056", "11.0", 5115, ".047", "3.9", "0.84", 389, ".084", "2.1"),
 "IT A": (4525, ".068", "5.6", 1870, ".025", "1.3", "0.37", 243, ".044", "1.0"),
 "IT B": (19392, ".054", "8.9", 3245, ".060", "3.9", "1.13", 146, ".151", "2.2")}
# pseudo median z, share z>=3, median ratio, shuffled median z, share |z|<3
CONTROL = {"ZL": ("4.3", "0.96", "0.90", "0.6", "0.98"), "IT": ("4.1", "0.92", "0.87", "0.2", "1.00")}
F445 = [("ZL AB", "ratio", "0.78"), ("IT AB", "ratio", "0.84"), ("ZL AB", "z BP", "3.4"),
        ("IT AB", "z BP", "3.9"), ("ZL B", "ratio", "0.97"), ("IT B", "ratio", "1.13"),
        ("ZL A", "ratio", "0.44"), ("IT A", "ratio", "0.37"), ("ZL A", "z BP", "1.5"),
        ("IT A", "z BP", "1.3")]
NPERM, NDRAW = 500, 50

def half(s):
    return 0.5 * 10 ** -(len(s.split(".")[1]) if "." in s else 0)

def main():
    data = json.load(open(sys.argv[1]))
    loader = sys.argv[2] if len(sys.argv) > 2 else "keep"
    rows, value = [], {}

    def add(name, target, own, tol, deciding):
        ok = own == target if tol == 0 else abs(float(target) - float(own)) <= tol
        rows.append((name, target, own if tol == 0 else f"{own:.5f}",
                     "exact" if tol == 0 else f"{tol:.5f}", "yes" if deciding else "no",
                     "pass" if ok else "fail"))

    for key, t in MAIN.items():
        res = data[f"{loader} {key}"]
        for i, kind in enumerate(("PP", "BP", "BB")):
            r, dec = res[kind], kind != "BB"
            off = (0, 3, 7)[i]
            add(f"{key} pairs {kind}", t[off], r["pairs"], 0, dec)
            se_d = (1 + r["D"]) * r["SD"] / (r["E"] * math.sqrt(NPERM))
            se_z = math.sqrt((1 + r["z"] ** 2 / 2) / NPERM)
            for field, s, own, se in (("D", t[off + 1], r["D"], se_d), ("z", t[off + 2], r["z"], se_z)):
                tol = 4 * math.sqrt(2) * se + half(s)
                add(f"{key} {field} {kind}", s, own, tol, dec)
                value[key, f"{field} {kind}"] = (own, tol - half(s))
        bp, pp = res["BP"], res["PP"]
        ratio = bp["D"] / pp["D"]
        se = [(1 + x["D"]) * x["SD"] / (x["E"] * math.sqrt(NPERM)) / x["D"] for x in (bp, pp)]
        tol = 4 * math.sqrt(2) * abs(ratio) * math.hypot(*se) + half(t[6])
        add(f"{key} ratio", t[6], ratio, tol, True)
        value[key, "ratio"] = (ratio, tol - half(t[6]))

    gates, calls = {}, {}
    for name, t in CONTROL.items():
        c = data[f"{loader} {name} controls"]
        pz, pr, sz = c["pseudo_z"], c["pseudo_ratio"], c["shuffled_z"]
        for label, s, xs in (("pseudo median z", t[0], pz), ("pseudo median ratio", t[2], pr),
                             ("shuffled median z", t[3], sz)):
            se = 1.2533 * statistics.stdev(xs) / math.sqrt(NDRAW)
            add(f"{name} {label}", s, statistics.median(xs), 4 * math.sqrt(2) * se + half(s), True)
        shares = []
        for label, s, hits in (("pseudo share z>=3", t[1], sum(x >= 3 for x in pz)),
                               ("shuffled share |z|<3", t[4], sum(abs(x) < 3 for x in sz))):
            own, th = hits / NDRAW, round(float(s) * NDRAW)
            if own in (0, 1) or th in (0, NDRAW):
                p = (th + hits + 1) / (2 * NDRAW + 2)
            else:
                p = own
            add(f"{name} {label}", s, own, 4 * math.sqrt(2 * p * (1 - p) / NDRAW) + half(s), True)
            shares.append(own)
        gates[name] = "pass" if shares[0] >= .8 and shares[1] >= .95 else "control-failed"
        add(f"{name} control", "pass", gates[name], 0, True)
        r = data[f"{loader} {name} AB"]
        if gates[name] != "pass":
            calls[name] = "control-failed"
        elif r["BP"]["z"] >= 3 and r["BP"]["D"] >= .5 * r["PP"]["D"]:
            calls[name] = "same letter"
        else:
            calls[name] = "distinct" if r["BP"]["z"] < 2 else "undecided"
        add(f"{name} call", "same letter", calls[name], 0, True)
    verdict = calls["ZL"] if calls["ZL"] == calls["IT"] else "undecided"
    add("verdict", "same letter", verdict, 0, True)

    for key, field, s in F445:
        own, tol = value[key, field]
        add(f"F445 {key} {field}", s, own, tol + half(s), True)
    for label, lo, hi, col in (("pseudo share", "0.92", "0.96", 1), ("shuffled share", "0.98", "1.00", 4)):
        for name, s in (("ZL", lo if col == 1 else lo), ("IT", lo if col == 1 else hi)):
            s = CONTROL[name][col]
            row = next(r for r in rows if r[0].startswith(f"{name} {label}"))
            rows.append((f"F445 {name} {label}", s) + row[2:])

    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(("name", "T412c", "recount", "tolerance", "deciding", "pass"))
    w.writerows(rows)

main()
