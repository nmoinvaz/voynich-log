"""Census of intervening file records. The two producers share the same edges."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t927_gate import gate, between, require, save, pos


def passes(total, interrupted):
    return interrupted*100 <= total


def audit():
    require(passes(100,1) and not passes(99,1), "one percent cutoff")
    data = gate()
    summary, pages, links, records, decisions = [],[],[],[],[]
    cols = "edges interrupted L R C other omitted_P both non_P_records P_records"
    for name,(loc,edges) in data.items():
        kinds = {k:sorted(i for i,v in loc.items() if (v[1]=="P")==k) for k in (True,False)}
        by = defaultdict(Counter)
        for a,b,page,part in edges:
            middle = between(loc,a,b)
            counts = Counter(r[2] for r in middle)
            skipped = counts.pop("P",0)
            non = sum(counts.values())
            for flag,n in ((True,skipped),(False,non)):
                keys = kinds[flag]
                require(n==bisect_left(keys,b)-bisect_right(keys,a),"independent range count")
            stats = Counter(edges=1,interrupted=int(non>0),L=int(bool(counts["L"])),
                            R=int(bool(counts["R"])),C=int(bool(counts["C"])),
                            other=int(bool(set(counts)-set("LRC"))),omitted_P=int(skipped>0),
                            both=int(bool(non and skipped)),non_P_records=non,P_records=skipped)
            by[page,part].update(stats)
            if middle:
                links.append((name,page,part,a,loc[a][2],b,loc[b][2],non,skipped))
                records.extend((name,page,part,a,b,*r) for r in middle)
        for (page,part),counts in sorted(by.items()):
            pages.append((name,page,part,*(counts[c] for c in cols.split())))
        parts = {p:sum((x for (_,k),x in by.items() if k==p),Counter()) for p in pos.PARTS}
        pooled = sum(parts.values(),Counter())
        require(pooled["edges"]==len(edges),"coverage")
        for producer,arms in (("T658",{}),("T707",parts)):
            for part,count in {"all":pooled,**arms}.items():
                n,x = count["edges"],count["interrupted"]
                summary.append((producer,name,part,*(count[c] for c in cols.split()),f"{x/n:.6%}"))
                if part=="all":
                    decisions.append(passes(n,x))
    require(len(decisions)==4,"incomplete mapping")
    require(len({(r[0],r[5]) for r in records})==len(records),"shared intervening record")
    call = "supported" if all(decisions) else "refuted"
    save("summary","producer reading bin "+cols+" share",summary)
    save("pages","reading page bin "+cols,pages)
    save("affected","reading page bin upper upper_id lower lower_id non_P_records P_records",links)
    save("records","reading edge_page bin upper lower file_row page family locator",records)
    # Reconcile affected endpoints separately using exact locator strings.
    keys = defaultdict(Counter)
    for name,page,_,_,a,_,b,n,_ in links:
        if n:
            keys[page,name][a,b] += 1
    overlap = []
    for page in sorted({p for p,_ in keys}):
        zl,it = keys[page,"ZL3b"],keys[page,"IT2a"]
        overlap.append((page,zl.total(),it.total(),(zl & it).total()))
    save("overlap","page ZL3b IT2a shared_locator_pairs",overlap)
    save("call","decision",[(call,)])
    print(cols,*summary,call,sep="\n")


if __name__=="__main__":
    audit()
