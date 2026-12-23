"""Reconstruct page halves, calibration and control trials."""
import math
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean, pstdev, stdev

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1459_blind import headers, parse, require, standard, write

MIN_HALF, POWER_BAR, Z_BAR = 5, .80, 2
GRID = (.05, .075, .10, .125, .15, .20, .25, .30)
NOBS, NSIM, NPOWER, NCAL, NEXTRA = 2000, 300, 50, 20, 200


def side(panel):
    match = re.match(r"f(\d+)([rv])",panel)
    return int(match[1]),match[2]


def corpus(data,keep=True):
    texts = {}
    info = {}
    for label,name in (("ZL","ZL3b-n.txt"),("IT","IT2a-n.txt")):
        raw = (data/name).read_text().splitlines()
        meta = headers(raw)
        if label=="ZL":
            for pg,fields in meta.items():
                info.setdefault(side(pg),tuple(fields.get(k) for k in "QLHI"))
        if not keep:
            raw = [re.sub(r"\{[^}]*\}","",s) for s in raw]
        texts[label] = [(meta[pg]["L"],pg,loc,line) for pg,loc,line in parse(raw)]
    return texts,info


def frame(w,g):
    if g not in w:
        return None
    start = w.index(g)
    length = w.count(g)
    if w[start:start+length] != (g,)*length:
        return None
    return (w[:start],w[start+length:]),min(4,length)


