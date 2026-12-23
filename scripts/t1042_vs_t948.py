import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1042_recount as rc

CAT = {"absent": "missing"}

def main():
    rc.lower_priority()
    out, data, wt = sys.argv[1], sys.argv[2], sys.argv[3]
    reviewed = len(sys.argv) > 4 and sys.argv[4] == "reviewed"
    if reviewed:
        rc.CONF.update(il_high_unit=False, il_ws_removed=True, il_trail_all=True, il_dot_unreadable=False,
                       il_eq_unreadable=True, zl_sep_concat=True, zl_lig_braces=True, zl_tags=True)
    zlpos = rc.zl_positions(rc.read_zl(os.path.join(data, "ivtff", "ZL3b-n.txt")))
    ed = {n: rc.read_il(os.path.join(data, "t1042_e", fn)) for n, fn, h in rc.EDS}
    mine = {}
    for n in ed:
        for w in sorted({k[2] for k in ed[n]}):
            for pg in rc.PAGES:
                for p in zlpos[pg]:
                    cls, val, iln = rc.il_class(ed[n], pg, p["key"], w)
                    nrec = len(ed[n].get((pg, p["key"], w), []))
                    m, e = p["zl_cls"], cls
                    comp = int(m == "plain" and e == "plain")
                    agree = int(comp and val == p["zl"])
                    lit = int(m in ("plain", "high", "other") and e in ("plain", "high", "other"))
                    lit_eq = int(lit and val == p["zl"])
                    mine[(n, w, pg, p["key"])] = (p["zl_num"], p["p_num"], m, CAT.get(e, e), nrec, comp, agree, lit, lit_eq)
    ref = {}
    path = os.path.join(wt, "results", "t948", "positions.csv")
    with open(path, newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            ref[(r["edition"], r["code"], r["page"], int(r["ordinal"]))] = (
                int(r["label_locus"]), int(r["P_locus"]), r["modern"], r["early"], int(r["records"]),
                int(r["comparable"]), int(r["agree"]), int(r["literal_eligible"]), int(r["literal_equal"]), i)
    rows = []
    empty = 0
    # T948 lists every witness found in an edition; keys absent here mean a witness only I or only it holds
    for k in sorted(set(mine) | set(ref)):
        a, b = mine.get(k), ref.get(k)
        if a is None and b is not None and b[4] == 0 and b[3] == "missing":
            empty += 1
        elif a is None or b is None:
            rows.append(["only-in-" + ("t1042" if b is None else "t948"), k, a, b, f"results/t948/positions.csv:{b[9]}" if b else ""])
        elif a != b[:9]:
            rows.append(["differs", k, a, b[:9], f"results/t948/positions.csv:{b[9]}"])
    with open(os.path.join(out, "vs_t948_reviewed.csv" if reviewed else "vs_t948.csv"), "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "edition/witness/page/ordinal", "t1042", "t948", "case"])
        w.writerows(rows)
    print("reviewed conventions" if reviewed else "blind conventions"); print("keys mine", len(mine), "ref", len(ref), "all-missing rows only in t948 (witness has no column record)", empty, "differences", len(rows))
    for r in rows[:10]: print(r)
    # summary file
    sref = {}
    with open(os.path.join(wt, "results", "t948", "summary.csv"), newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            sref[(r["edition"], r["code"], r["page"])] = (int(r["zl_plain"]), int(r["comparable"]), int(r["agree"]), i)
    bad = 0
    pooled = {}
    for (n, wv, pg, key), v in mine.items():
        pass
    from collections import Counter
    agg = {}
    for (n, wv, pg, key), v in mine.items():
        c = agg.setdefault((n, wv, pg), [0, 0, 0])
        c[0] += v[2] == "plain"; c[1] += v[5]; c[2] += v[6]
        c = agg.setdefault((n, wv, "both"), [0, 0, 0])
        c[0] += v[2] == "plain"; c[1] += v[5]; c[2] += v[6]
    for k, b in sorted(sref.items()):
        a = agg.get(k)
        if a is None:
            if b[:3] != (b[0], 0, 0): bad += 1; print("summary nonzero for absent", k, b)
            continue
        if tuple(a) != b[:3]:
            bad += 1; print("summary differs", k, a, b)
    print("summary rows", len(sref), "bad", bad)
main()
