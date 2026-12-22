"""Matched span agreement and paired page intervals at shared cuts."""
import csv
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import fmean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t798_controls import OUT, agreement, baseline, bins, check, controls, joint

LABELS = ("left","right","both","neither")


def save(name,header,rows):
    with (OUT/(name+".csv")).open("w",newline="") as stream:
        w = csv.writer(stream,lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def percentile(xs,p):
    at = (len(xs)-1)*p
    i = int(at)
    return xs[i]+(at-i)*(xs[i+1]-xs[i])


def interval(paired):
    pages = defaultdict(list)
    for pg,x,y in paired:
        pages[pg].append(x-y)
    if len(pages)<2:
        return None,None
    groups = [(sum(pages[p]),len(pages[p])) for p in sorted(pages)]
    rng = Random(798)
    dist = []
    for _ in range(2000):
        s,n = 0,0
        for _ in groups:
            delta,k = rng.choice(groups)
            s += delta
            n += k
        dist.append(s/n)
    dist.sort()
    return percentile(dist,.025),percentile(dist,.975)


def measure(a,b,i):
    control = controls(a,b,i)
    values = [agreement(a,b,j) for j in control]
    return agreement(a,b,i),control,tuple(map(fmean,zip(*values))) if control else (None,)*4


def test(fault):
    from t798_controls import line
    a,b = line("aa.b<->c.d.e<~>f"),line("a.ab<->c.d.e<~>f")
    x,where,y = measure(a,b,3)
    check(x==(0,1,0,0) and y==(1,1,1,0) and where==[4,5],"matched example")
    check(measure(line("ab<->c"),line("ab<->c"),2)[2]==(None,)*4,"unmatched")
    spans = [("a",1,0),("a",1,0),("b",0,1)]
    if fault=="pair":
        spans[-1]=("a",0,1)
    check(interval(spans)==(-1,1) and interval(spans[:2])==(None,None),"paired pages")


def audit(dl,fault):
    test(fault)
    a,b,moved = baseline(dl)
    archived = {}
    extra = {}
    with (OUT.parent/"t793/lines.csv").open() as f:
        for r in csv.DictReader(f):
            if r["edition"]!="IT2a-n":
                continue
            pg,num = r["locus"].split(".")
            k = (pg,int(num))
            if k not in a and r["ZL_type"]:
                check(not r["ZL_marks"] and not r["type"],"extra reference locus")
                extra[k] = r["ZL_type"]
            check(bool(r["type"])==(k in b),"IT line coverage")
    check(len(extra)==11 and {k[0] for k in extra}=={"fRos"},"foldout coverage")
    with (OUT.parent/"t793/alignment.csv").open() as f:
        for r in csv.DictReader(f):
            if r["edition"]=="IT2a-n" and r["scope"]=="literal" and r["ZL_glyph"]:
                archived[r["locus"],int(r["ZL_glyph"])] = r
    shared = sorted(a.keys()&b.keys())
    same = [k for k in shared if a[k].stream==b[k].stream]
    coverage = [("all P including foldout",len(a)+len(extra),len(b)),("numbered P",len(a),len(b)),("shared P",len(shared),len(shared)),
                ("identical P",len(same),len(same))]
    for name,ks in (("all internal cuts",None),("shared-line cuts",shared),("identical-line cuts",same)):
        coverage.append((name,*(sum(len(r[k].literal) for k in (r if ks is None else ks)) for r in (a,b))))
    targets = []
    for k in same:
        for i in sorted(joint(a[k],b[k])):
            pg,num = k
            p,l,r = a[k].boundaries[i]
            q,u,v = b[k].boundaries[i]
            group = "stable" if p==q else "shifted"
            x,w,y = measure(a[k],b[k],i)
            targets.append((pg,num,i,p,q,group,int((k,i,p,q) in moved),l,r,u,v,*bins(a[k],i),
                            len(w)," ".join(map(str,w)),*x,*y))
    check(sum(t[6] for t in targets)==51,"all frozen moves included")
    check(len({t[:3] for t in targets})==len(targets),"unique cut")
    coverage.append(("shared literal cuts",len(targets),len(targets)))
    shifted = []
    for pg,num,i,p,q,group,seen,*_ in targets:
        if group!="shifted":
            continue
        loc = f"{pg}.{num}"
        row = archived[loc,i]
        check(int(row["ZL_word"])==p and seen==int(row["glyph"]==str(i)),"method comparison")
        shifted.append((loc,i,p,q,row["glyph"],row["word"],row["status"],seen))
    check(set(moved)=={((t[0],t[1]),t[2],t[3],t[4]) for t in targets if t[6]},"exact subset")
    save("shifted","locus ZL_cut ZL_index IT_index_at_shared_cut T793_IT_cut T793_IT_index T793_status reproduced",shifted)
    save("coverage","scope ZL3b IT2a",coverage)
    header = ("page line glyph ZL_index IT_index group T793_move ZL_start ZL_end IT_start IT_end "
              "left_bin right_bin n_controls control_offsets left right both neither "
              "control_left control_right control_both control_neither")
    save("cuts",header,targets)
    save("unmatched",header,(t for t in targets if not t[13]))
    results = []
    for group in ("all","stable","shifted"):
        rows = [t for t in targets if group=="all" or t[5]==group]
        matched = [t for t in rows if t[13]]
        pages = {t[0] for t in matched}
        for j,label in enumerate(LABELS):
            count = sum(t[15+j] for t in rows)
            pairs = [(t[0],t[15+j],t[19+j]) for t in matched]
            x = fmean(t[1] for t in pairs) if pairs else None
            y = fmean(t[2] for t in pairs) if pairs else None
            diff = fmean(t[1]-t[2] for t in pairs) if pairs else None
            results.append((group,label,len(rows),len({t[0] for t in rows}),count,count/len(rows) if rows else None,
                            len(matched),len(pages),len(rows)-len(matched),sum(t[13] for t in matched),
                            x,y,diff,*interval(pairs)))
    save("agreement","sample metric all pages count fraction matched matched_pages unmatched control_uses "
         "target_rate control_rate difference low high",results)
    print(*coverage,sep="\n")
    for t in results:
        print(*t)


if __name__=="__main__":
    audit(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else "")
