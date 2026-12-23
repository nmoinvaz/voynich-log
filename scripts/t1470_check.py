"""Compare the recount with the report. Usage: t1470_check.py REPORT T412E JUDGED.json OUT.csv SUMMARY.txt"""
import csv
import json
import math
import re
import sys

DIRS = ("up", "down")
STEPS = ("0.15", "0.20", "0.30", "0.40", "0.60")
DRAWS = 20


def table_rows(path, heading):
    text = open(path, encoding="utf-8").read()
    if heading:
        text = text.split(heading, 1)[1]
    return [[c.strip() for c in ln.strip("|").split("|")] for ln in text.splitlines()
            if re.match(r"\| (ZL|IT)", ln)]


def share_tol(ht, ho, n=DRAWS):
    pt, po = ht / n, ho / n
    if pt in (0, 1) or po in (0, 1):
        pbar = (ht + ho + 1) / (2 * n + 2)
        var = 2 * pbar * (1 - pbar) / n
    else:
        var = 2 * po * (1 - po) / n
    return 4 * math.sqrt(var) + .005


def draw_tol(se, half):
    return 4 * math.sqrt(2) * se + half


rows = []


def add(name, target, own, tol, deciding, ok, note=""):
    rows.append([name, target, own, tol, "yes" if deciding else "no", "pass" if ok else "FAIL", note])


def exact(name, target, own, deciding=True, note=""):
    add(name, target, own, "exact", deciding, str(target) == str(own), note)


def near(name, target, own, tol, digits, deciding=True, note=""):
    add(name, target, f"{own:.{digits}f}", f"{tol:.3f}", deciding, abs(float(target) - own) <= tol, note)