class Runs:
    def __init__(self,lines,layout,g):
        groups = defaultdict(list)
        for lang,pg,_,line in lines:
            if lang==layout:
                groups[side(pg)].append(line)
        self.runs = []
        self.sizes = []
        frames = {}
        for pg,rows in groups.items():
            for j,line in enumerate(rows):
                half = int(j>=len(rows)//2)
                for word in line:
                    token = frame(word,g)
                    if token:
                        key,n = token
                        if key not in frames:
                            frames[key]=len(frames)
                            self.sizes.append(0)
                        k = frames[key]
                        self.sizes[k]+=1
                        self.runs.append((pg,k,n,half))
        self.pages = {pg for pg,_,_,_ in self.runs}
        self.counts = defaultdict(int)
        for pg,_,_,h in self.runs:
            self.counts[pg,h]+=1

    def residuals(self,whole,mapping=None,shift=None,share=0,rng=None):
        rows = self.runs
        if shift is not None:
            rows = []
            for page,k,n,h in self.runs:
                pg = mapping[page] if mapping else page
                if rng.random()<share:
                    n = min(4,max(1,n+shift[pg]))
                rows.append((pg,k,n,h))
        sums = [0]*len(self.sizes)
        for _,k,n,_ in rows:
            sums[k]+=n
        means = [a/b for a,b in zip(sums,self.sizes)]
        values = defaultdict(list)
        for pg,k,n,h in rows:
            if mapping and shift is None:
                pg = mapping[pg]
            values[pg if whole else (pg,h)].append(n-means[k])
        return {p:fmean(v) for p,v in values.items() if len(v)>=(10 if whole else MIN_HALF)}


def blocks(pages,info):
    groups = defaultdict(list)
    for index,pg in enumerate(pages):
        groups[info.get(pg)].append(index)
    return [b for b in groups.values() if len(b)>1]


def permutation(n,groups,rng):
    result = list(range(n))
    for group in groups:
        copy = group[:]
        rng.shuffle(copy)
        for j,k in zip(group,copy):
            result[j]=k
    return result


def evaluate(obs, null):
    mu = fmean(null)
    sd = math.sqrt(fmean((x-mu)**2 for x in null)) or 1e-9
    z = (obs-mu)/sd
    u = [(x-mu)/sd for x in null]
    influence = [-v-z*(v*v-1)/2 for v in u]
    return obs,z,stdev(influence)/math.sqrt(len(null))


def metric(e,i,info,rng,name,n):
    if name=="full":
        pages = list(i)
        paired = [j for j,p in enumerate(pages) if p in e]
        x = standard([e[pages[j]] for j in paired])
        y = [i[p] for p in pages]
        def calc(order):
            return sum(a*b for a,b in zip(x,standard([y[order[j]] for j in paired])))
        count = len(paired)
    else:
        pages = sorted(p for p,h in e if h==0 and (p,1) in e and (p,0) in i and (p,1) in i)
        a,b,c,d = [standard([v[p,h] for p in pages]) for v in (e,i) for h in (0,1)]
        pairs = {"x":((a,d),(c,b)), "e":((a,b),), "i":((c,d),), "within":((a,c),(b,d))}[name]
        def calc(order):
            return sum(sum(u[j]*v[k] for j,k in enumerate(order)) for u,v in pairs)/len(pairs)
        count = len(pages)
    groups = blocks(pages,info)
    size = len(pages)
    observed = calc(range(size))
    null = [calc(permutation(size,groups,rng)) for _ in range(n)]
    return (*evaluate(observed,null),count)


def simulated(e,i,info,rng,s,whole=False):
    pages = list(i.pages)
    order = permutation(len(pages),blocks(pages,info),rng)
    mapping = {p:pages[k] for p,k in zip(pages,order)}
    shift = None
    if s:
        moved = {mapping[p] for p,_,_,_ in i.runs}
        shift = {p:rng.choice((1,-1)) for p in e.pages | moved}
    er = e.residuals(whole,None,shift,s,rng)
    ir = i.residuals(whole,mapping,shift,s,rng)
    return metric(er,ir,info,rng,"full" if whole else "x",NSIM)[1]


def trials(e,i,info,rng,share,n,tag,detail):
    negative, positive = [], []
    for k in range(n):
        neg = simulated(e,i,info,rng,0)
        pos = simulated(e,i,info,rng,share)
        negative.append(neg)
        positive.append(pos)
        detail.append(dict(**tag,draw=k+1,negative=neg,positive=pos))
    result = dict(**tag,share=share,draws=n,permutations=NSIM)
    for key,seq,hits in [("neg",negative,sum(x<Z_BAR for x in negative)),
                         ("pos",positive,sum(x>=Z_BAR for x in positive))]:
        p = hits/n
        margin = 1.96*math.sqrt(p*(1-p)/n)
        result.update({key:p,key+"_hits":hits,key+"_mean":fmean(seq),
                       key+"_se":stdev(seq)/math.sqrt(n),key+"_lo":max(0,p-margin),
                       key+"_hi":min(1,p+margin)})
    result["gate"] = "pass" if result["neg"]>=.90 and result["pos"]>=POWER_BAR else "FAIL"
    print(tag,share,result["neg"],result["pos"],result["gate"],flush=True)
    return result


def run(data,out):
    require(os.getenv("PYTHONHASHSEED")=="0" and not sys.flags.ignore_environment,
            "Set PYTHONHASHSEED=0 and allow environment variables")
    grid, controls, detail, summaries, residuals = [],[],[],[],[]
    for mode in ("keep","delete"):
        texts,info = corpus(data,mode=="keep")
        rng = random.Random(4213)
        extra = random.Random(42132)
        # Hold the published grid stop fixed in a separate diagnostic stream.
        fixed = random.Random(4213)
        for text,lines in texts.items():
            for lang in "BA":
                tag = dict(braces=mode,text=text,lang=lang)
                e,i = (Runs(lines,lang,g) for g in "ei")
                if mode=="keep":
                    metric(e.residuals(True),i.residuals(True),info,fixed,"full",NOBS)
                    if lang=="B":
                        for s in GRID[:5]:
                            for _ in range(NCAL):
                                simulated(e,i,info,fixed,s,True)
                    controls.append(trials(e,i,info,fixed,.15,NPOWER,dict(**tag,arm="fixed"),detail))
                    for name in ("x","e","i","within"):
                        metric(e.residuals(False),i.residuals(False),info,fixed,name,NOBS)
                full = metric(e.residuals(True),i.residuals(True),info,rng,"full",NOBS)
                if lang=="B":
                    for share in GRID:
                        vals = [simulated(e,i,info,rng,share,True) for _ in range(NCAL)]
                        grid.append(dict(**tag,share=share,draws=NCAL,plant=fmean(vals),
                                         se=stdev(vals)/math.sqrt(NCAL),target=full[1]))
                        if fmean(vals)>=full[1]:
                            break
                controls.append(trials(e,i,info,rng,share,NPOWER,dict(**tag,arm="original"),detail))
                er,ir = e.residuals(False),i.residuals(False)
                results = {"full":full}
                for name in ("x","e","i","within"):
                    results[name] = metric(er,ir,info,rng,name,NOBS)
                row = dict(**tag,permutations=NOBS,e_runs=len(e.runs),i_runs=len(i.runs))
                for name,(obs,z,se,num) in results.items():
                    row.update({name:obs,name+"_z":z,name+"_se":se,name+"_pages":num})
                summaries.append(row)
                for p in sorted(e.pages|i.pages):
                    for h in (0,1):
                        residuals.append(dict(**tag,page=f"f{p[0]}{p[1]}",half=h+1,
                                              stratum="/".join(x or "-" for x in info[p]),
                                              e_n=e.counts[p,h],i_n=i.counts[p,h],
                                              e=er.get((p,h),""),i=ir.get((p,h),"")))
                if lang=="B":
                    controls.append(trials(e,i,info,extra,.15,NEXTRA,dict(**tag,arm="recheck"),detail))
    for name,rows in [("grid",grid),("controls",controls),("trials",detail),
                      ("correlations",summaries),("residuals",residuals)]:
        write(out/(name+".csv"),rows)


def test(mutate):
    require(side("f89r2")==side("f89r1"),"panels")
    require(frame(tuple("eae"),"e") is None and frame(tuple("aeeeeek"),"e")[1]==4,"runs")
    require(frame(tuple("aie"),"i")[0]==(("a",),("e",)),"frame")
    rows = [("B","f1r","l",[tuple("ea")]*5),("B","f1r","m",[tuple("eea")]*5)]
    e = Runs(rows,"B","e")
    require(e.residuals(False)[((1,"r"),1)]==(-.5 if mutate else .5),"residual")
    require(e.residuals(True)=={(1,"r"):0},"full page")
    require(permutation(3,[[0,2]],random.Random(0))[1]==1,"stratum")
    require(evaluate(1,[-1,1])[1]==1,"population")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
