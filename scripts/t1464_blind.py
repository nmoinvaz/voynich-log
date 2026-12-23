"""T1464 blind recount: own conventions, no reviewed code. usage: t1464_blind.py DATA_DIR OUT_DIR"""
import sys, os, statistics, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1464_load as L

data, out = sys.argv[1], sys.argv[2]
rows = []
for name, f in (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
    pages = L.read(os.path.join(data, "ivtff", f))
    for lang in "AB":
        N, FF, SF = [], [], []
        for p in pages:
            if p["lang"] != lang:
                continue
            lines = [l for l in p["lines"] if len(l["words"]) >= 3]
            if not lines:
                continue
            width = lambda l: sum(len(w) for w in l["words"]) + len(l["words"]) - 1
            nonfin = sorted(width(l) for l in lines if not l["last"])
            ref = statistics.median(nonfin) if nonfin else None
            for l in lines:
                ws = l["words"]
                s = sum(len(w) for w in ws[1:-1]) / (len(ws) - 2) - len(ws[-1])
                if not l["last"]:
                    N.append(s)
                elif ref:
                    (FF if width(l) / ref > .6 else SF).append(s)
        mean = lambda a: sum(a) / len(a) if a else float("nan")
        rows.append((name, lang, "N", len(N), "%.3f" % mean(N)))
        rows.append((name, lang, "FF", len(FF), "%.3f" % mean(FF)))
        rows.append((name, lang, "SF", len(SF), "%.3f" % mean(SF)))
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "blind_counts.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["text", "layout", "kind", "lines", "mean_s"])
    w.writerows(rows)
