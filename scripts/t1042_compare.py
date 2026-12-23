import sys, os, re, gzip, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1042_recount as rc

TOGGLES = [
    ("il_high_unit", False, "interlinear `{&NNN}` is a comment, not a high-code unit (reviewed code removes every `{..}`)"),
    ("il_ws_removed", True, "interlinear body whitespace removed before reading units"),
    ("il_trail_all", True, "strip every trailing `-` and `=`, not one"),
    ("il_dot_unreadable", False, "internal `.` or `,` is a word break outside the sign (sign becomes multi-unit), not unreadable"),
    ("il_eq_unreadable", True, "internal `=` is unreadable like `-`"),
    ("zl_sep_concat", True, "ZL L0 words joined across `.` and `,`"),
    ("zl_lig_braces", True, "ZL `{..}` braces dropped, contents kept"),
    ("zl_tags", True, "ZL `<@..>` tags removed"),
]

def run(data):
    zlpos = rc.zl_positions(rc.read_zl(os.path.join(data, "ivtff", "ZL3b-n.txt")))
    ed = {n: rc.read_il(os.path.join(data, "t1042_e", fn)) for n, fn, h in rc.EDS}
    head, table = {}, {}
    for n in ed:
        for w in sorted({k[2] for k in ed[n]}):
            r, rows = rc.score(zlpos, ed[n], w)
            for pg in rc.PAGES:
                c = r[pg]
                table[(n, w, pg)] = (c["plain"], c["comp"], c["agree"], c["lit_n"], c["lit_eq"],
                                     tuple(sorted(c["cls"].items())))
            if (n, w) == ("E6", "F"):
                head = {pg: (r[pg]["plain"], r[pg]["comp"], r[pg]["agree"]) for pg in rc.PAGES}
    return head, table

def main():
    rc.lower_priority()
    out, data = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    base = dict(rc.CONF)
    bh, bt = run(data)
    rows = [["base (blind pass)", "", str(bh), 0, ""]]
    def apply(sets):
        rc.CONF.clear(); rc.CONF.update(base); rc.CONF.update(sets)
    for k, v, why in TOGGLES:
        apply({k: v})
        h, t = run(data)
        diff = [f"{a}/{b}/{c}" for (a, b, c) in t if t[(a, b, c)] != bt[(a, b, c)]]
        rows.append([k + "=" + str(v), why, str(h), len(diff), ";".join(diff[:12])])
    apply({k: v for k, v, _ in TOGGLES})
    h, t = run(data)
    diff = [f"{a}/{b}/{c}" for (a, b, c) in t if t[(a, b, c)] != bt[(a, b, c)]]
    rows.append(["all reviewed conventions", "every toggle above at once", str(h), len(diff), ";".join(diff[:12])])
    apply({})
    # locator coverage: historical lines that look like column records on the two pages but are not matched
    miss = []
    for n, fn, hsh in rc.EDS:
        with gzip.open(os.path.join(data, "t1042_e", fn), "rt", encoding="latin-1") as f:
            for i, line in enumerate(f, 1):
                if re.match(r"<(f49v|f76r)\.L", line) and not re.match(r"<(f49v|f76r)\.L\.(\d+);(\w)>", line):
                    miss.append(f"{n}:{i}")
    rows.append(["unmatched column locators", "lines beginning <f49v.L or <f76r.L that the reader skips", "", len(miss), ";".join(miss[:12])])
    with open(os.path.join(out, "toggles.csv"), "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["toggle", "meaning", "E6_F_plain_comparable_agree_per_page", "witness_rows_changed", "first_rows_changed"])
        w.writerows(rows)
    for r in rows: print(r)

main()
