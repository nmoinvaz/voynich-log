"""Freeze the disagreement inventory and test clustering on normal-rank assignments."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import sqrt
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t798_controls as spans
from t824_gate import table, require

OUT = HERE.parent/"results/t833"


def generator(arm,trial,purpose):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([833,arm,trial,purpose])))


def inventory(zl,it,language):
    ids = [k for k in zl if k in it and zl[k] and it[k]]
    it_edges = set(zip(it,list(it)[1:]))
    zl_edges = set(zip(zl,list(zl)[1:]))
    links = [(i,i+1) for i,(k,j) in enumerate(zip(ids,ids[1:]))
             if k[0]==j[0] and (k,j) in it_edges and (k,j) in zl_edges]
    # Keep counts only. Neither the design nor the control tests receive observed flags.
    groups = defaultdict(list)
    for i,k in enumerate(ids):
        groups[k[0],(len(zl[k])-1)//10].append(i)
    strata = [(key,idx,sum(zl[ids[i]]!=it[ids[i]] for i in idx)) for key,idx in groups.items()]
    return Design(ids,links,strata,language)


class Design:
    def __init__(self,ids,links,strata,language):
        self.ids,self.strata = ids,strata
        self.language = np.array([language.get(p,"-") for p,n in ids])
        self.edges = np.array(links,dtype=int).reshape((-1,2))
        self.cont = set(i for _,i in links)
        self.base = np.zeros(len(ids),dtype=np.uint8)
        self.mobile = np.zeros(len(ids),dtype=bool)
        blocks = defaultdict(list)
        for key,idx,count in strata:
            self.base[idx[:count]] = 1
            if 0<count<len(idx):
                self.mobile[idx] = True
                blocks[len(idx)].append(idx)
        self.blocks = [np.asarray(v) for _,v in sorted(blocks.items())]

    def assign(self,rng,rho):
        scores = rng.standard_normal(len(self.ids))
        for i in sorted(self.cont):
            scores[i] = rho*scores[i-1]+sqrt(1-rho*rho)*scores[i]
        flags = np.zeros(len(self.ids),dtype=np.uint8)
        for key,idx,count in self.strata:
            chosen = sorted(idx,key=lambda j:scores[j],reverse=True)[:count]
            flags[chosen] = 1
        return flags

    def shuffle(self,rng,n):
        out = np.tile(self.base,(n,1))
        for index in self.blocks:
            out[:,index] = rng.permuted(out[:,index],axis=2)
        return out

    def verify(self,flags):
        for key,idx,count in self.strata:
            require(np.all(flags[...,idx].sum(axis=-1)==count),"stratum "+str(key))


def stat(flags,edges):
    return (flags[...,edges[:,0]] & flags[...,edges[:,1]]).sum(axis=-1,dtype=np.int64)


def upper(draws,target):
    return int(np.count_nonzero(draws>=target))


def toy(mutate):
    zl = {(p,n):"a" for p,m in [("x",6),("y",4)] for n in range(1,m+1)}
    it = {k:("b" if k[1]<=2 else "a") for k in zl if k!=("x",4)}
    model = inventory(zl,it,{})
    edges = model.edges
    if mutate:
        edges = np.vstack([edges,[2,3]])
    require(edges.tolist()==[[0,1],[1,2],[3,4],[5,6],[6,7],[7,8]],"bridged gap or page")
    tally = Counter()
    for x,y in product(combinations(range(5),2),combinations(range(5,9),2)):
        flags = np.zeros(9,dtype=np.uint8)
        flags[list(x+y)] = 1
        model.verify(flags)
        tally[int(stat(flags,edges))] += 1
    # Three of ten x choices and three of six y choices give one adjacent pair.
    require(tally=={0:21,1:30,2:9},"enumerated distribution")
    require(upper(np.array(list(tally.elements())),1)==39,"inclusive tail")
    model.verify(model.shuffle(generator(0,0,1),100))
    require(inventory(it,zl,{}).edges.tolist()==edges.tolist(),"symmetric omission")
    other = {("a",1):"a"*10,("a",2):"b"*11,("a",3):"c"*11,("a",4):""}
    fixed = inventory(other,dict(other),{})
    require(len(fixed.strata)==2 and not fixed.mobile.any() and len(fixed.ids)==3,"bins and empty lines")
    return table("S assignments at_or_above",[(i,tally[i],sum(tally[j] for j in tally if j>=i)) for i in sorted(tally)])


def lines(dl):
    paths = [dl/"ivtff"/(rd+"-n.txt") for rd in ("ZL3b","IT2a")]
    zl,it = [{k:l.stream for k,l in spans.read(path).items()} for path in paths]
    meta,_ = spans.iv.read(paths[0])
    return zl,it,{p:h.get("L","-") for p,h in meta.items()},paths


def frozen(dl):
    zl,it,language,paths = lines(dl)
    shared = zl.keys() & it.keys()
    counts = len(zl),len(it),len(shared),sum(zl[k]==it[k] for k in shared)
    require(counts==(4119,4118,4118,2457),"T798 totals "+str(counts))
    model = inventory(zl,it,language)
    sources = [(p.name,sha256(p.read_bytes()).hexdigest(),n,counts[2],counts[3])
               for p,n in zip(paths,counts)]
    anchors = table("source sha256 numbered_P common_P identical_P",sources)
    bins = table("page length_min length_max lines disagreements",
                 [(p,10*b+1,10*b+10,len(idx),n) for (p,b),idx,n in model.strata])
    return model,{"anchors":anchors,"bins":bins}


def controls(dl):
    check = toy(False)
    model,outputs = frozen(dl)
    outputs["toy"] = check
    # Check permutations without examining the actual membership of a single flag.
    model.verify(model.shuffle(generator(0,1,2),8))
    rows,summary = [],[]
    for arm,name,rho in [(1,"negative",0.),(2,"plant",.35)]:
        hits = 0
        for i in range(1,101):
            flags = model.assign(generator(arm,i,1),rho)
            model.verify(flags)
            s = int(stat(flags,model.edges))
            shuffled = model.shuffle(generator(arm,i,2),999)
            values = stat(shuffled,model.edges)
            ge = upper(values,s)
            called = int(ge+1<=50)
            hits += called
            rows.append([name,i,s,int(values.sum()),int(np.sum(values==s)),ge,f"{(ge+1)/1000:.3f}",called])
        summary.append([name,hits,100,"pass" if (hits<=10 if arm==1 else hits>=80) else "fail"])
        print(summary[-1],flush=True)
    outputs["trials"] = table("arm trial synthetic_S null_sum ties at_or_above p called",rows)
    outputs["gate"] = table("arm called trials gate",summary)
    return outputs


if __name__=="__main__":
    if "--mutate=bridge" in sys.argv:
        toy(True)
        raise RuntimeError("missed broken boundary")
    for name,blob in controls(Path(sys.argv[1])).items():
        path = OUT/(name+".csv")
        if "--verify" in sys.argv:
            require(path.read_bytes()==blob,"replay "+name)
        else:
            path.write_bytes(blob)
