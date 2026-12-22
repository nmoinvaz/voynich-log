"""Compare directions in the original sample and on numeric P keys."""
from collections import Counter
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t860_gate as g
from t659_final import read, glyphs


def numeric(repo):
    meta, z = read(repo / g.old.FILES["ZL"])
    _, t = read(repo / g.old.FILES["IT"])
    for pg,i in sorted(z.keys() & t.keys()):
        s = meta.get(pg,{}).get("L")
        a,b = z[pg,i], t[pg,i]
        if s not in ("A","B") or not a or len(a)!=len(b):
            continue
        for j,(u,v) in enumerate(zip(a,b),1):
            if u and v:
                pair = g.lengths(glyphs(u),glyphs(v))
                if pair:
                    yield (s,pg,i,j,*pair)


def score(repo):
    with (g.OUT/"gate.csv").open() as f:
        gates = list(csv.DictReader(f))
    g.require(len(gates)==3 and all(r["status"]=="pass" for r in gates),"gate")
    z,t,_ = g.inventory(repo,True)
    pages, differences, summary = [], [], []
    for sample, pairs in (("T412b",g.pairs(z,t)),("numeric",numeric(repo))):
        n, plus, minus = Counter(),Counter(),Counter()
        for s,pg,i,j,a,b in pairs:
            n[s,pg] += 1
            plus[s,pg] += int(a>b)
            minus[s,pg] += int(a<b)
            if a!=b:
                differences.append([sample,s,pg,i,j,a,b])
        for k in sorted(n):
            pages.append([sample,*k,n[k],plus[k],minus[k],plus[k]-minus[k]])
        for sec in ("pooled","A","B"):
            keys = [k for k in sorted(n) if sec in ("pooled",k[0])]
            counts = [sum(c[k] for k in keys) for c in (n,plus,minus)]
            d,p,call = g.test([plus[k]-minus[k] for k in keys])
            g.require(d==counts[1]-counts[2], "signed total")
            summary.append([sample,sec,*counts,d,str(p),f"{float(p):.10g}"])
            if sample=="T412b" and sec=="pooled":
                verdict = "supported" if call else "refuted"
    g.save("pages","sample section page comparable ZL_longer IT_longer D",pages)
    g.save("differences","sample section page line word ZL_length IT_length",differences)
    g.save("score","sample section comparable ZL_longer IT_longer D exact_p p",summary)
    print((g.OUT/"score.csv").read_text(),end="")
    print(verdict)


if __name__=="__main__":
    score(Path(sys.argv[1]))
