"""Census of physical word indices reachable under a common space width."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t922_gate import gate, prior, partner, probes, require, save, LOW, HIGH, F


def summarize(units):
    c = Counter()
    for _,_,shape,native,outer in units:
        k = shape[2]
        reach = {partner(shape,w) for w in probes(shape)}
        indices = {j for j,_ in reach}
        more = indices - {native}
        require((native,outer) in reach,"lost native")
        require((native<k and max(indices)<k) or (native>k and min(indices)>=k),"same-index sign")
        left,right = partner(shape,LOW)[0],partner(shape,HIGH)[0]
        require(indices==set(range(min(left,right),max(left,right)+1)),"endpoint envelope")
        tie = shape[0][native]+native == shape[1]+k
        require(not tie or more,"native tie did not move")
        c.update(dict(n=1, moved=bool(more), to_index=k in more, other=bool(more-{k}),
                      overlap=k in more and bool(more-{k}),
                      newly_outside=not outer and any(e for _,e in reach),
                      native_outside=outer, lost_partner=any(j<0 or j>=len(shape[0])-1 for j in indices), narrow=left!=native, wide=right!=native,
                      tied_at_one=tie,
                      moved_left=native<k and bool(more), moved_right=native>k and bool(more)))
        if k in more:
            require(native==k+1 and shape[1]+k==shape[0][k+1]+k+1,"return without tie")
    require(c["moved"]==c["to_index"]+c["other"]-c["overlap"],"accounting")
    require(c["moved"]==c["moved_left"]+c["moved_right"],"direction")
    return c


def run():
    data = gate()
    summary, by_page, calls = [],[],[]
    for (name,section),units in data.items():
        groups = defaultdict(list)
        for u in units:
            groups[u[0][0][0]].append(u)
        total = Counter()
        for page,rows in sorted(groups.items()):
            counts = summarize(rows)
            total.update(counts)
            by_page.append((name,section,page,*counts.values()))
        require(total["n"]==len(units),"coverage")
        summary.append((name,section,*total.values(),f"{total['moved']/total['n']:.6%}"))
        if section=="B":
            calls.append(20*total["moved"]<=total["n"])
    require(len(calls)==2,"both readings")
    verdict = "supported" if all(calls) else "refuted" if not any(calls) else "undecided"
    cols = " ".join(total)
    save("pages","reading section page "+cols,by_page)
    save("summary","reading section "+cols+" share",summary)
    save("call","verdict",[(verdict,)])
    print(cols,*summary,verdict,sep="\n")


if __name__=="__main__":
    run()
