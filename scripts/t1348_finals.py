"""Compare line and paragraph endings to same-head interiors."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
import t377_paragraph_end_forms as form
from t1348_slots import advance


def buckets(records,kind):
    blocks=defaultdict(list)
    for head,g,p in records:
        if p in ("in",kind):
            blocks[head].append((g,p))
    return list(blocks.values())


def family(records,kind,alpha,rng):
    groups=[]
    for cluster in buckets(records,kind):
        letters,positions=zip(*cluster)
        n=positions.count("in")
        k=len(positions)-n
        groups.append((letters,positions,n,k,Counter(letters)))

    def excess(shuffle):
        vec=Counter()
        norm=0
        for letters,positions,n,k,counts in groups:
            if shuffle:
                if not k or not n:
                    if len(positions)>1: rng.shuffle([0]*len(positions))
                    continue
                positions=list(positions)
                rng.shuffle(positions)
            if n and k:
                hits=Counter(a for a,b in zip(letters,positions) if b==kind)
                norm+=k
                for g in alpha:
                    vec[g]+=hits[g]-k*(counts[g]-hits[g]+.5)/(n+len(alpha)/2)
        return [vec[g]/norm for g in alpha]
    return excess


def corr(x,y):
    a,b=mean(x),mean(y)
    return mean((u-a)*(v-b) for u,v in zip(x,y))/(pstdev(x)*pstdev(y))


def fullness(paras):
    pairs=[]
    for p in paras:
        rows=[l for l in p["lines"][:-1] if len(l)>1]
        widths=[sum(map(len,l[:-1])) for l in rows]
        for line,w in zip(rows,widths):
            if len(rows)>1 and line[-1][-1]=="m":
                pairs.append((w,(sum(widths)-w)/(len(rows)-1)))
    rng=Random(1)
    diff=[x-y for x,y in pairs]
    hits=sum(abs(sum(v*rng.choice((1,-1)) for v in diff))>=abs(sum(diff)) for _ in range(2000))
    x,y=zip(*pairs)
    return 100*(sum(x)/sum(y)-1),(1+hits)/2001


def verify(mutate):
    raw=[("a","m","line"),("a","q","in"),("b","q","line")]
    require(family(raw,"line","mq",Random(1))(False)[0]==(.25 if mutate else .75),"smoothed residual")


def run(dl,out):
    d=load(dl)
    r=Record(out)
    records=form.tokens(d.L)
    alpha=sorted({v[1] for v in records})
    idx=alpha.index("m")
    line=family(records,"line",alpha,Random(375))
    obs=line(False)
    xs=[line(True)[idx] for _ in range(500)]
    delta=obs[idx]-mean(xs)
    z=zval(obs[idx],xs)
    r.put("8a",delta>=.02 and z>=5,[delta,z],[se(xs),zerr(z,500)],"centered mean and normal z n=500")
    rng=Random(377)
    latin=form.pour(d.L,[w for w in map(form.clean,form.bible_u(d.bib,"Latin")) if w])
    for _,_,words,_,_,end in latin:
        if end and words[-1][-1]=="s": rng.random()
    advance(rng,buckets(form.tokens(latin),"para"),1000)
    para=family(records,"para",alpha,rng)
    pv=para(False)
    sim=[para(True) for _ in range(500)]
    mz=zval(pv[idx],[s[idx] for s in sim])
    rho=corr(obs,pv)
    rz=zval(rho,[corr(obs,x) for x in sim])
    r.put("8b",pv[idx]>=.02 and mz>=5 and rz>=3,[pv[idx],mz,rho,rz],
          [0,zerr(mz,500),0,zerr(rz,500)],"normal z n=500")
    vals,err=[],[]
    for lg in LANG:
        x,p=fullness(d.P[lg])
        vals.extend([x,p])
        err.extend([0,math.sqrt(p*(1-p)/2000)])
    r.put("8c",all(x<5 or p>=.01 for x,p in zip(vals[::2],vals[1::2])),vals,err,"sign flips n=2000")
    r.finish("finals")


if __name__=="__main__":
    cli(run,verify)
