"""The 1647 or 1659 arms under the reviewed code's conventions, set beside its control.json draw by draw.

usage: t1666_aligned_arms.py <dl> <table.json> <reviewed control.json> <outdir> <1647|1659> <plant>
"""
import csv, json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1666_aligned as A
import t1666_recount as R


def main(dl, table_path, theirs_path, out, task, size):
    table = json.load(open(table_path))["GC"]
    table["!"] = "!"
    theirs = json.load(open(theirs_path))["arms"]
    pages = R.load(f"{dl}/ivtff/GC2a-n.txt", table)
    tw = sorted(R.twins(pages), key=lambda t: (R.PAIRS.index(t[0]), t[1], t[2]))
    R.fit = A.fit
    rows, summary = [], []
    for name, column in (("planted_c", 4), ("planted_g", 5), ("null", None)):
        copies = R.arm(pages, tw, task, name, column, float(size))
        for k, (mine, other) in enumerate(zip(copies, theirs[name]["draws"])):
            for v in ("c", "g"):
                for mk, tk in (("b", f"b_{v}"), ("lo", f"{v}_low"), ("hi", f"{v}_high")):
                    same = abs(mine[v][mk] - other[tk]) < 1e-9
                    rows.append([name, k, tk, f"{other[tk]:+.6f}", f"{mine[v][mk]:+.6f}",
                                 "match" if same else "differs"])
        summary.append([name, sum(R.excludes(x["c"]) for x in copies), theirs[name]["excludes_c"],
                        sum(R.excludes(x["g"]) for x in copies), theirs[name]["excludes_g"]])
    for path, head, body in ((f"aligned_arms_{task}.csv", ["arm", "copy", "value", "reviewed", "recount", "result"], rows),
                             (f"aligned_counts_{task}.csv", ["arm", "c_recount", "c_reviewed", "g_recount", "g_reviewed"],
                              summary)):
        with open(f"{out}/{path}", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(body)
    ses = {name: sum((d[f"{v}_high"] - d[f"{v}_low"]) / 3.92 for d in theirs[name]["draws"]) / 20
           for name, v in (("planted_c", "c"), ("planted_g", "g"))}
    print(Counter(r[-1] for r in rows), summary, {n: (round(s, 5), round(R.power(s), 4)) for n, s in ses.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
