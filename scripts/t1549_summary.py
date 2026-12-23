"""T1549: summarise stage CSVs. usage: t1549_summary.py DIR PREFIX"""
import sys, csv, glob, os, math
d, pre = sys.argv[1], sys.argv[2]
print("name,words,edge_mi,shuf_mean,shuf_sd,excess,w1,w2,w3,R1,R2,R3,n_pairs")
for p in sorted(glob.glob(os.path.join(d, pre + "_*.csv"))):
    rows = list(csv.DictReader(open(p)))
    nm = rows[0]["name"]
    f = lambda k: [float(r[k]) for r in rows]
    if len(rows) > 1:
        m = lambda k: sum(f(k)) / len(rows)
        R = [float(r["excess"]) / float(r["w1"]) for r in rows]
        sd = lambda x: math.sqrt(sum((v - sum(x) / len(x)) ** 2 for v in x) / (len(x) - 1))
        print("%s(mean of %d),%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,-,-,%s | sd excess %.4f sd w1 %.4f sd R %.4f" % (
            nm, len(rows), rows[0]["n_words"], m("edge_mi"), m("shuf_mean"), m("shuf_sd"), m("excess"), m("w1"), m("w2"), m("w3"), sum(R) / len(R), rows[0]["n_edge_pairs"], sd(f("excess")), sd(f("w1")), sd(R)))
        continue
    r = rows[0]
    e, w1, w2, w3 = (float(r[k]) for k in ("excess", "w1", "w2", "w3"))
    print("%s,%s,%.4f,%.4f,%.5f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s" % (
        nm, r["n_words"], float(r["edge_mi"]), float(r["shuf_mean"]), float(r["shuf_sd"]), e, w1, w2, w3, e / w1, e / w2, e / w3, r["n_edge_pairs"]))
