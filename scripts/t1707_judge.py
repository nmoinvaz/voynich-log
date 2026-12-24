"""T1707: judge recount outputs against T1286 README targets; writes blind.csv.
usage: python3 t1707_judge.py RESULT_DIR OUT_CSV
"""
import csv
import math
import sys

res, outp = sys.argv[1], sys.argv[2]


def rd(name):
    with open(f"{res}/{name}", newline="") as fh:
        return list(csv.DictReader(fh))


def pooled_ok(ht, nt, ho, no):
    pbar = (ht + ho + 1) / (nt + no + 2)
    se = math.sqrt(pbar * (1 - pbar) / nt), math.sqrt(pbar * (1 - pbar) / no)
    tol = 4 * math.sqrt(se[0] ** 2 + se[1] ** 2) + 0.5 / min(nt, no)
    diff = abs(ht / nt - ho / no)
    return diff <= tol, diff, tol


rows = []


def add(rid, deciding, what, target, mine, tol, ok, where):
    rows.append((rid, "yes" if deciding and not what.startswith("delete") else "no", what, target, mine, tol, "pass" if ok else "fail", where))


T_ELIG = dict(A=3, B=3, C=4, D=4, E=4, F=4, G=4, H=0, O=1, Q=2)
T_OTH = dict(A=18, B=18, C=24, D=12, E=8, F=4, G=12, H=0, O=0, Q=0)
T_MAT = dict(A=3, B=2, C=3, D=2, E=1, F=0, G=2)
cnt = rd("counts.csv")
ctx = rd("context.csv")
sc = {(r["loader"], r["reading"]): r for r in rd("scores.csv")}
for loader in ("retain", "delete"):
    for reading in ("ZL3b", "IT2a"):
        tag = f"{loader}/{reading}"
        c = {r["quire"]: r for r in cnt if r["loader"] == loader and r["reading"] == reading}
        for rid, tgt, key in (("C1", T_ELIG, "eligible_conj"), ("C2", T_OTH, "other_pairs"), ("C3", T_MAT, "matched_conj")):
            for q in sorted(tgt):
                ln = [i + 2 for i, r in enumerate(cnt) if r["loader"] == loader and r["reading"] == reading and r["quire"] == q][0]
                mine = int(c[q][key])
                add(rid, True, f"{tag} quire {q} {key}", tgt[q], mine, "exact", mine == tgt[q], f"counts.csv:{ln}")
            others = [q for q in c if q not in tgt and int(c[q][key]) != 0]
            add(rid, True, f"{tag} quires outside the table with {key}>0", "none", ",".join(others) or "none", "exact", not others, "counts.csv")
            tot = sum(int(c[q][key]) for q in c)
            add(rid, True, f"{tag} total {key}", sum(tgt.values()), tot, "exact", tot == sum(tgt.values()), "counts.csv")
        s = {r["what"]: r for r in ctx if r["loader"] == loader and r["reading"] == reading and r["value1"] == "summary"}
        sm = {r["value2"] and r["what"]: r for r in ctx}
        def get(name):
            for i, r in enumerate(ctx):
                if r["loader"] == loader and r["reading"] == reading and r["what"] == "summary" and r["value1"] == name:
                    return r["value2"], i + 2
        for rid, name, tgt in (("C5", "eligible_leaves", 60), ("C6", "unmatched", 16), ("C4", "pool_union_distinct", 37), ("C4s", "pool_size_sum", 37)):
            v, ln = get(name)
            add(rid, rid != "C4s", f"{tag} {name}", tgt, v, "exact", int(v) == tgt, f"context.csv:{ln}")
        v, ln = get("matched_hand_lang")
        add("C7", True, f"{tag} matched hand and language", "H1LA", v, "exact", v == "H1LA", f"context.csv:{ln}")
        r = sc[(loader, reading)]
        tD = {"ZL3b": 0.0678697697, "IT2a": 0.0686256004}[reading]
        add("D1" if reading == "ZL3b" else "D2", True, f"{tag} D", tD, r["D"], "5e-11", abs(float(r["D"]) - tD) <= 5e-11 + 1e-15, "scores.csv")
        ok, d, tol = pooled_ok(0, 20000, int(r["upper_hits"]), 20000)
        add("P1", True, f"{tag} upper hits of 20000", 0, r["upper_hits"], f"share {tol:.2e}", ok, "scores.csv")
        ok, d, tol = pooled_ok(20000, 20000, int(r["lower_hits"]), 20000)
        add("P2", True, f"{tag} lower hits of 20000", 20000, r["lower_hits"], f"share {tol:.2e}", ok, "scores.csv")
        pu = float(r["upper_p"]); pl = float(r["lower_p"])
        add("P3", True, f"{tag} upper p, lower p", "1/20001, 1", f"{pu:.6g}, {pl:.6g}", "follows P1,P2", abs(pu - 1 / 20001) < 1e-12 and pl == 1, "scores.csv")
        tpos = {"ZL3b": 9, "IT2a": 10}[reading]
        add("A1", False, f"{tag} positive contrasts of 13", tpos, r["positive"], "exact", int(r["positive"]) == tpos, "scores.csv")
        tm = {"ZL3b": 0.0499026001, "IT2a": 0.0454500237}[reading]
        add("A2", False, f"{tag} max pseudo-D", tm, r["max_pseudoD"], "5e-11", abs(float(r["max_pseudoD"]) - tm) <= 5e-11 + 1e-15, "scores.csv")
        add("A3", False, f"{tag} max pseudo-D below D", "yes", "yes" if float(r["max_pseudoD"]) < float(r["D"]) else "no", "exact", float(r["max_pseudoD"]) < float(r["D"]), "scores.csv")
for i, g in enumerate(rd("gate.csv")):
    ok, d, tol = pooled_ok(20, 20, int(g["detections"]), 20)
    add("G1" if g["reading"] == "ZL3b" else "G2", True, f"{g['loader']}/{g['reading']} gate detections of 20", 20, g["detections"], f"share {tol:.3f}", ok, f"gate.csv:{i+2}")
    add("G3", True, f"{g['loader']}/{g['reading']} gate pass (>=16/20)", "pass", "pass" if g["pass"] == "1" else "fail", "exact", g["pass"] == "1", f"gate.csv:{i+2}")
for loader in ("retain", "delete"):
    call = all(float(sc[(loader, rdg)]["D"]) > 0 and float(sc[(loader, rdg)]["upper_p"]) < 0.01 for rdg in ("ZL3b", "IT2a"))
    add("V", True, f"{loader} call: D>0 and upper p<.01 both readings", "supported", "supported" if call else "not supported", "follows", call, "scores.csv")

with open(outp, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow("id deciding what target mine tolerance result where".split())
    w.writerows(rows)
