"""T1390 unstated-step effects. Usage: t1390_unstated.py DL OUT.csv   (from the reviewed baseline, one step flipped at a time)"""
import csv, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import t1390_recount as r
base = dict(r.OPT); base.update(r.REVIEWED); base.update(braces="K", draws=0)
steps = [("none (reviewed baseline)", {}),
         ("paragraph start: blind rule (`<%>` or after `<$>` or page start)", dict(pstart="blind")),
         ("unreadable tokens dropped before positions (reviewed) vs kept as positions", dict(unread="keep")),
         ("loci with other markers (e.g. !) skipped (reviewed) vs read", dict(markers="any")),
         ("`<~>` deleted so neighbors join (reviewed) vs word break", dict(tilde="break")),
         ("line with no readable word skipped (reviewed) vs kept", dict(emptyline="keep", pstart="blind")),
         ("letters inside {...} kept (reviewed) vs deleted (pre-T155 loader)", dict(braces="D")),
         ("glyph units cth ckh cph cfh ch sh (reviewed) vs single letters", dict(units="letter")),
         ("vocabulary of mid-line words per language (reviewed) vs both languages pooled", dict(vlang="pooled")),
         ("all blind conventions together, braces kept", dict(pstart="blind", unread="keep", markers="any", tilde="break", emptyline="keep")),
         ("all blind conventions together, braces deleted", dict(pstart="blind", unread="keep", markers="any", tilde="break", emptyline="keep", braces="D"))]
rows = [["step flipped", "A OR", "A strata", "A below 1.5", "B OR", "B strata", "B below 1.5"]]
for name, ch in steps:
    o = dict(base); o.update(ch)
    res = r.run(sys.argv[1] + "/ivtff/ZL3b-n.txt", o)
    rows.append([name] + sum(([f"{res[l]['or_']:.4f}", res[l]["strata"], str(res[l]["or_"] < 1.5)] for l in "AB"), []))
with open(sys.argv[2], "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)
for x in rows: print(*x, sep=" | ")
