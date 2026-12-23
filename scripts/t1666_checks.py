"""Final comparison: the blind rows set beside the recount under the reviewed code's conventions.

usage: t1666_checks.py <outdir>
"""
import csv, math, sys

out = sys.argv[1]


def read(name):
    with open(f"{out}/{name}", newline="") as f:
        return list(csv.DictReader(f))


R_POWER = lambda se: sum(0.5 * (1 + math.erf((s * 0.07 / se - 1.96) / math.sqrt(2))) for s in (1, -1))
fits = {(r["file"], r["lines"], r["pages"], r["fit"], r["value"]): float(r["recount"])
        for r in read("aligned.csv")}
counts = {r["arm"]: r for r in read("aligned_counts_1659.csv")}
draws = read("aligned_arms_1647.csv")
power = {}
for arm, v in (("planted_c", "c"), ("planted_g", "g")):
    ends = {key: [float(r["recount"]) for r in draws if r["arm"] == arm and r["value"] == f"{v}_{key}"]
            for key in ("low", "high")}
    power[arm] = R_POWER(sum(h - l for l, h in zip(ends["low"], ends["high"])) / 3.92 / 20)


def main_fit(value, file="GC2a", lines="all lines", fit="pooled"):
    return fits[file, lines, "all", fit, value]


final = {
    "power planted_c": power["planted_c"], "power planted_g": power["planted_g"],
    "planted_c b_c excludes 0": int(counts["planted_c"]["c_recount"]),
    "planted_g b_g excludes 0": int(counts["planted_g"]["g_recount"]),
    "GC2a b_c": main_fit("b_c"), "GC2a b_c low": main_fit("c_low"), "GC2a b_c high": main_fit("c_high"),
    "GC2a b_g": main_fit("b_g"), "GC2a b_g low": main_fit("g_low"), "GC2a b_g high": main_fit("g_high"),
    "GC2a without first lines b_c": main_fit("b_c", lines="without first lines"),
    "GC2a t/k b_c": main_fit("b_c", fit="t"), "GC2a t/k b_g": main_fit("b_g", fit="t"),
    "IT2a b_c": main_fit("b_c", file="IT2a"), "IT2a b_g": main_fit("b_g", file="IT2a"),
}
rows = []
for r in read("blind.csv"):
    if r["deciding"] != "yes":
        continue
    name, target = r["number"], r["t1659"]
    if name == "call":
        value, ok = r["recount"], r["recount"] == target
    else:
        v = final[name]
        places = 0 if "." not in target else len(target.split(".")[1])
        # draw-based rows are equal draw for draw here, so every row is held to the printed digits
        value = f"{v:+.{places}f}" if target[0] in "+-" else f"{v:.{places}f}"
        value = value.replace("0.", ".", 1) if target.lstrip("+-").startswith(".") else value
        ok = value == target
    cause, where = "", ""
    if r["result"] == "fail":
        cause = "blind loader kept words with a native ! (v101 sh shape)"
        where = "scripts/t1642.py:48 (reviewed); scripts/t1666_recount.py:55 (recount)"
    rows.append([name, target, r["recount"], r["tolerance"], r["result"], value,
                 "pass" if ok else "fail", cause, where])
with open(f"{out}/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["number", "t1659", "blind", "tolerance", "blind_result", "under_their_conventions",
                "final_result", "cause", "file_line"])
    w.writerows(rows)
print(len(rows), sum(x[6] == "pass" for x in rows), sum(x[4] == "fail" for x in rows))
