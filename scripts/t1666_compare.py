"""Set T1659's printed numbers against own.json under plan.md's tolerances. usage: <outdir>"""
import csv, json, math, sys

out = sys.argv[1]
own = json.load(open(f"{out}/own.json"))
gc, it = own["GC2a"]["fits"], own["IT2a"]["fits"]
arms = own["arm_summary"]
rows = []


def add(deciding, name, target, value, tol, digits):
    ok = abs(value - float(target)) <= tol + 1e-12
    rows.append([deciding, name, target, f"{value:+.{digits}f}" if target[0] in "+-" else
                 f"{value:.{digits}f}", f"{tol:.{digits}f}", "pass" if ok else "fail"])


def half(target):
    return 0.5 * 10 ** -len(target.split(".")[1]) if "." in target else 0.5


def exact(deciding, name, target, value):
    add(deciding, name, target, value, half(target), len(target.split(".")[1]) + 1)


def end(deciding, name, target, slope, key):
    seq = slope["sd"] * math.sqrt(0.025 * 0.975 / 1000) / 0.05844
    add(deciding, name, target, slope[key], 4 * math.sqrt(2) * seq + half(target), 4)


def count(deciding, name, target, value):
    t = int(target)
    if t in (0, 20) or value in (0, 20):
        p = (t + value + 1) / 42
        se = math.sqrt(2 * p * (1 - p) / 20)
    else:
        se = math.sqrt(sum(h / 20 * (1 - h / 20) / 20 for h in (t, value)))
    add(deciding, name, target, value, 20 * 4 * se + 0.5, 0)


for name, target in (("planted_c", ".9988"), ("planted_g", ".9922")):
    p = own["power"][name]
    se = p["se"]
    h = 1e-7

    def P(s):
        phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
        return phi(0.07 / s - 1.96) + phi(-0.07 / s - 1.96)

    tol = 4 * math.sqrt(2) * abs(P(se + h) - P(se - h)) / (2 * h) * p["se_of_mean"] + half(target)
    add("yes", f"power {name}", target, p["power"], tol, 4)
count("yes", "planted_c b_c excludes 0", "20", arms["1659:planted_c"]["c"]["excl"])
count("yes", "planted_g b_g excludes 0", "20", arms["1659:planted_g"]["g"]["excl"])
for v, b, lo, hi in (("c", "+.0690", "+.0398", "+.1023"), ("g", "-.0109", "-.0478", "+.0276")):
    exact("yes", f"GC2a b_{v}", b, gc["all"][v]["b"])
    end("yes", f"GC2a b_{v} low", lo, gc["all"][v], "lo")
    end("yes", f"GC2a b_{v} high", hi, gc["all"][v], "hi")
exact("yes", "GC2a without first lines b_c", "+.0488", gc["nofirst"]["c"]["b"])
exact("yes", "GC2a t/k b_c", "-.085", gc["t/k"]["c"]["b"])
exact("yes", "GC2a t/k b_g", "-.118", gc["t/k"]["g"]["b"])
exact("yes", "IT2a b_c", "+.0674", it["all"]["c"]["b"])
exact("yes", "IT2a b_g", "-.0174", it["all"]["g"]["b"])
call_c = gc["all"]["c"]["lo"] > 0 and gc["all"]["g"]["lo"] <= 0 <= gc["all"]["g"]["hi"]
gates = (all(own["power"][n]["power"] >= 0.97 for n in ("planted_c", "planted_g"))
         and arms["1659:planted_c"]["c"]["excl"] >= 18 and arms["1659:planted_g"]["g"]["excl"] >= 18)
call = "supported" if gates and call_c else "control-failed" if not gates else "not supported"
rows.append(["yes", "call", "supported", call, "same", "pass" if call == "supported" else "fail"])

for name, label, targets in (
        ("ch/sh", "GC2a ch/sh", "+.2290 +.1657 +.2938 +.0419 -.0235 +.1111"),
        ("o/qo", "GC2a o/qo", "+.0598 +.0036 +.1160 +.0388 -.0323 +.1103"),
        ("t/k", "GC2a t/k", "-.0849 -.1486 -.0142 -.1184 -.1890 -.0525"),
        ("nofirst", "GC2a without first lines", "+.0488 +.0079 +.0948 -.0093 -.0538 +.0327"),
        ("A", "GC2a Currier A", "+.1992 +.1363 +.2609 -.0521 -.1093 +.0168"),
        ("B", "GC2a Currier B", "+.0451 +.0100 +.0818 -.0068 -.0476 +.0354"),
        ("IT2a", "IT2a", "+.0674 +.0353 +.0998 -.0174 -.0579 +.0198")):
    s = it["all"] if name == "IT2a" else gc[name]
    t = targets.split()
    for v, part in (("c", t[:3]), ("g", t[3:])):
        exact("no", f"{label} b_{v} (4 places)", part[0], s[v]["b"])
        end("no", f"{label} b_{v} low", part[1], s[v], "lo")
        end("no", f"{label} b_{v} high", part[2], s[v], "hi")
exact("no", "GC2a o/qo without first lines b_c", "+.0442", gc["o/qo nofirst"]["c"]["b"])
exact("no", "GC2a t/k without first lines b_c", "+.0064", gc["t/k nofirst"]["c"]["b"])
for arm, mc, mg, ec, eg in (("planted_c", "+.0715", "-.0003", "20", "1"),
                            ("planted_g", "-.0030", "+.0692", "2", "20"),
                            ("null", "-.0048", "+.0045", "4", "2")):
    a = arms[f"1659:{arm}"]
    for v, mean, excl in (("c", mc, ec), ("g", mg, eg)):
        tol = 4 * math.sqrt(2) * a[v]["se"] / math.sqrt(20) + half(mean)
        add("no", f"{arm} mean b_{v}", mean, a[v]["mean_b"], tol, 4)
        count("no", f"{arm} b_{v} excludes 0", excl, a[v]["excl"])
for name, target in (("planted_c", ".01401"), ("planted_g", ".01598")):
    p = own["power"][name]
    add("no", f"T1647 {name} SE", target, p["se"],
        4 * math.sqrt(2) * p["se_of_mean"] + half(target), 5)
for name, key, target in (("ch/sh", "ch/sh", "19"), ("o/qo", "o/qo", "23"), ("t/k", "t/k", "25")):
    add("no", f"GC2a {name} twins with both forms", target, own["GC2a"]["both_forms"][key], 0, 0)
add("no", "T1642 GC2a twin rows", "14001", own["GC2a"]["t1642_rows"], 0, 0)

with open(f"{out}/blind.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["deciding", "number", "t1659", "recount", "tolerance", "result"])
    w.writerows(rows)
