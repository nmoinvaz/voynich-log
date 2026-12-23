#!/usr/bin/env python3
"""T1114: effect of each unstated convention on the headline counts. Usage: t1114_toggles.py DL OUT"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1114_recount as r

TESTS = [
    ("final conventions", "-", "-", {}),
    ("page has text when only paragraph words count", "reviewed reader (any locus type)", "text_any=0", dict(text_any=0)),
    ("fRos and other non f<n>r/v folios kept", "reviewed reader (f<n>[rv]<d>? only)", "page_filter=all", dict(page_filter="all")),
    ("words are [a-z]+ runs split on . , ' ? space and tags", "reviewed reader (whole tokens only)", "strict=0", dict(strict=0)),
    ("labels are L loci", "reviewed reader (type starts with L)", "label_types=LC", dict(label_types="LC")),
    ("labels are L loci", "reviewed reader (type starts with L)", "label_types=LR", dict(label_types="LR")),
    ("labels are L loci", "reviewed reader (type starts with L)", "label_types=LCR", dict(label_types="LCR")),
    ("labels are L loci", "reviewed reader (type starts with L)", "no labels", dict(label_types="")),
    ("foot takes only the last paragraph line", "reviewed reader", "foot_borrow=1", dict(foot_borrow=1)),
    ("last paragraph line must hold a word", "reviewed reader (empty lines dropped)", "skip_empty_last=0", dict(skip_empty_last=0)),
    ("words under 4 letters never match", "plan", "min_len=3", dict(min_len=3)),
    ("words under 4 letters never match", "plan", "min_len=5", dict(min_len=5)),
]

def main():
    dl, out = sys.argv[1], sys.argv[2]
    r.set_priority()
    os.makedirs(out, exist_ok=True)
    rows = []
    for conv, src, alt, d in TESTS:
        o = dict(r.OPT, **d)
        row = [conv, src, alt]
        for fn in ("ZL3b-n.txt", "IT2a-n.txt"):
            pages = r.load(dl, fn, o)[0]
            idx = r.within_idx(pages)
            F, R, D, m = r.stat_of([(r.match(pages[i]["foot"], pages[i + 1]["first"], o["min_len"]),
                                     r.match(pages[i]["first"], pages[i + 1]["foot"], o["min_len"])) for i in idx])
            row += [len(pages), len(idx), F, R, D, m]
        rows.append(row)
    r.write_csv(os.path.join(out, "unstated_effects.csv"),
                ["convention", "taken_from", "alternative", "ZL_pages", "ZL_turns", "ZL_F", "ZL_R", "ZL_D", "ZL_disc",
                 "IT_pages", "IT_turns", "IT_F", "IT_R", "IT_D", "IT_disc"], rows)
    for x in rows:
        print(x)

main()
