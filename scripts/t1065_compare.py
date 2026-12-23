"""T1065: checks, toggles and a per-key diff against T840's loci.csv. Usage: DL OUT [T840_LOCI]"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1065_recount as R

TARGETS = [
    ("zl_eligible", "ZL3b eligible label words", 1072, lambda s, sc, sa: s["all"]["a"]),
    ("it_eligible", "IT2a eligible label words", 945, lambda s, sc, sa: s["all"]["b"]),
    ("keys_total", "label keys", 1028, lambda s, sc, sa: s["all"]["keys"]),
    ("keys_identical", "matched-letter keys", 645, lambda s, sc, sa: s["identical"]["keys"]),
    ("keys_missing", "missing keys", 146, lambda s, sc, sa: s["missing"]["keys"]),
    ("keys_duplicate", "duplicate keys", 0, lambda s, sc, sa: s["duplicate"]["keys"]),
    ("keys_unreadable", "empty or unreadable keys", 38, lambda s, sc, sa: s["unreadable"]["keys"]),
    ("keys_different", "different-letter keys", 199, lambda s, sc, sa: s["different"]["keys"]),
    ("D", "D, net on identical keys", -16, lambda s, sc, sa: s["D"]),
    ("net_total", "ZL minus IT", 127, lambda s, sc, sa: s["all"]["net"]),
    ("net_missing", "net missing keys", 156, lambda s, sc, sa: s["missing"]["net"]),
    ("net_unreadable", "net unreadable", -8, lambda s, sc, sa: s["unreadable"]["net"]),
    ("net_different", "net different letters", -5, lambda s, sc, sa: s["different"]["net"]),
    ("net_identical", "net identical letters", -16, lambda s, sc, sa: s["identical"]["net"]),
    ("zl_missing", "ZL words, missing", 156, lambda s, sc, sa: s["missing"]["a"]),
    ("zl_unreadable", "ZL words, unreadable", 14, lambda s, sc, sa: s["unreadable"]["a"]),
    ("it_unreadable", "IT words, unreadable", 22, lambda s, sc, sa: s["unreadable"]["b"]),
    ("zl_different", "ZL words, different", 252, lambda s, sc, sa: s["different"]["a"]),
    ("it_different", "IT words, different", 257, lambda s, sc, sa: s["different"]["b"]),
    ("zl_identical", "ZL words, identical", 650, lambda s, sc, sa: s["identical"]["a"]),
    ("it_identical", "IT words, identical", 666, lambda s, sc, sa: s["identical"]["b"]),
    ("raw_identical", "raw difference, identical", -11, lambda s, sc, sa: s["identical"]["raw"]),
    ("filter_identical", "length filter effect, identical", -5, lambda s, sc, sa: s["filter"]),
    ("keys_identical_nocomma", "identical keys without comma keys", 621, lambda s, sc, sa: sc["identical"]["keys"]),
    ("D_nocomma", "D without comma keys", -22, lambda s, sc, sa: sc["D"]),
    ("net_nocomma", "all-class net without comma keys", 105, lambda s, sc, sa: sc["all"]["net"]),
    ("D_alllocators", "D admitting both extra locators", -16, lambda s, sc, sa: sa["D"]),
    ("net_alllocators", "net admitting both extra locators", 128, lambda s, sc, sa: sa["all"]["net"]),
]

TOGGLES = [
    ("loc", "any", "locus pattern: any marker admits fRos.110 and f89v2.26"),
    ("alt", "2", "first alternative: take the second reading instead"),
    ("brk", "drop", "drawing break: remove instead of dot"),
    ("brace", "drop", "braces: remove contents too"),
    ("atnum", "drop", "@NNN; tokens: remove instead of keep"),
    ("glyph", "chsh", "glyph: ch and sh only"),
    ("glyph", "letter", "glyph: every letter"),
    ("page", "rv", "pages: only f<n>r/v pages"),
]


def metrics(dl, o):
    _, s, sc, _ = R.run(dl, o)
    sa = R.run(dl, o, admit_all=True)[1]
    return s, sc, sa


def main(argv):
    R.lower_priority()
    dl, out = argv[1], argv[2]
    t840 = argv[3] if len(argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    o = dict(R.DEFAULTS)
    s, sc, sa = metrics(dl, o)
    rows = []
    for key, name, want, f in TARGETS:
        got = f(s, sc, sa)
        rows.append([key, name, want, got, "pass" if got == want else "FAIL", ""])

    rows_s = R.run(dl, o)[0]
    sw = R.run(dl, o, swap=True)[1]
    sf = R.run(dl, o, selfcopy=True)[1]
    zero = all(sf[c]["net"] == 0 and sf[c]["a_gain"] == 0 and sf[c]["b_gain"] == 0 and sf[c]["raw"] == 0
               and sf[c]["a"] == sf[c]["b"] for c in R.CLASSES + ["all"])
    rows.append(["selfcopy_zero", "ZL against itself gives zero in every class", "all zero", "all zero" if zero else "nonzero",
                 "pass" if zero else "FAIL", ""])
    swapped = all(sw[c]["net"] == -s[c]["net"] and sw[c]["a"] == s[c]["b"] and sw[c]["b"] == s[c]["a"]
                  for c in R.CLASSES + ["all"]) and sw["D"] == -s["D"]
    rows.append(["swap_negates", "swapping ZL and IT2a negates every net", "negated",
                 "negated" if swapped else "not negated", "pass" if swapped else "FAIL", ""])

    if t840:
        t = {}
        with open(t840, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["scope"] == "T409":
                    t[(r["page"], int(r["number"]))] = r
        mine = {(r["page"], r["num"]): r for r in rows_s}
        fails = 0
        cols = [("class", "cls"), ("ZL_raw", "a_raw"), ("IT_raw", "b_raw"), ("ZL_kept", "a_elig"),
                ("IT_kept", "b_elig")]
        keys = set(t) | set(mine)
        for k in sorted(keys):
            tr, mr = t.get(k), mine.get(k)
            if tr is None or mr is None:
                fails += 1
                rows.append(["key_diff", "key %s.%s" % k, "in both", "T840" if mr is None else "mine only",
                             "FAIL", "scripts/t1065_recount.py"])
                continue
            for tc, mc in cols:
                if str(tr[tc]) != str(mr[mc]):
                    fails += 1
                    rows.append(["key_diff", "%s.%s %s" % (k[0], k[1], tc), tr[tc], mr[mc], "FAIL",
                                 "dl/ivtff/ZL3b-n.txt:%s" % mr["a_line"]])
        rows.append(["keys_vs_t840", "per-key class, raw and kept counts equal T840 loci.csv T409 rows (%d keys)" % len(keys),
                     0, fails, "pass" if fails == 0 else "FAIL", ""])

    with open(os.path.join(out, "checks.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "quantity", "expected", "observed", "verdict", "case"])
        w.writerows(rows)

    un = []
    base = (s["all"]["a"], s["all"]["b"], s["identical"]["keys"], s["D"], s["missing"]["net"],
            s["unreadable"]["net"], s["different"]["net"], s["identical"]["net"])
    un.append(["primary", "-", *base, "yes"])
    for k, v, desc in TOGGLES:
        o2 = dict(R.DEFAULTS)
        o2[k] = v
        s2, _, _ = metrics(dl, o2)
        m = (s2["all"]["a"], s2["all"]["b"], s2["identical"]["keys"], s2["D"], s2["missing"]["net"],
             s2["unreadable"]["net"], s2["different"]["net"], s2["identical"]["net"])
        un.append([desc, "%s=%s" % (k, v), *m, "yes" if m == base else "no"])
    with open(os.path.join(out, "unstated.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "toggle", "zl", "it", "identical_keys", "D", "net_missing", "net_unreadable",
                    "net_different", "net_identical", "same_as_primary"])
        w.writerows(un)
    bad = [r for r in rows if r[4] == "FAIL"]
    print("checks", len(rows), "fail", len(bad))
    for r in un:
        print(r)


if __name__ == "__main__":
    main(sys.argv)
