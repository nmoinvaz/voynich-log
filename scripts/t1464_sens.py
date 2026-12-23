"""T1464: how far each unstated step moves the counts. usage: t1464_sens.py DATA OUT_FILE"""
import sys, statistics
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import t1464_recount as R
from pathlib import Path

data, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = ["text,layout,variant,N,FF,SF,mean_N,mean_FF,mean_SF"]
for name, fn in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
    L = R.read_lines(data / ("ivtff/%s.txt" % fn), "keep")
    for lg in "AB":
        med = R.page_medians(L, lg)
        def run(variant):
            g = {"N": [], "FF": [], "SF": []}
            for l in L:
                if l["lg"] != lg or l["page"] not in med:
                    continue
                if l["gap"] and variant != "gaps_allowed":
                    continue
                if variant == "single_line_paras_ok" or not (l["pfirst"] and l["plast"]):
                    pass
                ws = l["ws"]
                if variant == "last_word_unreadable_ok":
                    pass
                if ws[-1] is None or sum(x is not None for x in ws) < 3 or not any(x is not None for x in ws[1:-1]):
                    continue
                fill = l["chars"] / med[l["page"]]
                if not l["plast"]:
                    k = None if l["pfirst"] else "N"
                    if variant == "first_lines_in" and l["pfirst"]:
                        k = "N"
                elif l["pfirst"]:
                    k = None
                else:
                    ff = {"base": .85, "ff_over_.6": .6000001, "ff_.9": .9}.get(variant, .85)
                    k = "SF" if fill <= .6 else "FF" if fill >= ff else None
                if k:
                    g[k].append(R.s_of(ws))
            m = lambda a: "%.2f" % (sum(a) / len(a)) if a else "nan"
            rows.append("%s,%s,%s,%d,%d,%d,%s,%s,%s" % (name, lg, variant, len(g["N"]), len(g["FF"]), len(g["SF"]),
                                                          m(g["N"]), m(g["FF"]), m(g["SF"])))
        for v in ("base", "gaps_allowed", "first_lines_in", "ff_over_.6", "ff_.9"):
            run(v)
Path(out).write_text("\n".join(rows) + "\n")
