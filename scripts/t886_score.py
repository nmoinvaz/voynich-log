"""Identify single-reader final starts and replay their insertion."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t886_gate as g


def main():
    g.require(g.gate(True),"untestable")
    sources,paired,_ = g.paired()
    n = len(paired)
    margins = g.margins(paired)
    w = g.distribution(margins)
    x = sum(g.last(v)[1] for v in paired.values())
    mu = sum(Fraction(k,m+1) for _,_,m,k in margins)
    p = Fraction(sum(w[x:]),sum(w))
    g.require(sum(i*t for i,t in enumerate(w))==mu*sum(w) and w[x],"distribution")
    verdict = "supported" if p<=Fraction(1,20) else "refuted"
    score = (n,x,f"{float(mu):.7f}",f"{float(p):.10g}",verdict)
    g.save("score","pages X expected upper_p verdict",[score])
    details, totals = [], []
    for idx,(name,src) in enumerate(zip(g.orig.FILE,sources)):
        counts = Counter()
        for page,v in paired.items():
            j,single = g.last(v)
            lines = src[page]
            old = g.replay(lines)[0]
            new = old
            if single and not v[j][idx]:
                kind,new = g.repair(lines,j)
                manual = dict(lines)
                manual[j] = (True,lines[j][1])
                g.require(new==g.replay(manual)[0] and len(new)==len(old)+1,"repair")
                counts[kind] += 1
                details.append((page,j,name,kind," ".join(map(str,old))," ".join(map(str,new)),
                                g.short(old),g.short(new)))
            counts["before"] += g.short(old)
            counts["after"] += g.short(new)
        totals.append((name,counts["merge"],counts["drop"],counts["before"],counts["after"],n))
    g.require(len(details)==x,"final discrepancies")
    g.save("repairs","page locus missing kind before after short_before short_after",sorted(details))
    g.save("summary","reading merges drops short_before short_after pages",totals)
    print(score,totals)


if __name__=="__main__":
    main()
