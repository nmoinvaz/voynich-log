"""Independent margin, split, continuation and within-line tests."""
from pathlib import Path
import sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1348_junction import qerr
from t1348_slots import advance
import t1308_recount as dist
import t1316_recount as freq
import mx
import t407_line_unit as unit


def hidden(d,r):
    pairs=[]
    for lg in LANG:
        lex={w for p in d.P[lg] for l in p["lines"] for w in l[1:]}
        for j,p in enumerate(d.P[lg]):
            lines=p["lines"]
            for i in range(1,len(lines)):
                w=lines[i][0]
                if len(w)>1 and w not in lex and w[1:] in lex:
                    pairs.append((lines[i-1][-1][-1],w,(lg,j,i==len(lines)-1)))
    x=[a for a,_,_ in pairs]
    y=[w[1] for _,w,_ in pairs]
    rng=Random(5)
    blocks=dist.pools_by(key for _,_,key in pairs)
    def mi(v): return mx.mi(list(zip(x,v)))
    z=zval(mi(y),[mi(dist.shuffled(y,blocks,rng)) for _ in range(500)])
    r.put("4b",z<3,[z],[zerr(z,500)],"normal z n=500",f"n={len(pairs)}")


def distance(d,r):
    rng=Random(330)
    def openings(key):
        return dist.Text([[(p["page"],lg,l[0]) for l in p["lines"]] for lg in key for p in d.P[lg]])
    for lg in ("A","B","AB"):
        t=openings(lg)
        a,b=t.w_pools(),t.g_pools()
        advance(rng,a,2000)
        advance(rng,b,4000)
        if lg!="AB": advance(rng,a,2000)
    pairs=[(i,j) for i,j in t.pairs if t.ops[i][0]==t.ops[j][0]]
    def stat(ws):
        return sum(dist.dist(ws[i],ws[j]) for i,j in pairs)
    null=[stat(dist.shuffled(t.ops,a,rng)) for _ in range(2000)]
    z=zval(stat(t.ops),null)
    r.put("4d",z<2,[z],[zerr(z,2000)],"normal z n=2000",f"same initial n={len(pairs)}")


def split(d,r):
    rng=Random(404)
    vocab={w for w,k in Counter(tuple(w) for l in d.L for w in l[2][1:-1]).items() if k>=2}
    heads=defaultdict(list)
    edges=[]
    for i,(_,p,words,_,start,end) in enumerate(d.L):
        if not start:
            heads[p].append((i,tuple(words[0])))
            if i and d.L[i-1][1]==p and not d.L[i-1][-1]:
                edges.append((p,i,tuple(d.L[i-1][2][-1]),tuple(words[0])))
    obs=sum(x+y in vocab for _,_,x,y in edges)/len(edges)
    def redraw():
        hits=0
        for p,i,x,_ in edges:
            pool=heads[p]
            j,y=rng.choice(pool)
            while i==j and len(pool)>1: j,y=rng.choice(pool)
            hits+=x+y in vocab
        return hits/len(edges)
    # Both earlier reference streams use identical line layouts.
    for _ in range(2000): redraw()
    null=[redraw() for _ in range(1000)]
    z=zval(obs,null)
    r.put("4e",z<2,[z,obs-mean(null)],[zerr(z,1000),se(null)],"normal z and mean n=1000")


def continuation(d,r):
    rng=Random(407)
    paras=unit.paras(d.L)
    for _ in range(2):
        for p in paras:
            blocks=defaultdict(list)
            for line in p:
                for k in range(1,len(line)-1): blocks[k].append(0)
            advance(rng,blocks.values(),100)
        for _ in range(500*len(paras)): rng.randrange(len(paras))
    totals=[]
    same,other=[0]*100,[0]*100
    for p in paras:
        (x,y),null,_=freq.stats(p,rng)
        for i,(a,b) in enumerate(null):
            same[i]+=a
            other[i]+=b
        totals.append((x,y,*map(mean,zip(*null))))
    def stat(rows):
        x,y,a,b=map(sum,zip(*rows))
        return math.log(x*b/(a*y))
    bs=sorted(stat([rng.choice(totals) for _ in totals]) for _ in range(500))
    err=se([a/mean(same)-b/mean(other) for a,b in zip(same,other)])
    r.put("4f",bs[12]<=0<=bs[486],[stat(totals),bs[12],bs[486]],
          [err,math.hypot(err,qerr(bs,12)),math.hypot(err,qerr(bs,486))],"paired null n=100 and bootstrap n=500")


def opening(d,r):
    zs=[]
    for lg in LANG:
        rng=Random(11 if lg=="A" else 12)
        rows=[(p["page"],i==len(p["lines"])-1,l) for p in d.P[lg]
              for i,l in enumerate(p["lines"]) if i and len(l)>=6]
        initial=[l[0][0] for _,_,l in rows]
        top={x for x,n in Counter(initial).most_common(7)}
        initial=[x if x in top else "other" for x in initial]
        groups=defaultdict(list)
        data=[]
        for i,(pg,last,l) in enumerate(rows):
            groups[pg,last].append(i)
            data.append(Counter(g for w in l[2:5] for g in w))
        def info(labels):
            tab=defaultdict(Counter)
            for x,c in zip(labels,data): tab[x].update(c)
            cols=sum_c.copy()
            return sum(n*math.log(n*total/(sum(v.values())*cols[y])) for v in tab.values() for y,n in v.items())/total
        sum_c=Counter()
        for c in data: sum_c.update(c)
        total=sum(sum_c.values())
        pools=[v for v in groups.values() if len(v)>1]
        null=[info(dist.shuffled(initial,pools,rng)) for _ in range(1000)]
        zs.append(zval(info(initial),null))
    z=sum(zs)/math.sqrt(2)
    r.put("5a",z<3,[z],[math.hypot(*(zerr(s,1000) for s in zs))/math.sqrt(2)],"combined normal z n=1000")


def verify(mutate):
    require(dist.dist("abc","abc")==int(mutate),"distance")
    require(len(freq.pairs([["x"]*6])[1])==1,"distance window")


def run(dl,out):
    d=load(dl)
    r=Record(out)
    for fn in (hidden,distance,split,continuation,opening):
        fn(d,r)
    r.finish("breaks")


if __name__=="__main__":
    cli(run,verify)
