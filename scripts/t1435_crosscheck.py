"""Post-count check of my lines against the reviewed reader. Usage: RESEARCH_REPO DL_DIR OUTDIR"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1435_recount as rc  # noqa: E402

repo, data, out = sys.argv[1:4]
sys.argv[1:] = [repo, data, out, data]  # datatypes_screen reads argv when imported
import mx  # noqa: E402
import t101_104  # noqa: E402
import vx  # noqa: E402

vx.setup(repo, data)
mine = rc.read_lines(os.path.join(data, "ivtff", "ZL3b-n.txt"), rc.NAMED["committed"])
# the reviewed reader keeps every line with a word; edge_info then drops those under 3
theirs = [(r["lang"], r["page"], r["words"], r["line"]) for r in vx.lines()
          if r["lang"] in ("A", "B") and len(r["words"]) >= 3]
rows = ["language,my_lines,reviewed_lines,differing_lines,first_pct,last_pct"]
for language in "AB":
    a = [(p, w) for lg, p, w, _ in mine if lg == language]
    b = [(p, w) for lg, p, w, _ in theirs if lg == language]
    differ = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
    first, last = t101_104.edge_info(mx.lines(mx.voynich_text(language)))
    rows.append(f"{language},{len(a)},{len(b)},{differ},{100 * first:.6f},{100 * last:.6f}")
with open(os.path.join(out, "crosscheck.csv"), "w", newline="\n") as fh:
    fh.write("\n".join(rows) + "\n")
print("\n".join(rows))
