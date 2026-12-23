"""T1263: measure the effect of each unstated parse convention on the later-edge counts.

Usage: t1263_toggles.py DL WT OUT
Writes OUT/toggles.md: for each convention, the counts under the adopted setting and each alternative.
Imports only t1263_recount (my own script); no reviewed script is used.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1263_recount as R

BASE = dict(R.CONV)
TOGGLES = [
    ("words", ["az", "all"], "keep only words made wholly of a-z (others are dropped from the line)"),
    ("lost", ["drop", "carry"], "paragraph-start flag of a line left with no words"),
    ("gap", ["dash", "split"], "`<~>` removed (joined) or treated as a word break"),
    ("pstart", ["at", "pct", "star"], "`@` locus marker starts a paragraph (`pct`: only `<%>`; `star`: `@` and `*`)"),
    ("atw", ["keep", "drop"], "words holding an `@NNN;` glyph unit: keep, or make unreadable"),
]


def summarize(dl, wt, gc):
    out = {}
    for name in R.READINGS:
        pages, stats = R.load(os.path.join(dl, "ivtff", R.FILES[name]), gc if name == "GC2a" else None)
        slots, edges = R.build(pages)
        paras = sum(len(ps) for ps in pages.values())
        out[name] = (len(slots), paras, len(edges))
    return out


def main(argv):
    dl, wt, out = argv
    os.makedirs(out, exist_ok=True)
    gc = json.load(open(os.path.join(wt, "results/t442/t442b_tables.json")))["GC"]
    lines = ["# T1263 effect of each unstated convention", "",
             "Each row changes one convention from the adopted set; counts are lines / paragraphs / later edges.", "",
             "Adopted: " + json.dumps(BASE, sort_keys=True), "",
             "| Convention | Setting | ZL3b | IT2a | GC2a | Note |", "| --- | --- | --- | --- | --- | --- |"]
    for key, settings, note in TOGGLES:
        for v in settings:
            R.CONV.clear()
            R.CONV.update(BASE)
            R.CONV[key] = v
            res = summarize(dl, wt, gc)
            tag = "adopted" if v == BASE[key] else ""
            lines.append("| %s | %s%s | %s | %s | %s | %s |" % (
                key, v, " (adopted)" if tag else "", *("%d / %d / %d" % res[n] for n in R.READINGS),
                note if v == settings[0] else ""))
    R.CONV.clear()
    R.CONV.update(BASE)
    open(os.path.join(out, "toggles.md"), "w", newline="\n", encoding="utf-8").write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