def main():
    report, t412e, judged, out, summary = sys.argv[1:]
    cells = {(c["tr"], c["glyph"], "hands, " + c["set"]): c for c in json.load(open(judged))["cells"]}
    verdict = {}
    for r in table_rows(report, "### Controls")[:8]:
        key = tuple(r[:3])
        c = cells[key]
        name = " ".join(key).replace(",", "")
        hits_t = round(float(r[3]) * DRAWS)
        near(f"{name} negative share", r[3], c["neg"]["hits"] / DRAWS, share_tol(hits_t, c["neg"]["hits"]), 2)
        sstar_o, sstar_t, flips = {}, {}, {d: [] for d in DIRS}
        cols = iter(r[4:14])
        for d in DIRS:
            for s in STEPS:
                m = re.match(r"([\d.]+) \(O/E ([\d.]+)\)", next(cols))
                o = c[f"{d} {s}"]
                ht, po = round(float(m[1]) * DRAWS), o["hits"] / DRAWS
                tol = share_tol(ht, o["hits"])
                near(f"{name} {d} {s} share", m[1], po, tol, 2)
                near(f"{name} {d} {s} planted O/E", m[2], o["oe"], draw_tol(o["oe_se"], .005), 3)
                if po >= .8:
                    sstar_o.setdefault(d, s)
                if ht >= 16:
                    sstar_t.setdefault(d, s)
                if (ht >= 16) != (po >= .8):
                    flips[d].append((s, abs(float(m[1]) - po) <= tol))
        printed = dict(zip(DIRS, r[14].split(" / ")))
        for d in DIRS:
            own = sstar_o.get(d, "-")
            want = printed[d] if printed[d] == "-" else f"{float(printed[d]):.2f}"
            flipped = flips[d]
            ok = own == want or (bool(flipped) and all(within for _, within in flipped))
            note = "" if own == want else "share crosses .80 within tolerance at s " + " ".join(s for s, _ in flipped)
            add(f"{name} s* {d}", want, own, "call", True, ok, note)
        neg_ok_t, neg_ok_o = hits_t >= 18, c["neg"]["hits"] >= 18
        passed = "pass" if neg_ok_o and len(sstar_o) == 2 else "FAIL"
        within = all(w for d in DIRS for _, w in flips[d]) and (
            neg_ok_t == neg_ok_o or abs(float(r[3]) - c["neg"]["hits"] / DRAWS) <= share_tol(hits_t, c["neg"]["hits"]))
        add(f"{name} control gate", r[15], passed, "call", True, r[15] == passed or within,
            "" if r[15] == passed else "differs by draws within tolerance")
        c["passed"] = r[15] if within else passed
        c["sstar"], c["sstar_t"] = sstar_o, sstar_t
    for r in table_rows(report, "### Voynich"):
        key = tuple(r[:3])
        c = cells[key]
        v = c["voynich"]
        name = " ".join(key).replace(",", "")
        near(f"{name} z", r[3], v["z"], draw_tol(v["z_se"], .05), 2)
        exact(f"{name} pages", r[4], v["pages"])
        exact(f"{name} tokens", r[5], v["tokens"])
        exact(f"{name} O/E per hand", r[6], " ".join(f"{h}:{x:.2f}" for h, x in v["oe"].items()))
        m = re.match(r"hand 3 O/E ([\d.]+) to ([\d.]+)", r[7])
        if m:
            for d, target in zip(("down", "up"), m.groups()):
                s = c["sstar_t"][d]
                o = c[f"{d} {s}"]
                note = "" if c["sstar"].get(d) == s else f"read at the report's s* {s}; own s* {c['sstar'].get(d)}"
                near(f"{name} bound {d}", target, o["oe"], draw_tol(o["oe_se"], .005), 3, note=note)
        else:
            exact(f"{name} bound", r[7], "-" if c["passed"] == "FAIL" else "bound")
        reading = ("hand habit" if v["z"] >= 5 else
                   "no hand habit as large as the bound" if v["z"] < 3 else "undecided")
        exact(f"{name} reading", r[8], reading)
        verdict[key] = reading
    line = re.search(r"^Verdict: (.*)\.$", open(report, encoding="utf-8").read(), re.M)[1]
    for part in line.split("; "):
        label, want = part.split(": ")
        g, nm = label.split(" ", 1)
        if "FAIL" in (cells["ZL", g, nm]["passed"], cells["IT", g, nm]["passed"]):
            own = "control-failed"
        else:
            a, b = verdict["ZL", g, nm], verdict["IT", g, nm]
            own = a if a == b else "undecided"
        exact(f"verdict {label}", want, own)

    cell = lambda t, g, s="all B": cells[t, g, "hands, " + s]
    for t, want in (("ZL", "-0.8"), ("IT", "-0.9")):
        v = cell(t, "i")["voynich"]
        near(f"F461 {t} i z", want, v["z"], draw_tol(v["z_se"], .05), 2)
        add(f"F461 {t} hands 2 and 3 do not differ in i (z < 3)", "z < 3", f"{v['z']:.2f}", "call", True, v["z"] < 3)
        v = cell(t, "e")["voynich"]
        near(f"F461 {t} e z", "8.9", v["z"], draw_tol(v["z_se"], .05), 2)
    for t, d, s, want in (("ZL", "down", "0.15", ".93"), ("IT", "down", "0.15", ".94"),
                          ("ZL", "up", "0.20", "1.05"), ("IT", "up", "0.20", "1.05")):
        o = cell(t, "i")[f"{d} {s}"]
        near(f"F461 {t} i detection bound {d}", want, o["oe"], draw_tol(o["oe_se"], .005), 3)
        pct = abs(o["oe"] - 1) * 100
        add(f"F461 {t} i difference {d}, percent", "5 to 7", f"{pct:.1f}", f"{draw_tol(o['oe_se'], .005) * 100:.1f}", True,
            5 - draw_tol(o["oe_se"], .005) * 100 <= pct <= 7 + draw_tol(o["oe_se"], .005) * 100)
    for t in ("ZL", "IT"):
        for g in "ei":
            for d, s in (("up", "0.20"), ("down", "0.15")):
                o = cell(t, g)[f"{d} {s}"]
                po = o["hits"] / DRAWS
                add(f"F461 {t} {g} all-B plant passes at {s} {d}", ">= .80", f"{po:.2f}", "call", True,
                    po >= .8 or .8 - po <= share_tol(16, o["hits"]))
            c = cell(t, g, "herbal B")
            add(f"F461 {t} {g} herbal B control fails for lack of power", "negative passes, no s* one side",
                f"negative {c['neg']['hits'] / DRAWS:.2f}, s* {sorted(c['sstar'])}", "call", True,
                c["passed"] == "FAIL" and c["neg"]["hits"] >= 18 and len(c["sstar"]) < 2)

    for r in table_rows(t412e, None):
        m = re.match(r"(ZL|IT) B$", r[0])
        if not m or r[2] not in ("hands, all B", "hands, herbal B"):
            continue
        v = cells[m[1], r[1], r[2]]["voynich"]
        name = f"T412e {m[1]} {r[1]} {r[2]}".replace(",", "")
        near(f"{name} z", r[3], v["z"], draw_tol(v["z_se"], .05), 2, False)
        exact(f"{name} pages", r[4], v["pages"], False)
        exact(f"{name} tokens", r[5], v["tokens"], False)
        exact(f"{name} O/E per hand", r[6], " ".join(f"{h}:{x:.2f}" for h, x in v["oe"].items()), False)

    with open(out, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "T419e", "recount", "tolerance", "deciding", "pass", "note"])
        w.writerows(rows)
    with open(summary, "w") as fh:
        for flag in ("yes", "no"):
            sub = [r for r in rows if r[4] == flag]
            fh.write(f"deciding={flag}: {len(sub)} rows, {sum(r[5] == 'FAIL' for r in sub)} failing\n")
        for r in rows:
            if r[5] == "FAIL" or r[6]:
                fh.write(" | ".join(map(str, r)) + "\n")


main()
