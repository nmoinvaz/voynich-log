"""T1489: compare final_<brace>.json with the printed T253 values. usage: t1489_checks.py REPO OUTDIR"""
import csv
import json
import math
import os
import re
import sys

REPO, OUT = sys.argv[1:3]
R = lambda f: open(os.path.join(REPO, "results", f), encoding="utf-8").read().split("\n")
t253, ctl = R("t253.md"), R("t253_control.md")
rows = []


def add(loader, row, deciding, target, own, tol, ok, where, note=""):
    rows.append([loader, row, "yes" if deciding else "no", target, own, tol, "pass" if ok else "FAIL", where if not ok else "", note])


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def find(lines, prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].startswith(prefix):
            return i
    raise KeyError(prefix)


def num(s): return float(s.strip("%x ()"))


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


def draw_ok(target_s, own, se_t, se_o):
    d = decimals(target_s)
    tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.5 * 10 ** -d
    return abs(own - float(target_s)) <= tol, tol


# printed Part 2 table
kw_names = {"Voynich A": "Voynich A", "Pliny herbal (A page sizes)": "Pliny A sizes", "Timm (A page sizes)": "Timm A sizes",
            "Voynich B": "Voynich B", "Pliny herbal (B page sizes)": "Pliny B sizes", "Timm (B page sizes)": "Timm B sizes"}
ctl_names = dict(kw_names)
i0 = find(t253, "| Voynich A |")
part2 = {}
for ln in range(i0, i0 + 8):
    c = cells(t253[ln])
    part2[c[0]] = (ln + 1, c)
ctl_rows = {}
for ln, line in enumerate(ctl):
    if line.startswith("| ") and "Text" not in line and "---" not in line:
        c = cells(line)
        ctl_rows[c[0]] = (ln + 1, c)

