"""Blind reconstruction of cross-fold strata, distances and control streams."""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import fmean


def require(ok,msg):
    if not ok:
        raise SystemExit(msg)


def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def parse(lines):
    headers,words={},defaultdict(list)
    for s in lines:
        h=re.match(r"<(f\d+[rv])\d?>",s)
        if h:
            headers.setdefault(h[1],dict(re.findall(r"\$(\w)=(\w)",s)))
        m=re.match(r"<(f\d+[rv])\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)",s)
        if m and headers[m[1]].get("L") in ("A","B"):
            x=re.sub(r"\[([^\]]*)\]",lambda a:a[1].partition(":")[0],m[2])
            x=re.sub(r"<[^>]*>|[{}]","",re.sub(r"<[-~]>",".",x))
            words[m[1]].extend(w for w in re.split("[.,]",x) if re.fullmatch("[a-z]+",w))
    return headers,dict(words)


def strata(meta,words):
    leaves=defaultdict(list)
    for pg,ws in words.items():
        h=meta[pg]
        if len(ws)>=30 and h.get("B","").isdigit():
            leaves[h["Q"],h["L"],h["F"],int(h["B"])].append(pg)
    groups=defaultdict(list)
    for (q,l,f,s),(r,k,g,t) in combinations(leaves,2):
        if (q,l)==(r,k) and s!=t and (f<"m")!=(g<"m"):
            pages=list(product(leaves[q,l,f,s],leaves[r,k,g,t]))
            groups[q+l+str(s+t)].append((abs(s-t),pages))
    return {key:v for key,v in groups.items() if len({x for x,_ in v})>1}


def distance(a,b):
    n,m=sum(a.values()),sum(b.values())
    sq=sum((a[w]/n-b[w]/m)**2 for w in sorted(a.keys()|b.keys()))
    return 1000*(sq-1/n-1/m)


def values(groups,corpus):
    hist={p:Counter(ws) for p,ws in corpus.items()}
    return {key:[fmean(distance(hist[a],hist[b]) for a,b in pairs) for _,pairs in group]
            for key,group in groups.items()}


def path_ranks(meta,corpus):
    pages=defaultdict(list)
    for pg,ws in corpus.items():
        if meta[pg]["Q"]=="M" and len(ws)>=30:
            pages[int(meta[pg]["B"])].append(Counter(ws))
    costs={(s,t):fmean(distance(a,b) for a,b in product(pages[s],pages[t]))
           for s,t in combinations(sorted(pages),2)}
    return sorted((sum(costs[tuple(sorted(edge))] for edge in zip(path,path[1:])),path)
                  for path in permutations(sorted(pages)) if path[0]<path[-1])


def test(groups,ys,n=10000):
    rng=random.Random(1482)
    fixed=[]
    for key,y in ys.items():
        x=[a for a,_ in groups[key]]
        avg=fmean(x)
        fixed.append(([a-avg for a in x],y))
    denom=sum(v*v for x,_ in fixed for v in x)
    observed=sum(a*b for x,y in fixed for a,b in zip(x,y))
    hi=lo=0
    for _ in range(n):
        z=0
        for x,y in fixed:
            copy=y[:]
            rng.shuffle(copy)
            z+=sum(a*b for a,b in zip(x,copy))
        hi+=z>=observed-1e-12
        lo+=z<=observed+1e-12
    return dict(slope=observed/denom,p=(1+hi)/(1+n),reverse=(1+lo)/(1+n))


def simulate(meta,words,seed,mode):
    rng=random.Random(seed)
    output={}
    for lang in "AB":
        pages=[pg for pg in words if meta[pg]["L"]==lang]
        book=[w for pg in pages for w in words[pg]]
        sheets=list(dict.fromkeys((meta[p]["Q"],meta[p].get("B")) for p in pages))
        if mode=="shuffle":
            rng.shuffle(sheets)
        if mode!="binding":
            pages.sort(key=lambda p:(meta[p]["Q"],sheets.index((meta[p]["Q"],meta[p].get("B")))))
        stream=[]
        for p in pages:
            start=len(stream)
            for _ in words[p]:
                if stream and rng.random()<.5:
                    stream.append(stream[rng.randrange(max(0,len(stream)-150),len(stream))])
                else:
                    stream.append(rng.choice(book))
            output[p]=stream[start:]
    return output


def run(data,out):
    meta,words=parse((data/"ivtff/ZL3b-n.txt").read_text().splitlines())
    groups=strata(meta,words)
    details=[dict(stratum=k,distance=x,pages=" ".join(a+"-"+b for a,b in pairs))
             for k,v in groups.items() for x,pairs in v]
    save(out/"pairs.csv",details)
    scores,paths=[],[]
    def rank(name,corpus):
        for j,(cost,path) in enumerate(path_ranks(meta,corpus),1):
            paths.append(dict(name=name,rank=j,cost=cost,path="-".join(map(str,path))))
    positives=0
    negatives=True
    for mode in ("nest","binding","shuffle"):
        batch=[]
        for seed in range(21,26):
            name=mode+str(seed)
            corpus=simulate(meta,words,seed,mode)
            y=values(groups,corpus)
            batch.append(y)
            row=test(groups,y)
            scores.append(dict(name=name,**row))
            if mode=="nest":
                positives+=row["p"]<.05
                rank(name,corpus)
        pooled={k:list(map(fmean,zip(*(ys[k] for ys in batch)))) for k in groups}
        row=test(groups,pooled)
        scores.append(dict(name=mode+"5",**row))
        if mode!="nest":
            negatives &= 2*min(row["p"],row["reverse"])>=.05
    print("Provisional controls",positives,negatives,flush=True)
    y=values(groups,words)
    for label in ["all","langA","langB",*sorted({k[0] for k in groups})]:
        sub={k:v for k,v in y.items() if label in ("all","lang"+k[1],k[0])}
        if sub:
            scores.append(dict(name=label,**test(groups,sub)))
    rank("manuscript",words)
    print(len(groups),len(details),sum(len(p) for v in groups.values() for _,p in v))
    save(out/"scores.csv",scores)
    save(out/"paths.csv",paths)


def toy(mutate):
    h,w=parse(["<f1r> $Q=A $F=a $B=1 $L=A","<f1r.1,@P0> a{b}<->c,d<~>[e:f]"])
    require(w["f1r"]==["ab","c","d","e"],"parse")
    require(distance(Counter("a"),Counter("b"))==0,"distance")
    groups={"AA5":[(1,[]),(3,[])]}
    got=test(groups,{"AA5":[2,6]},40)
    require(got["slope"]==(1 if mutate else 2),"slope")
    require(got["reverse"]==1 and 0<got["p"]<1,"tails")
    meta={str(i):dict(Q="M",B=str(i)) for i in range(1,6)}
    require(len(path_ranks(meta,{p:["x"]*30 for p in meta}))==60,"reversals")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
