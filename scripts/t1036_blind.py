"""T1036 blind pass: parent sizes and the four comparison cells under the default conventions."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1036_recount as R  # noqa: E402


def main(dl, out):
    R.lower_priority()
    cv = dict(R.DEFAULT)
    tab = R.load_gc_table(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t442", "t442b_tables.json"))
    zl, lang = R.read_words(os.path.join(dl, "ivtff", "ZL3b-n.txt"), "eva", cv)
    it, _ = R.read_words(os.path.join(dl, "ivtff", "IT2a-n.txt"), "eva", cv)
    gc, _ = R.read_words(os.path.join(dl, "ivtff", "GC2a-n.txt"), "gc", cv, tab)
    samples = R.build_samples(zl, it, gc, lang, cv)
    rows = ["parent,section,lines"]
    for name, keys in samples.items():
        for sec in "AB":
            rows.append("%s,%s,%d" % (name, sec, sum(1 for k, s in keys if s == sec)))
        rows.append("%s,all,%d" % (name, len(keys)))
    rows.append("")
    rows.append("parent,other,parent_lines,zl_only,other_only,both,stream,eligible,affected,slots,diff,starts")
    for name, keys in samples.items():
        for oname, other in (("IT2a", it), ("GC2a", gc)):
            r, cases = R.compare_pair(keys, zl, other, cv)
            rows.append("%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d" % (
                name, oname, r["parent"], r["zl_only"], r["other_only"], r["both"], r["stream"],
                r["eligible"], r["affected"], r["slots"], r["diff"], r["starts"]))
    with open(out, "w", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
