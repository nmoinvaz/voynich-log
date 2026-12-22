"""Score every other interior line after the synthetic-order gate."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t850_gate as g


def score():
    status = g.read(g.OUT / "gate.csv")
    g.require([(r["reading"], r["status"]) for r in status] ==
              [(name, "pass") for name in g.NAMES], "controls")
    groups = g.frozen()
    g.require((g.OUT / "samples.csv").read_bytes() == g.inventory(groups), "frozen sample")
    archive = g.read(g.ROOT / "t841/paragraphs.csv")
    orders = {(r["reading"], r["page"], int(r["first"]), int(r["last"])):
              list(map(int, r["interiors"].split())) for r in archive}
    scores, pairs, draws, calls = [], [], [], []
    for name in g.NAMES:
        full = []
        for section, page, first, last, values in groups[name, "clear"]:
            ordered = orders[name, page, first, last]
            g.require(sorted(ordered)==values, "input changed")
            full.append((section, page, first, last, ordered))
        for parity in (0, 1):
            parts = g.thin(full, parity)
            obs, exp, null, p, reduction, call = g.test(parts, 9999, g.rng(name, 3, parity, 1))
            edges = g.base.edges(parts)
            g.require(exp > 0, "no variation")
            if parity == 0:
                calls.append(call)
            for _, page, first, last, v in parts:
                for j,(a,b) in enumerate(zip(v,v[1:])):
                    pos = parity+1+2*j
                    pairs.append([name,parity,page,first,last,pos,pos+2,a,b,abs(a-b)])
            draws.extend([name,parity,i+1,int(x)] for i,x in enumerate(null))
            scores.append([name,parity,len({p[1] for p in parts}),len(parts),edges,obs,
                           f"{obs/edges:.7f}",f"{float(exp/edges):.7f}",
                           f"{float(reduction):.7f}",int((null<=obs).sum()),int((null==obs).sum()),
                           f"{p:.4f}"])
    g.save("draws", "reading parity draw sum", draws)
    g.save("pairs", "reading parity page first last earlier later length1 length2 difference", pairs)
    g.save("score", "reading parity pages paragraphs pairs sum S E R lower_eq ties p", scores)
    print((g.OUT / "score.csv").read_text(), end="")
    print(("refuted", "undecided", "supported")[sum(calls)])


if __name__ == "__main__":
    score()
