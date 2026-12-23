"""T1278 stage 1: blind pair counts for every T380 table row. usage: t1278_counts.py IVTFF_DIR OUT_CSV"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1278_parse as P

ivtff, out = sys.argv[1], sys.argv[2]
rows = []
for ed, f in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
    pages = P.parse_file(os.path.join(ivtff, f))
    for lab, langs in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",))):
        o = P.pairs_from(pages, langs)
        for kind, key in (("line break", "lb"), ("plant stem", "stem")):
            rows.append((ed, lab, "all", kind, len(o[key])))
            rows.append((ed, lab, "unmarked", kind, len(P.unmarked(o[key]))))
        rows.append((ed, lab, "all", "in-line", len(o["inline"])))
        rows.append((ed, lab, "unmarked", "in-line", len(P.unmarked(o["inline"]))))
with open(out, "w") as fh:
    fh.write("edition,text,pairs,kind,n\n")
    for r in rows:
        fh.write(",".join(map(str, r)) + "\n")
