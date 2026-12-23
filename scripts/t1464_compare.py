"""T1464: compare the own recount with the logged T418c / T418c2 tables under plan.md's tolerances.
usage: t1464_compare.py REPORT_DIR RUN_DIR OUT_DIR   (REPORT_DIR holds t418c/t418c.md and t418c2/t418c2.md)
Writes OUT_DIR/checks.csv and OUT_DIR/summary.txt."""
import csv, math, re, sys
from pathlib import Path

rep, run, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PHI = .0584
B_OWN = B_TARGET = 2000  # target's draw count read from its code: NBOOT = 2000 in both scripts


def load(fn):
    d = {}
    for r in csv.DictReader(open(fn)):
        v = r["value"]
        try:
            v = float(v)
        except ValueError:
            pass
        d[r["key"]] = v
    return d


own = {}
for f in ("c_keep.csv", "c2_keep_ZL.csv", "c2_keep_IT2a.csv", "cplant_keep.csv"):
    own.update(load(run / f))

rows = []


def add(study, ref, name, field, target, mine, tol, deciding, note=""):
    """tol None means exact string match at printed digits (target is the printed text)."""
    if tol is None:
        ok = target == mine
        diff = ""
    else:
        t = float(target); m = float(mine)
        ok = abs(t - m) <= tol
        diff = "%.4f" % (m - t)
    rows.append([study, ref, name, field, target, mine, diff, "" if tol is None else "%.4f" % tol,
                 "pass" if ok else "FAIL", "yes" if deciding else "no", note])


def f(x, d):
    return ("%+." + str(d) + "f") % x


def endtol(sd, half):
    se = sd * math.sqrt(.025 * .975 / B_OWN) / PHI
    return 4 * math.sqrt(se * se * (B_OWN / B_TARGET) + se * se) + half


# ---------------- T418c ----------------
fn = rep / "t418c/t418c.md"
CROW = re.compile(r"^\| (.+?) \| ([AB]) \| (\d+) / (\d+) / (\d+) \| ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\) \| "
                  r"([+-][\d.]+) \| ([-\d.]+) \(([-\d.]+) to ([-\d.]+)\) \| ([+-][\d.]+) vs ([+-][\d.]+) \| (.+) \|$")
