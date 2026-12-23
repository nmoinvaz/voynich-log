"""One-axis changes from the settled loader: effect on page counts, totals, hapax and whole split share.
Usage: t1491_axes.py DL RESULTS OUT"""
import sys, os, json, csv
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1491_load as L, t1491_share as S
dl, res, out = sys.argv[1:4]
pj = json.load(open(res + "/t590/pages.json"))
tgt = {s: {p["page"]: p["words"] for p in pj[s]} for s in "AB"}
variants = [("settled", {}, "P"), ("gap '<->' joined", {"gap": "join"}, "P"), ("'<~>' splits", {"tilde": "split"}, "P"),
            ("[a:b] takes b", {"alt": "second"}, "P"), ("{..} letters deleted", {"brace": "delete"}, "P"),
            ("apostrophes deleted, word kept", {"apos": "delete"}, "P"), ("comma joins", {"comma": "join"}, "P"),
            ("words with ? or @..; kept", {"bad": "keep"}, "P"), ("words with ? kept, @..; dropped", {"bad": "dropq"}, "P"),
            ("labels and rings added (PLR)", {}, "PLR"), ("circle lines added (PC)", {}, "PC")]
rows = []
for name, ch, loci in variants:
    r = L.load(dl + "/ivtff/ZL3b-n.txt", dict(L.BASE, **ch), loci)
    row = {"variant": name}
    for s in "AB":
        got = {pg: sum(len(l) for l in ls) for pg, ls in r[s]}
        ws = [w for pg, ls in r[s] for l in ls for w in l]
        c, h, sp, sh = S.stats(ws)
        row.update({s + "_words": len(ws), s + "_pages_equal": sum(1 for pg in tgt[s] if got.get(pg) == tgt[s][pg]),
                    s + "_hapax": h, s + "_split_pct": "%.2f" % (100 * sh)})
    rows.append(row)
with open(out + "/axes.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)
