"""Compare the closing paragraph with the within-page distribution."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t885_gate as g


def main():
    g.require(g.gate(True), "untestable")
    rows, calls = [], []
    for name in g.FROZEN:
        pages = g.sample(name)
        margins = g.margins(pages)
        w = g.distribution(margins)
        mu = sum(Fraction(k,m+1) for _,_,m,k in margins)
        g.require(sum(j*v for j,v in enumerate(w))==mu*sum(w), "mean count")
        for edge,j in (("last",-1),("first",0)):
            x = g.count(pages,j)
            g.require(x==sum(s[j] < sum(s)/len(s) for s in pages.values()), "strict mean")
            p = Fraction(sum(w[x:]),sum(w))
            g.require(w[x] and (p <= Fraction(1,20))==(x >= g.cutoff(w)), "inclusive tail")
            if j==-1:
                calls.append(p <= Fraction(1,20))
            rows.append((name,edge,len(pages),x,f"{float(mu):.6f}",f"{x/len(pages):.7f}",
                         f"{float(mu/len(pages)):.7f}",f"{float(p):.10g}"))
    g.save("score","reading edge pages short expected share expected_share upper_p",rows)
    print(*rows,sep="\n")
    print(("refuted","undecided","supported")[sum(calls)])


if __name__ == "__main__":
    main()
