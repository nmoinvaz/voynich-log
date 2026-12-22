"""Measure older reader choices against leave-page-out spelling ranks."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t880_gate as g


def score(z, i, old, equal):
    pairs, rank, _ = g.reference(z,i)
    pages, choice, lost = g.align(z,old,pairs,rank,equal)
    rows = g.margins(pages,rank,choice)
    x = g.joint(pages,rank,choice)
    w = g.distribution(rows)
    mass = sum(w)
    tail = Fraction(sum(w[x:]),mass)
    expected = sum(Fraction(a*c,a+b) for _,a,b,c in rows)
    g.require(sum(j*v for j,v in enumerate(w)) == expected*mass, "expected overlap")
    g.require(w[x] and (tail <= Fraction(1,20)) == (x >= g.cutoff(w)), "inclusive upper tail")
    hits = sum(rank[s] == side for s,side in choice.items())
    shift = sum(b-c for _,a,b,c in rows)
    g.require(hits == 2*x+shift, "agreement identity")
    return (len(choice),len(rows),lost["length"],hits,2*expected+shift,tail), x, expected


def main():
    g.require(g.gate(True), "untestable")
    data, _ = g.inputs()
    z,i = data["ZL"],data["IT2a"]
    rows, calls = [], []
    for name in g.FROZEN:
        for equal in (False,True):
            result,x,ex = score(z,i,data[name],equal)
            g.require(result == score(i,z,data[name],equal)[0], "reference swap")
            n,pages,excluded,hits,expected,tail = result
            positive = tail <= Fraction(1,20)
            if not equal:
                calls.append(positive)
            rows.append((name,"equal" if equal else "all",n,pages,excluded,x,f"{float(ex):.5f}",
                         hits,f"{hits/n:.7f}",f"{float(expected):.5f}",f"{float(expected/n):.7f}",
                         f"{float(tail):.10g}",int(positive)))
    g.save("score","reader arm sites pages length_loss X expected_X frequent share "
           "expected_count expected_share upper_p positive", rows,False)
    print(*rows,sep="\n")
    print(("refuted","undecided","supported")[sum(calls)])


if __name__ == "__main__":
    main()
