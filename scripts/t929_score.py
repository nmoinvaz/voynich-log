"""Compare token positions after changing only the source of interior counts."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t929_gate import gate, lines, require, save, stream, vocabulary


def accepted(moved, n):
    return 20*moved <= n


def crossing(before, after):
    if before>=1000>after:
        return "below"
    if before<1000<=after:
        return "above"
    return "none"


def check():
    require(accepted(1,20) and not accepted(1,19),"share bar")
    require([crossing(a,b) for a,b in [(999,1000),(1000,999),(1001,1000)]]==
            ["above","below","none"],"size bar")


def compare(samples):
    results, transitions, changes = [],[],[]
    for key,(blocks,pool,native) in samples.items():
        own = vocabulary(blocks) if pool else None
        groups = Counter()
        for j,(block,previous) in enumerate(zip(blocks,native,strict=True),1):
            replacement = stream(block,own)[0]
            if pool in (None,"Paris"):
                require(previous==replacement,"unchanged collection "+key)
            for i,(old,new) in enumerate(zip(previous,replacement,strict=True),1):
                first,a,u = old
                start,b,v = new
                require(start==first and (u=="marked")== (v=="marked"),"role or explicit mark")
                if first:
                    require(new==old,"first line moved")
                    continue
                # Cross-check the retained token using the later position audit's boundary helper.
                boundary,cut = lines.boundary(block,i-1,own)
                expected = 1+int(bool(cut))
                require(not boundary and b==(expected if len(block[i-1][1])>=expected else 0),
                        "independent slot "+key)
                groups[a,b,u,v] += 1
                if old!=new:
                    changes.append((key,j,i,a,b,u,v,int(a!=b)))
        counts = Counter()
        for (a,b,u,v),n in sorted(groups.items()):
            transitions.append((key,a,b,u,v,n))
            for k,ok in (("total",True), ("before",a>0), ("after",b>0),
                         ("moved",a!=b), ("loss",a>0 and not b), ("recovery",not a and b>0),
                         ("first_to_second",a==1 and b==2), ("second_to_first",a==2 and b==1),
                         ("reclassified",a==b and u!=v), ("marked",u=="marked")):
                if ok:
                    counts[k] += n
            counts["old_"+u] += n
            counts["own_"+v] += n
        c = counts
        require(c["total"]>=c["before"]>=1000, "native denominator")
        require(c["after"]==c["before"]+c["recovery"]-c["loss"], "balance")
        require(c["moved"]==sum(c[k] for k in ("first_to_second","second_to_first","loss","recovery")),
                "movement accounting")
        require(c["old_marked"]==c["own_marked"]==c["marked"], "marked count")
        keys = "total before after moved first_to_second second_to_first loss recovery reclassified marked old_joined own_joined old_rare own_rare"
        results.append((key,pool or "explicit",*(c[k] for k in keys.split()),
                        f"{c['moved']/c['total']:.6%}",crossing(c["before"],c["after"]),
                        int(accepted(c["moved"],c["total"]))))
    require(len(results)==21 and sum(r[3] for r in results)==84556,"panel")
    require(len(changes)==sum(r[5]+r[10] for r in results),"line detail")
    call = "supported" if all(r[-1] for r in results) else "refuted"
    save("summary","id pool "+keys+" share crossing within_limit",results)
    save("transitions","id native_slot own_slot native_reason own_reason lines",transitions)
    save("changes","id block line native_slot own_slot native_reason own_reason moved",changes)
    overall = []
    for label,panel in (("all",results),("Herne",[r for r in results if r[1]=="Herne"])):
        sums = [sum(r[i] for r in panel) for i in range(2,16)]
        overall.append((label,len(panel),*sums,f"{sums[3]/sums[0]:.6%}"))
    causes = Counter()
    for key,a,b,u,v,n in transitions:
        if a!=b:
            causes[u,v] += n
    require(sum(causes.values())==overall[0][5],"reason accounting")
    save("totals","scope witnesses "+keys+" share",overall)
    save("causes","native_reason own_reason moves",[(u,v,n) for (u,v),n in sorted(causes.items())])
    save("call","decision",[(call,)])
    print(call,"over the limit",[r[0] for r in results if not r[-1]])
    print("threshold crossings",[r[0] for r in results if r[-2]!="none"])


if __name__=="__main__":
    check()
    args = sys.argv
    try:
        sys.argv = args+["--verify"]
        samples = gate()
    finally:
        sys.argv = args
    compare(samples)