for ln, line in enumerate(open(fn, encoding="utf-8"), 1):
    m = CROW.match(line.rstrip("\n"))
    if not m:
        continue
    name, lg = m[1], m[2]
    ref = "results/t418c/t418c.md:%d" % ln
    n1, n2, n3 = m[3], m[4], m[5]
    F, Flo, Fhi, Sh, R, Rlo, Rhi, S2, F2, verdict = m.groups()[5:]
    if name.startswith("Voynich"):
        mm = re.match(r"Voynich (ZL|IT2a)(, last words in m/g left out)?$", name)
        t, var = mm[1], "noMG" if mm[2] else "all"
        k = "voy|%s|%s|%s|" % (t, lg, var)
        for fld, key in (("nfull", n1), ("nshort", n2), ("nff", n3)):
            add("c", ref, name + " " + lg, fld, key, str(int(own[k + fld])), None, True)
        add("c", ref, name + " " + lg, "F", F, f(own[k + "F"], 3), None, True)
        add("c", ref, name + " " + lg, "Sh", Sh, f(own[k + "Sh"], 3), None, True)
        add("c", ref, name + " " + lg, "R", R, "%.2f" % own[k + "R"], None, True)
        add("c", ref, name + " " + lg, "S2", S2, f(own[k + "S2"], 3), None, True)
        add("c", ref, name + " " + lg, "F2", F2, f(own[k + "F2"], 3), None, True)
        add("c", ref, name + " " + lg, "F lo", Flo, own[k + "Flo"], endtol(own[k + "Fsd"], .0005), True)
        add("c", ref, name + " " + lg, "F hi", Fhi, own[k + "Fhi"], endtol(own[k + "Fsd"], .0005), True)
        add("c", ref, name + " " + lg, "R lo", Rlo, own[k + "Rlo"], endtol(own[k + "Rsd"], .005), True)
        add("c", ref, name + " " + lg, "R hi", Rhi, own[k + "Rhi"], endtol(own[k + "Rsd"], .005), True)
        add("c", ref, name + " " + lg, "reading", verdict, own[k + "verdict"], None, True)
    else:
        mm = re.match(r"Latin, (no|margin|form) plant, pour (\d+)$", name)
        plant, pour = mm[1], int(mm[2])
        k = "lat|%s|%d|" % (plant, pour)
        for fld, key in (("nfull", n1), ("nshort", n2), ("nff", n3)):
            add("c", ref, name, fld, key, str(int(own[k + fld])), None, True)
        if plant == "no":
            for fld, key, d in (("F", F, 3), ("Sh", Sh, 3), ("R", R, 2), ("S2", S2, 3), ("F2", F2, 3)):
                mine = "%.2f" % own[k + fld] if fld == "R" else f(own[k + fld], 3)
                add("c", ref, name, fld, key, mine, None, True)
            add("c", ref, name, "F lo", Flo, own[k + "Flo"], endtol(own[k + "Fsd"], .0005), True)
            add("c", ref, name, "F hi", Fhi, own[k + "Fhi"], endtol(own[k + "Fsd"], .0005), True)
            add("c", ref, name, "R lo", Rlo, own[k + "Rlo"], endtol(own[k + "Rsd"], .005), True)
            add("c", ref, name, "R hi", Rhi, own[k + "Rhi"], endtol(own[k + "Rsd"], .005), True)
            add("c", ref, name, "reading", verdict, own[k + "verdict"], None, True)
        else:
            sdF, sdS = own["%s|%d|F_sd" % (plant, pour)], own["%s|%d|Sh_sd" % (plant, pour)]
            add("c", ref, name, "F (plant draws)", F, own["%s|%d|F_mean" % (plant, pour)],
                4 * math.sqrt(2) * sdF + .0005, True, "own mean of 40 plant draws, sd %.3f" % sdF)
            if plant == "margin":
                add("c", ref, name, "Sh (unplanted lines)", Sh, f(own[k + "Sh"], 3), None, True)
            else:
                add("c", ref, name, "Sh (plant draws)", Sh, own["%s|%d|Sh_mean" % (plant, pour)],
                    4 * math.sqrt(2) * sdS + .0005, True, "own mean of 40 plant draws, sd %.3f" % sdS)

# tallies and control call
txt = open(fn, encoding="utf-8").read().splitlines()
for ln, line in enumerate(txt, 1):
    if line.startswith("Control tallies"):
        ref = "results/t418c/t418c.md:%d" % ln
        for pl, v, c in re.findall(r"(no|margin|form) plant -> (.+?): (\d+)", line):
            nt, mine = int(c), int(own.get("tally|%s|%s" % (pl, v), 0))
            pbar = (nt + mine + 1) / 22
            se = math.sqrt(10 * pbar * (1 - pbar))
            add("c", ref, "tally %s plant" % pl, v, nt, mine, 4 * math.sqrt(2) * se + .5, True)
    if line.startswith("Control tallies"):
        for pl, v in (("margin", "margin fitting"), ("form", "line-end form")):
            nt = 0 if not re.search(pl + r" plant -> " + v, line) else -1
            add("c", ref, "plants found", "%s plant read as %s (of 10)" % (pl, v), nt, int(own.get("tally|%s|%s" % (pl, v), 0)),
                4 * math.sqrt(2) * math.sqrt(10 * (1 / 22) * (21 / 22)) + .5, True, "F451: Latin plants 0/10")
    if line.startswith("Controls:"):
        ref = "results/t418c/t418c.md:%d" % ln
        add("c", ref, "controls call", "pass/FAIL", "FAIL" if "FAIL" in line else "pass", own["controls"], None, True)
    if line.startswith("- B:"):
        ref = "results/t418c/t418c.md:%d" % ln
        add("c", ref, "overall call", "B", "control-failed" if "control-failed" in line else "other", "control-failed"
            if own["controls"] == "FAIL" else "other", None, True)

