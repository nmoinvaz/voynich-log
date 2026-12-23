"""Independent first pass over label and paragraph tokens."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain
from pathlib import Path
from statistics import fmean, median

KEYS = ("length","edge_tv","h2","found","neighbors")


def parse(lines):
    sec = "?"
    for line in lines:
        h = re.match(r"<f\w+>\s+<!.*\$I=(\w)",line)
        if h:
            sec = h[1]
        m = re.match(r"<(f\w+\.\d+\w*),[@+*=~&]?([LP])\w?>\s*(.*)",line)
        if not m:
            continue
        s = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",m[3])
        s = re.sub(r"<[^>]*>|[{},]","",s.replace("<->","."))
        parts = [w for w in s.split(".") if w]
        words = [tuple(re.findall(r"c[tkpf]h|[cs]h|[a-z]",w))
                 for w in parts if re.fullmatch("[a-z]+",w)]
        if words and (m[2]=="P" or len(parts)==len(words)):
            yield m[1],sec,m[2],words


def singles(count):
    return [w for w,n in count.items() if n==1]


def profiles(ws):
    return [Counter(w[i] for w in ws) for i in (0,-1)]


def entropy(ws):
    counts = Counter()
    totals = Counter()
    prev = None
    for w in ws:
        for g in (*w,None):
            counts[prev,g]+=1
            totals[prev]+=1
            prev = g
    counts[None,ws[0][0]]-=1
    totals[None]-=1
    def term(c):
        return sum(n*math.log2(n) for n in c.values() if n)
    return (term(totals)-term(counts))/sum(totals.values())


def tv(a,b):
    na,nb = sum(a.values()),sum(b.values())
    return 1-sum(min(n/na,b[x]/nb) for x,n in a.items())


def cut(ws,m,r):
    return [ws[i] for i in sorted(r.sample(range(len(ws)),min(m,len(ws))))]


def pvalue(key,values,x):
    a = (1+sum(y>=x for y in values))/(len(values)+1)
    b = (1+sum(y<=x for y in values))/(len(values)+1)
    return a if key=="edge_tv" else min(1,2*min(a,b))


class Pool:
    def __init__(self,words):
        self.words = words
        self.freq = Counter(words)
        self.sub = defaultdict(list)
        self.more = defaultdict(list)
        for w in self.freq:
            for i in range(len(w)):
                short = w[:i]+w[i+1:]
                self.sub[i,short].append(w)
                self.more[short].append(w)

    @lru_cache(None)
    def neighbors(self,w):
        hits = dict.fromkeys(self.more.get(w,()))
        for i in range(len(w)):
            short = w[:i]+w[i+1:]
            if short in self.freq:
                hits[short] = None
            hits.update(dict.fromkeys(self.sub.get((i,short),())))
        hits.pop(w,None)
        return tuple(hits)

    def full(self,ws,held):
        def exists(w):
            return self.freq[w]>held.get(w,0)
        return dict(length=fmean(map(len,ws)),found=fmean(exists(w) for w in ws),
                    neighbors=fmean(any(exists(v) for v in self.neighbors(w)) for w in ws))

    def draw(self,r,n):
        c = Counter(r.sample(self.words,n))
        return singles(c),c

    def score(self,ws,held,r,k):
        out = self.full(ws,held)
        edits,hs = [],[]
        for _ in range(k):
            sub = cut(ws,self.m,r)
            edits.append(sum(tv(a,b) for a,b in zip(profiles(sub),self.reference)))
            hs.append(entropy(sub))
        out.update(edge_tv=fmean(edits),h2=fmean(hs))
        return out

    def build(self,n):
        r = random.Random(605)
        draws = [self.draw(r,n) for _ in range(1000)]
        sizes = [len(ws) for ws,_ in draws]
        self.m = min(sizes)
        self.med = median(sizes)
        self.reference = profiles(list(chain.from_iterable(ws for ws,_ in draws)))
        r = random.Random(6050)
        rows = [self.score(ws,c,r,1) for ws,c in draws]
        self.null = {k:sorted(row[k] for row in rows) for k in KEYS}

    def plant(self,v,labels):
        r = random.Random(6040 if v==1 else 6140)
        n = sum(labels.values())
        N = len(self.words)
        if v==1:
            picked = {}
            while len(picked)<len(singles(labels)):
                w = r.choice(self.words)
                if labels[w]<2 and w not in picked and r.random()<(1-(n-1)/N)**(self.freq[w]-1):
                    picked[w] = None
            return list(picked)
        return [w for w,c in self.freq.items() if labels[w]<2 and
                r.random()<c*n/N*(1-(n-1)/(N-1))**(c-1)]


def run(data,out):
    loci = list(parse((data/"ivtff/ZL3b-n.txt").read_text().splitlines()))
    def words(kind):
        return [w for _,_,t,ws in loci if t==kind for w in ws]
    text,labels = words("P"),Counter(words("L"))
    n = sum(labels.values())
    pool = Pool(text)
    pool.build(n)
    records = [["arm","measure","value","p","hits","checks"]]
    for name,value in zip(("tokens","oneoffs","running","median","cut"),
                          (n,len(singles(labels)),len(text),pool.med,pool.m)):
        records.append(["counts",name,value,"","",""])
    print(records[1:],flush=True)
    def evaluate(name,ws,held,seed):
        row = pool.score(ws,held,random.Random(seed),30)
        flags = []
        for k in KEYS:
            p = pvalue(k,pool.null[k],row[k])
            records.append([name,k,row[k],p,"",""])
            flags.append(p<.05)
        return sum(flags)
    for v,reps in [(1,200),(2,1000)]:
        r = random.Random(6041 if v==1 else 6141)
        hits = Counter()
        for _ in range(reps):
            ws,held = pool.draw(r,n)
            row = pool.score(ws,held,r,30)
            for k in KEYS:
                hits[k] += pvalue(k,pool.null[k],row[k])<.05
        for k in KEYS:
            records.append(["calibration"+str(v),k,hits[k]/reps,"",hits[k],reps])
        sample = pool.plant(v,labels)
        diff = evaluate("plant"+str(v),sample,Counter(sample),6040+100*(v-1))
        print("control",v,hits,len(sample),diff,flush=True)
    ws = singles(labels)
    r = random.Random(6042)
    evaluate("shuffle",[tuple(r.sample(w,len(w))) for w in ws],{},6042)
    evaluate("drop",[w[:-1] for w in ws if len(w)>1],{},6042)
    evaluate("exploratory",ws,{},6050)
    for k,vs in pool.null.items():
        records.append(["median",k,median(vs),"","",""])
    with (out/"blind.csv").open("w",newline="") as file:
        csv.writer(file,lineterminator="\n").writerows(records)


def toy(mutate):
    rows = list(parse(["<f1r> <! $I=H>", "<f1r.1,@L0> ch,or.a", "<f1r.2,+L0> c.?",
                       "<f1r.3,+P0> x.?<->b"]))
    assert len(rows)==2 and rows[0][-1][0]==("ch","o","r") and len(rows[1][-1])==2
    p = Pool(list(map(tuple,["a","ab","ab","ac","zz"])))
    assert set(p.neighbors(("a","b")))=={("a",),("a","c")}
    assert len(p.neighbors(("z","z")))==(1 if mutate else 0)
    assert entropy([("a",),("a",)])==0
    assert pvalue("length",[1,2,3],4)==.5 and pvalue("edge_tv",[1,2,3],4)==.25


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
