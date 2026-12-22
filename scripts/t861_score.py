"""Score final-glyph matches on the frozen circular edges."""
import csv
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t861_gate as g


def score(dl):
    with (g.OUT/"gate.csv").open() as f:
        gates = list(csv.DictReader(f))
    g.require(len(gates)==1 and gates[0]["status"]=="pass","gate")
    with (g.OUT/"slots.csv").open() as f:
        ids = {}
        for r in csv.DictReader(f):
            if int(r["readable"]):
                ids.setdefault(int(r["ring"]),[]).append(r["locus"])
    data = g.inventory(dl,True)
    edges, rings = [], []
    total, mean = 0, g.Fraction()
    for j,(values,links,actual) in enumerate(data,1):
        count, expected = g.hits(actual,links),g.expected(values,links)
        total += count
        mean += expected
        rings.append([j,len(links),count,str(expected)])
        edges.extend([j,ids[j][a],ids[j][b],int(actual[a]==actual[b])] for a,b in links)
    g.require(sum(r[-1] for r in edges)==total and mean>0, "edge count")
    draws = g.shuffled(data,9999,g.rng(2,0,1))
    p = g.upper(draws,total)
    g.save("edges","ring from_locus to_locus match",edges)
    g.save("rings","ring eligible matches exact_mean",rings)
    g.save("draws","draw matches",enumerate(map(int,draws),1))
    g.save("score","edges matches exact_mean expected ratio draw_mean upper_eq ties p",
           [[len(edges),total,str(mean),f"{float(mean):.7f}",f"{float(total/mean):.7f}",
             f"{draws.mean():.7f}",int((draws>=total).sum()),int((draws==total).sum()),f"{p:.4f}"]])
    print((g.OUT/"score.csv").read_text(),end="")
    print("supported" if p<=.05 else "refuted")


if __name__=="__main__":
    score(Path(sys.argv[4]))