# ---------------- T418c2 ----------------
fn2 = rep / "t418c2/t418c2.md"
CELL = r"([+-][\d.]+|\+nan) \((\+[\d.]+|[+-][\d.]+|\+nan) to ([+-][\d.]+|\+nan)\), (\d+)"
R2 = re.compile(r"^\| (.+?) \| " + " \\| ".join([CELL] * 3) + r" \|$")
for ln, line in enumerate(open(fn2, encoding="utf-8"), 1):
    line = line.rstrip("\n")
    m = R2.match(line)
    if m:
        name = m[1]; ref = "results/t418c2/t418c2.md:%d" % ln
        cells = {g: m.groups()[1 + 4 * i: 5 + 4 * i] for i, g in enumerate(("N", "FF", "SF"))}
        mc = re.match(r"(ZL|IT2a) ([AB]), shuffled, (\w+) plant, run 1$", name)
        if mc:
            t, lg, kind = mc.groups()
            for g in ("N", "FF", "SF"):
                mean, lo, hi, n = cells[g]
                base = "ctl|%s|%s|%s|run1|%s|" % (t, lg, kind, g)
                sdr = own["ctl|%s|%s|%s|runsd|%s" % (t, lg, kind, g)]
                add("c2", ref, name + " " + g, "lines", n, str(int(own[base + "n"])), None, False)
                sde = math.sqrt(sdr ** 2 + (own[base + "sd"]) ** 2 * 0 + 0)
                add("c2", ref, name + " " + g, "mean", mean, own[base + "mean"], 4 * math.sqrt(2) * sdr + .005, False,
                    "tol from sd across own 10 runs %.3f" % sdr)
                for fld, val in (("lo", lo), ("hi", hi)):
                    se = math.sqrt((own[base + "sd"] * math.sqrt(.024375 / B_OWN) / PHI) ** 2 + sdr ** 2)
                    add("c2", ref, name + " " + g, fld, val, own[base + fld], 4 * math.sqrt(2) * se + .005, False,
                        "tol from boot SE and run sd")
            continue
        mv = re.match(r"Voynich (ZL|IT2a) ([AB])(?:, (\S+) words)?$", name)
        if mv:
            t, lg, lab = mv.groups()
            lab = {"3-5": "3-5", "6-8": "6-8", "9-": "9-"}.get(lab, "all")
            for g in ("N", "FF", "SF"):
                mean, lo, hi, n = cells[g]
                base = "voy|%s|%s|%s|%s|" % (t, lg, lab, g)
                nn = int(own[base + "n"])
                add("c2", ref, name + " " + g, "lines", n, str(nn), None, False)
                if int(n) == 0 or nn == 0:
                    continue
                add("c2", ref, name + " " + g, "mean", mean, f(own[base + "mean"], 2), None, False)
                for fld, val in (("lo", lo), ("hi", hi)):
                    add("c2", ref, name + " " + g, fld, val, own[base + fld], endtol(own[base + "sd"], .005), False)
    if line.startswith("Runs recovering"):
        ref = "results/t418c2/t418c2.md:%d" % ln
        for t, lg, kind, c in re.findall(r"(ZL|IT2a) ([AB]) (\w+) (\d+)", line):
            nt, mine = int(c), int(own["ctl|%s|%s|%s|recovered" % (t, lg, kind)])
            pbar = (nt + mine + 1) / 22
            se = math.sqrt(10 * pbar * (1 - pbar))
            add("c2", ref, "recovered %s %s %s" % (t, lg, kind), "of 10", nt, mine, 4 * math.sqrt(2) * se + .5, False)

out.mkdir(parents=True, exist_ok=True)
with open(out / "checks.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["study", "target_ref", "row", "field", "target", "own", "own_minus_target", "tolerance", "result",
                "deciding", "note"])
    w.writerows(rows)
tot = {}
for r in rows:
    key = (r[0], r[9], r[8])
    tot[key] = tot.get(key, 0) + 1
with open(out / "summary.txt", "w") as fh:
    for k in sorted(tot):
        fh.write("%s deciding=%s %s %d\n" % (k[0], k[1], k[2], tot[k]))
    for r in rows:
        if r[8] == "FAIL":
            fh.write("FAIL %s | %s | %s | target %s own %s tol %s deciding %s\n" % (r[1], r[2], r[3], r[4], r[5], r[7], r[9]))
