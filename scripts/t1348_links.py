"""Measure the GC word profiles and the page-conditional ending link."""
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1318_reviewed import hard_split
from t1318_recount import near_copy


def information(a,b):
    x,y=Counter(a),Counter(b)
    n=len(a)
    return math.fsum(k*math.log(k*n/(x[i]*y[j])) for (i,j),k in Counter(zip(a,b)).items())/n


def excess(pairs,rng,local):
    pages,left,right=zip(*pairs)
    strata=defaultdict(list)
    for i,page in enumerate(pages):
        strata[page if local else "all"].append(i)
    values=[]
    for _ in range(20):
        alt=list(right)
        for group in strata.values():
            shuffled=[right[i] for i in group]
            rng.shuffle(shuffled)
            for i,w in zip(group,shuffled): alt[i]=w
        values.append(information(left,alt))
    return information(left,right)-mean(values),values


def profile(paras,local,rng):
    lines=[(p["page"],line) for p in paras for line in p["lines"]]
    codes=hard_split([w for _,l in lines for w in l])
    within=[(pg,*codes[w]) for pg,l in lines for w in l]
    pairs=[(pg,codes[x],codes[y]) for pg,l in lines for x,y in zip(l,l[1:])
           if not local or not near_copy(x,y)]
    if not local: base,db=excess(within,rng,False)
    scores,errors=[],[]
    for i,j in ([(1,1)] if local else [(1,0),(1,1),(0,0)]):
        a,da=excess([(p,x[i],y[j]) for p,x,y in pairs],rng,local)
        if local: base,db=excess(within,rng,True)
        ratio=a/base
        scores.append(ratio)
        errors.append(se([(x-ratio*y)/base for x,y in zip(da,db)]))
    return scores,errors


def verify(mutate):
    require(near_copy("xy","x") and not near_copy("xy","ab"),"one edit")
    require((information("aabb","aabb") > .6)!=mutate,"table MI")


def run(dl,out):
    d=load(dl)
    r=Record(out)
    a,b,ea,eb=[],[],[],[]
    natural=[(.09,.25),(.08,.23),(.10,.33),(.08,.19),(.07,.17),(.09,.28)]
    for lg in LANG:
        vals,errors=profile(d.P[lg],False,Random(367))
        a.extend(vals)
        ea.extend(errors)
        vals,errors=profile(d.P[lg],True,Random(368))
        b.extend(vals)
        eb.extend(errors)
    r.put("7a",all(lo/1.5<=x<=1.5*hi for (lo,hi),x in zip(natural,a)),a,ea,"paired excess n=20")
    # The same 20 interleaved page groups define the jackknife.
    page_order={}
    for name in ("ZL3b","IT2a","GC2a"):
        lines=d.text.splitlines() if name=="GC2a" else (dl/(name+"-n.txt")).read_text().splitlines()
        _,records,_=parse(lines)
        for lg,page,*rest in records:
            if lg=="A": page_order.setdefault(page,len(page_order)%20)
    jack=[]
    for j in range(20):
        subset=[p for p in d.P["A"] if page_order[p["page"]]!=j]
        jack.append(profile(subset,True,Random(368))[0][0])
    save(out,"jackknife","block ratio",enumerate(jack))
    err=pstdev(jack)*math.sqrt(19)
    verdicts=[]
    for v,lo,g in zip(b,(.077,.072),(.031,.036)):
        verdicts.append("agreement-like" if v>=max(lo/1.5,2*g) else "copy-driven" if v<1.5*g else "undecided")
    jz=(b[0]-.062)/err
    save(out,"ending","layout ratio threshold jack_se z opposite",[
        ("A",b[0],.062,err,jz,int(jz>=1.645)),("B",b[1],.072,"","",0)])
    r.put("7b","agreement-like" not in verdicts,b,eb,"page excess n=20"," / ".join(verdicts))
    r.finish("links")


if __name__=="__main__":
    cli(run,verify)