for loader in ("keep", "drop"):
    d = json.load(open(os.path.join(OUT, "final_%s.json" % loader)))
    add(loader, "pages >= 30 words", True, "196 (A 114, B 82)", "%d (A %d, B %d)" % (d["pages"], d["A"], d["B"]), "exact",
        (d["pages"], d["A"], d["B"]) == (196, 114, 82), "results/t253.md:3")
    ex = {}
    for name, key in kw_names.items():
        ln, c = part2[name]
        k = d["kw"][key]
        pages_t, kw_t, mean_t, exc_t = int(c[1]), int(c[2]), c[3], c[4]
        add(loader, "pages " + name, True, pages_t, k["pages"], "exact", k["pages"] == pages_t, "results/t253.md:%d" % ln)
        add(loader, "keywords " + name, True, kw_t, k["kw"], "exact", k["kw"] == kw_t, "results/t253.md:%d" % ln)
        se_o = k["sd"] / math.sqrt(k["draws"]); se_t = k["sd"] / math.sqrt(20)
        ok, tol = draw_ok(mean_t, k["mean"], se_t, se_o)
        add(loader, "permutation mean " + name, True, mean_t, "%.3f" % k["mean"], "+-%.3f (se_t %.3f, se_o %.3f)" % (tol, se_t, se_o), ok, "results/t253.md:%d" % ln)
        e_own = k["kw"] / k["mean"]; e_t = float(exc_t)
        sd_e = k["kw"] / k["mean"] ** 2 * math.sqrt(se_t ** 2 + se_o ** 2)
        tol_e = 4 * sd_e + 0.005
        add(loader, "excess " + name, True, exc_t, "%.3f" % e_own, "+-%.3f" % tol_e, abs(e_own - e_t) <= tol_e, "results/t253.md:%d" % ln)
        ex[name] = e_own
    # calls, model rows as printed
    for L in "AB":
        v, t = ex["Voynich " + L], ex["Timm (%s page sizes)" % L]
        m = float(part2["German window hybrid (%s layout)" % L][1][4])
        call = "content-like" if v >= 1.5 and v - max(t, m) >= .3 else "not content-like"
        add(loader, "call " + L, True, "not content-like", call, "rule: v>=1.5 and v-max(Timm,model)>=0.3", call == "not content-like", "results/t253.md:%d" % (find(t253, "- " + L + ":") + 1),
            "Voynich %.2f Timm %.2f model %.2f (printed)" % (v, t, m))
    # control: Timm above Voynich, both layouts
    for L in "AB":
        v, t = ex["Voynich " + L], ex["Timm (%s page sizes)" % L]
        add(loader, "control: Timm excess above Voynich " + L, True, "yes", "yes" if t > v else "no", "-", t > v, "results/t253.md:%d" % (find(t253, "- " + L + ":") + 1))
    # Pliny comparison named in the hypothesis
    for L, tag in (("A", "fewer"), ("B", "fewer")):
        pc = d["kw"]["Pliny %s sizes" % L]["kw"]; vc = d["kw"]["Voynich " + L]["kw"]
        add(loader, "hypothesis wording: Pliny makes fewer keywords, " + L, False, "fewer", "%d vs %d" % (pc, vc), "-", pc < vc, "results/t253.md:%d" % part2["Pliny herbal (%s page sizes)" % L][0],
            "T253 prints Pliny %s excess %s vs Voynich %s" % (L, part2["Pliny herbal (%s page sizes)" % L][1][4], part2["Voynich " + L][1][4]))
    # exploratory: medians by text
    for name, key in ctl_names.items():
        ln, c = ctl_rows[name]
        t = d["texts"][key]
        se_t = t["sd_block"]; se_o = t["sd_block"] / math.sqrt(20)
        ok, tol = draw_ok(c[2], t["median"], se_t, se_o)
        add(loader, "median overdispersion " + name, False, c[2], "%.3f" % t["median"], "+-%.3f" % tol, ok, "results/t253_control.md:%d" % ln)
        m = re.match(r"(.*) \(([\d.]+)\)", c[3])
        add(loader, "most variable feature name " + name, False, m[1], t["top"], "exact", m[1] == t["top"], "results/t253_control.md:%d" % ln)
        add(loader, "most variable feature value " + name, False, m[2], "%.2f" % t["top_od"], "-", abs(t["top_od"] - float(m[2])) <= 0.05 + 4 * se_t, "results/t253_control.md:%d" % ln, "tolerance 4*block sd (%.2f)" % se_t)
    # exploratory: pooled table
    pool = d["pool"]
    prows = {r["name"]: r for r in pool["rows"]}
    order = [r["name"] for r in sorted(pool["rows"], key=lambda r: -r["od"])][:22]
    i1 = find(t253, "| glyph e |")
    tnames = [cells(t253[i1 + k])[0] for k in range(22)]
    add(loader, "pooled table top-22 feature set", False, ",".join(sorted(tnames)), ",".join(sorted(order)), "exact", set(tnames) == set(order), "results/t253.md:%d" % (i1 + 1))
    add(loader, "pooled table top-22 order", False, ",".join(tnames), ",".join(order), "exact", tnames == order, "results/t253.md:%d" % (i1 + 1))
    for k in range(22):
        c = cells(t253[i1 + k]); r = prows.get(c[0])
        if r is None:
            add(loader, "row " + c[0], False, "present", "absent", "-", False, "results/t253.md:%d" % (i1 + k + 1)); continue
        bo = r["od_blocks"]; br = r["res_blocks"]
        sd_o = math.sqrt(sum((x - r["od"]) ** 2 for x in bo) / (len(bo) - 1)); sd_r = math.sqrt(sum((x - r["res"]) ** 2 for x in br) / (len(br) - 1))
        ok1, t1 = draw_ok(c[1], r["od"], sd_o, sd_o / math.sqrt(len(bo)))
        ok2, t2 = draw_ok(c[2], r["res"], sd_r, sd_r / math.sqrt(len(br)))
        add(loader, "overdispersion " + c[0], False, c[1], "%.2f" % r["od"], "+-%.2f" % t1, ok1, "results/t253.md:%d" % (i1 + k + 1))
        add(loader, "residual " + c[0], False, c[2], "%.2f" % r["res"], "+-%.2f" % t2, ok2, "results/t253.md:%d" % (i1 + k + 1))
        for j, key in ((3, "lang"), (4, "hand"), (5, "section"), (6, "quire")):
            own = round(100 * r[key])
            add(loader, "explained by %s %s" % (key, c[0]), False, c[j], "%d%%" % own, "exact", own == int(c[j].strip("%")), "results/t253.md:%d" % (i1 + k + 1))
    for key, lbl, idx in (("median_od", "median overdispersion", "4.4"), ("median_res", "median residual", "3.3")):
        bl = pool[key + "_blocks"]; m = sum(bl) / len(bl); sd = math.sqrt(sum((x - m) ** 2 for x in bl) / (len(bl) - 1))
        ok, tol = draw_ok(idx, pool[key], sd, sd / math.sqrt(len(bl)))
        add(loader, "pooled " + lbl, False, idx, "%.3f" % pool[key], "+-%.2f" % tol, ok, "results/t253.md:%d" % (find(t253, "Median overdispersion") + 1))

tf = {}
for line in open(os.path.join(OUT, "topfeat.txt")):
    a = line.rstrip("\n").split("\t")
    tf[(a[0], a[1])] = (float(a[2].split()[-1]), float(a[3].split()[-1]))
for L, ln in (("A", 3), ("B", 7)):
    e, sd_e = tf[("Voynich " + L, "glyph e")]; dd, sd_d = tf[("Voynich " + L, "glyph d")]
    tgt = {"A": 11.6, "B": 14.3}[L]
    tol = 4 * math.sqrt(sd_e ** 2 + (sd_e / math.sqrt(20)) ** 2) + 0.05
    add("keep", "glyph e overdispersion within Voynich %s (own block sd)" % L, False, tgt, "%.2f" % e, "+-%.2f" % tol, abs(e - tgt) <= tol, "results/t253_control.md:%d" % ln,
        "supersedes the crude row above; glyph d is %.2f (difference %.2f, block sd %.2f)" % (dd, e - dd, sd_e))
with open(os.path.join(OUT, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["loader", "row", "deciding", "target", "own", "tolerance", "result", "failing_case", "note"])
    w.writerows(rows)
for loader in ("keep", "drop"):
    for dec in ("yes", "no"):
        sel = [r for r in rows if r[0] == loader and r[2] == dec]
        print(loader, "deciding" if dec == "yes" else "exploratory", sum(r[6] == "pass" for r in sel), "of", len(sel))
