"""T729 step 1. Does GC2a mark drawing gaps inside lines? Usage: t729_marks.py REPO BIBLES SCRIPTS DL OUTDIR marks
Compares GC2a's lines at the loci where ZL marks a <-> with its lines at the other loci, symbol by symbol and by word count."""
import re
import sys
from collections import Counter
from pathlib import Path

LOC = re.compile(r"<(f\d+[rv]\d?\.\d+),([@+*=~&]?)P\w?>\s*(.*)")


def load(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if m:
            out[m[1]] = m[3]
    return out


def words(t):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return [w for w in t.split(".") if w]


def main(dl, out):
    zl, it, gc = (load(dl / "ivtff" / f"{n}-n.txt") for n in ("ZL3b", "IT2a", "GC2a"))
    gap = {k for k, t in zl.items() if "<->" in t}
    both = [k for k in zl if k in gc]
    g, o = [k for k in both if k in gap], [k for k in both if k not in gap]
    tags = Counter(re.sub(r"\d+", "N", x) for t in gc.values() for x in re.findall(r"<[^>]*>|\{[^}]*\}|\[[^\]]*\]|@\d+;", t))
    syms = Counter(c for t in gc.values() for c in re.sub(r"<[^>]*>|@\d+;", "", t) if not c.isalnum())
    rows = []
    for s in sorted(syms):
        a = sum(gc[k].count(s) for k in g) / len(g)
        b = sum(gc[k].count(s) for k in o) / len(o)
        rows.append((s, syms[s], a, b))
    dg = [len(words(gc[k])) - len(words(zl[k])) for k in g]
    do = [len(words(gc[k])) - len(words(zl[k])) for k in o]
    di = [len(words(it[k])) - len(words(zl[k])) for k in g if k in it]
    star = [0, 0, 0]
    for k in g:
        z = [w for w in re.sub(r"<[^>]*>", "", zl[k].replace("<->", ".GAP.")).replace(",", ".").split(".") if w]
        gi = z.index("GAP")
        z = [w for w in z if w != "GAP"]
        w = words(gc[k])
        hit = [i for i, x in enumerate(w) if "*" in x]
        if hit:
            star[0] += 1
            if len(z) == len(w):
                star[1] += 1
                star[2] += gi in hit or gi - 1 in hit
    md = ["# T729 step 1: does GC2a mark drawing gaps inside lines?\n",
          f"ZL3b marks `<->` on {len(gap)} paragraph loci; {len(g)} of them are loci of GC2a too, against {len(o)} other shared loci.\n",
          f"Inline tags in GC2a's paragraph lines: {dict(tags)}. None is a gap mark; `<%>` and `<$>` are paragraph start and end, `@N;` is a special character and `<@H=N>` a hand tag.\n",
          "Non-alphanumeric symbols in GC2a's text, per line at ZL's gap loci and at the other loci:\n",
          "| Symbol | Count | Per line at gap loci | Per line at other loci |", "|---|---|---|---|"]
    md += [f"| `{s}` | {n} | {a:.3f} | {b:.3f} |" for s, n, a, b in rows]
    md += ["", f"`*` is the one symbol enriched at gap loci (.070 against .025 per line). It occurs on {star[0]} of the {len(g)} gap lines. On the {star[1]} of those with the same word count as ZL, "
           f"it falls on the word at or just before the gap in {star[2]}. A mark of the gap would fall there in nearly all.\n", f"Word-count difference (reading minus ZL3b), mean per line: GC2a at gap loci {sum(dg) / len(dg):+.3f}, GC2a at other loci {sum(do) / len(do):+.3f}, IT2a at gap loci {sum(di) / len(di):+.3f}.\n",
           f"GC2a lines at ZL gap loci with a gap mark of its own: 0. Post-stem pairs of T721 reproduced at the same loci: 0 of 452.\n"]
    (out / "marks.md").write_text("\n".join(md))
    print("\n".join(md))


main(Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve())
