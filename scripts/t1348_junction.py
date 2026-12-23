"""Fixed-left junction tests, conditional information and page folds."""
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
import mx
from t331_edge_chained import cmi
import t384_memorized as freq


def qerr(xs,idx):
    rng=Random(1348)
    n=len(xs)
    return stdev([xs[min(n-1,int(n*rng.betavariate(idx+1,n-idx)))] for _ in range(2000)])


def permute(names,rng,d):
    order=list(names)
    rng.shuffle(order)
    for i,a in enumerate(names):
        if order[i]==a-d:
            for _ in range(20):
                j=rng.randrange(len(order))
                if i!=j and order[i]!=names[j]-d:
                    order[i],order[j]=order[j],order[i]
                    break
    return order


def test(units,gap,rng,vertical=False):
    blocks=[]
    seqs=([p["lines"] for p in units] if vertical else [l for p in units for l in p["lines"]])
    for seq in seqs:
        moving=list(range(gap+(gap==1 and not vertical),len(seq)-1))
        blocks.append((seq,moving))
    def calc(shuffle):
        pairs=[]
        for seq,ix in blocks:
            target=list(range(len(seq)))
            if shuffle and len(ix)>1:
                target[ix[0]:ix[-1]+1]=permute(ix,rng,gap)
            if vertical:
                pairs.extend((seq[i-1][0][0],seq[target[i]][0][0]) for i in range(1,len(seq)))
            else:
                pairs.extend((seq[i-1][-1],seq[target[i]][0]) for i in range(1,len(seq)))
        return mx.mi(pairs),sum(a==b for a,b in pairs)
    if gap!=1:
        for _ in range(200):
            for _,ix in blocks:
                if len(ix)>1: permute(ix,rng,gap)
        return
    mi,n=calc(False)
    m,s=zip(*(calc(True) for _ in range(200)))
    return zval(mi,m),n/mean(s),zval(n,s),n*se(s)/mean(s)**2,mi>max(m),n<min(s)


def direction(units):
    pairs=[(p,i==len(l)-1,i==1 and i!=len(l)-1,x[-1],y[0],y[1:])
           for p,u in enumerate(units) for l in u["lines"]
           for i,(x,y) in enumerate(zip(l,l[1:]),1) if len(y)>1]
    rng=Random(3)
    for pos,cond in [(4,5),(5,4)]:
        strata=defaultdict(list)
        for i,v in enumerate(pairs):
            strata[v[:3]+(v[cond],)].append(i)
        x,y,z=([v[k] for v in pairs] for k in (3,pos,cond))
        null=[]
        for _ in range(100):
            alt=y[:]
            for group in strata.values():
                vals=[y[i] for i in group]
                rng.shuffle(vals)
                for k,v in zip(group,vals): alt[k]=v
            null.append(cmi(x,alt,z))
        yield zval(cmi(x,y,z),null)


def common(lines,lg,rng):
    pairs=freq.pairs(lines,lg)
    cl,choices=freq.classes(pairs)
    pages=sorted({x[0] for x in pairs})
    order=pages[:]
    rng.shuffle(order)
    score=freq.score(pairs,cl,choices,{p:i%2 for i,p in enumerate(order)})
    obs=freq.rho(score,pages)[0]
    draws=sorted(freq.rho(score,[rng.choice(pages) for p in pages])[0] for _ in range(300))
    return [obs,draws[7],draws[291]],[0,qerr(draws,7),qerr(draws,291)]


def run(dl,out):
    d=load(dl)
    r=Record(out)
    a,b,c,ba,ca,dirs,f,fe=[],[],[],[],[],[],[],[]
    rng=Random(384)
    for lg in LANG:
        pg=d.P[lg]
        rand=Random(20 if lg=="A" else 1020)
        z,ratio,sz,e,mok,sok=test(pg,1,rand)
        require(mok and sok,"junction outside null range")
        a.append(z)
        b.extend([ratio,sz])
        ba.extend([e,zerr(sz,200)])
        for gap in [2,3]: test(pg,gap,rand)
        _,ratio,sz,e,_,ok=test(pg,1,rand,True)
        require(ok,"opening outside null range")
        c.extend([ratio,sz])
        ca.extend([e,zerr(sz,200)])
        dirs.extend(direction(pg))
        x,y=common(d.L,lg,rng)
        f.extend(x)
        fe.extend(y)
    r.put("2a",min(a)>=4,a,[zerr(z,200) for z in a],"normal z n=200")
    for k,v,err in [("2b",b,ba),("4c",c,ca)]:
        r.put(k,max(v[1::2])<=-4,v,err,"paired count mean and normal z n=200")
    r.put("3a",all(x>=3 and x>y for x,y in zip(dirs[::2],dirs[1::2])),dirs,
          [zerr(z,100) for z in dirs],"normal z n=100")
    r.put("3b",f[1]>-.51 and f[4]>-.83,f,fe,"empirical order statistics n=300")
    r.finish("junction")


def verify(mutate):
    require(permute([2,3],Random(4),1)==([3,2] if mutate else [2,3]),"self-pair repair")
    require(qerr([0]*10,2)==0,"flat bootstrap")


if __name__=="__main__":
    cli(run,verify)
