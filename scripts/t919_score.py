"""Compare original and whole-leaf resampling on frozen, ordered ZL lines."""
from itertools import islice
from pathlib import Path
from statistics import pstdev
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t919_gate import R, groups, require, save, base, gate
import t687_slope as slope
import t697_second as third
import t704_first as first

SECTIONS = ("ZL3b-A", "ZL3b-B")
REPORTS = {n:(R/f"t{n}/tables.md").read_text() for n in (667,688,697,704)}
HEAD = {667:"Main comparisons",688:"Interior slopes",697:"Matched slopes",704:"Voynich readings"}


def table(n, section=None):
    rows = REPORTS[n].split("## "+(section or HEAD[n])+"\n",1)[1].split("\n## ")[0]
    return [[s.strip() for s in line.split("|")[1:-1]] for line in rows.splitlines()
            if line.startswith("|")][2:]


def panel(n):
    data = sorted((float(r[3]),float(r[4]),r[0]) for r in table(n) if "-" not in r[0])
    require(len(data)=={667:21,688:17}[n],"panel")
    require(data[0][2]=={667:"D4",688:"B2"}[n],"panel minimum")
    return data[0][0], data[0][1], data[-1][0]


def sample(repo, dl):
    data = {}
    for key, blocks in islice(base.lines.voynich(repo,dl),2):
        main = base.lines.collect(blocks,False)[0]
        sd = pstdev(v for r in main for v in r[1])
        tagged = list(first.annotate(blocks))
        annotated = list(slope.annotate(blocks,False))
        require([r for r,_,_ in tagged]==[r for r,_ in annotated]==main,"line identities")
        data[667,key,"last"] = [r[0] for r in main],[base.d(r[1],sd) for r in main],sd
        inside = slope.select(annotated,None)[2]
        scale = pstdev(x for _,w in inside for x in w)
        data[688,key,"inside"] = ([p for p,_ in inside],
                                   [slope.slope(w[1:-1],scale) for _,w in inside],scale)
        keep = third.matched(inside)
        ids = [p for p,_ in keep]
        ref = next(r for r in table(697,"Original baseline and sample losses") if r[0]==key)
        require([len(inside),len(inside)-len(keep),len(keep),len(set(ids))]==list(map(int,ref[1:5])),
                "matched inventory")
        for label in ("before","after"):
            data[697,key,label] = ids,third.local(keep,scale,label=="after"),scale
        for v in first.VARIANTS:
            words = first.adjust(tagged,v)[0]
            data[704,key,v] = [p for p,_ in words],[base.d(w,sd,0) for _,w in words],sd
    require(len(data)==18 and {k for _,k,_ in data}==set(SECTIONS),"coverage")
    return data


def fmt(values):
    return [f"{v:+.6f}" for v in values]


def reference(n,key,arm,pages,ci):
    rows = [r for r in table(n) if r[0]==key and (n!=704 or r[1]==arm)]
    require(len(rows)==1,"reference")
    r = rows[0]
    if n==697:
        j = 1 if arm=="before" else 4
    else:
        i = 1 + int(n==704)
        require([len(set(pages)),len(pages)]==list(map(int,r[i:i+2])), "sample")
        j = 5 if n==704 else 3
    require(fmt(ci)==r[j:j+3],(n,key,arm,fmt(ci),r[j:j+3]))


def side(ci):
    return "positive" if ci[1]>0 else "negative" if ci[2]<0 else "includes zero"


def calls(cis, native):
    a = [cis[667,k,"last"] for k in SECTIONS]
    floor, low, high = panel(667)
    limit = panel(688)[0]
    status = {}
    for k in SECTIONS:
        avg, _, hi = cis[667,k,"last"]
        # A rounded ordinary endpoint must never decide a close comparison.
        require(min(abs(avg-floor),abs(avg-high),abs(hi-low),
                    abs(cis[688,k,"inside"][2]-limit))>1e-6,"panel precision")
        status[667,k,"last"] = "upper below D4 lower" if hi<low else "upper at or above D4 lower"
        v = cis[688,k,"inside"]
        status[688,k,"inside"] = side(v)+(" below B2" if v[2]<limit else " at or above B2")
    for cell,v in cis.items():
        status.setdefault(cell,side(v))
    end = ("unusual" if all(avg<floor and hi<low for avg,_,hi in a) else
           "ordinary" if all(floor<=avg<=high for avg,_,_ in a) else "between")
    grades = [slope.decision(*cis[688,k,"inside"][1:],limit) for k in SECTIONS]
    early = third.decision([(cis[697,k,"before"],cis[697,k,"after"]) for k in SECTIONS])
    start = first.decision({arm:[side(cis[704,k,arm])=="includes zero" for k in SECTIONS]
                            for arm in first.VARIANTS})
    if native:
        require(REPORTS[667].strip().endswith(end.capitalize()+"."),"T667 call")
        for sec,grade in zip("AB",grades):
            require(f"ZL {sec} — {grade}." in REPORTS[688],"T688 call")
        require(f"Exploratory rule on matched ZL lines — {early}." in REPORTS[697],"T697 call")
        require(f"Exploratory ZL label — {start}." in REPORTS[704],"T704 call")
    return {667:end,688:" / ".join(grades),697:early,704:start},status


def main():
    gate()
    data = sample(Path(sys.argv[1]),Path(sys.argv[4]))
    original = {}
    for cell,(pages,values,_) in data.items():
        ci = base.page_ci(pages, values)
        reference(*cell,pages,ci)
        original[cell] = ci
    before,left = calls(original,True)
    print("Native checks passed",before,flush=True)
    if "--native" in sys.argv:
        return
    adjusted = {}
    for cell,(pages,values,_) in data.items():
        adjusted[cell] = base.page_ci(groups(pages),values)
        require(original[cell][0]==adjusted[cell][0],"point estimate")
    after,right = calls(adjusted,False)
    rows = []
    for cell,(pages,_,sd) in data.items():
        blocks = {}
        for p,g in zip(pages,groups(pages),strict=True):
            blocks.setdefault(g,set()).add(p)
        rows.append((*cell,len(pages),f"{sd:.9f}",len(set(pages)),len(blocks),
                     sum(len(v)==1 for v in blocks.values()),*fmt(original[cell]),
                     *fmt(adjusted[cell][1:]),left[cell],right[cell],int(left[cell]!=right[cell])))
    save("intervals","task reading arm lines sd pages leaves singletons mean page_low page_high "
         "leaf_low leaf_high page_test leaf_test crossed", rows)
    save("calls","task page leaf changed",[(n,before[n],after[n],int(before[n]!=after[n])) for n in before])
    print("Leaf",after, "crossings", [r[:3] for r in rows if r[-1]])


if __name__=="__main__":
    main()
