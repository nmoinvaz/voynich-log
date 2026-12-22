"""Measure plain p/f initials of longer paragraphs at fixed page margins."""
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t888_gate as g


def main():
    g.require(g.gate(True),"untestable")
    path = Path(sys.argv[4])/"ivtff"/g.h.READINGS["ZL"]
    q20 = set(re.findall(r"^<(f\d+[rv]\d?)>\s.*\$Q=T\b",path.read_text(),re.M))
    g.require(q20,"quire 20 map")
    rows,calls = [],[]
    for name in g.FROZEN:
        full = g.sample(name)
        for label,pages in [("all",full),("no20",{p:s for p,s in full.items() if p not in q20})]:
            margins = g.margins(pages)
            x = sum(flag and glyph in ("p","f") for s in pages.values()
                    for flag,(_,glyph) in zip(g.long(s),s))
            a,b,k = [sum(col) for col in list(zip(*margins))[1:]]
            w = g.distribution(margins)
            mu = sum(Fraction(u*t,u+v) for _,u,v,t in margins)
            g.require(sum(i*m for i,m in enumerate(w))==mu*sum(w) and w[x],"conditional mean")
            p = Fraction(sum(w[x:]),sum(w))
            if label=="all":
                calls.append(p<=Fraction(1,20))
            rows.append((name,label,len(pages),a,b,k,x,k-x,f"{float(mu):.6f}",f"{float(p):.10g}"))
    g.save("score","reading arm pages long rest pf long_pf rest_pf expected upper_p",rows)
    print(*rows,sep="\n")
    print(("refuted","undecided","supported")[sum(calls)])


if __name__=="__main__":
    main()
