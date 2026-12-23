"""Word structure statistics. Reuse the item libraries for token features."""
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
import mx
from anomaly_map import one_off
import t395_slot_columns as slot
import t412b_run_lengths as runs
import t412c_bench_gallows as bench
import t412d_switch_map as switch
import t419b_paradigms as body
import t419d_length_budget as length


def cut(pairs,i,j):
    def strip(w):
        return w[i:len(w)-j] or ("-",)
    return [(strip(x),strip(y)) for x,y in pairs]


def core(d,r):
    a,b,c,ea,ec=[],[],[],[],[]
    rng=Random(395)
    for lg in LANG:
        words=[w for line in d.groups[lg] for w in line[2]]
        pairs=[(tuple(x),tuple(y)) for l in d.groups[lg] for x,y in zip(l[2],l[2][1:])]
        rnd=Random(2)
        samples=[]
        for _ in range(10):
            sub=rnd.sample(pairs,4000)
            samples.append([mx.pair_excess(cut(sub,i,j)) for i,j in [(0,0),(1,1),(1,0)]])
        base=mean(v[0] for v in samples)
        for k in (1,2):
            ratio=mean(v[k] for v in samples)/base
            a.append(ratio)
            ea.append(se([(v[k]-ratio*v[0])/base for v in samples]))
        far=[(x,y) for x,y in pairs if x!=y and not one_off(x,y)]
        grid={(i,j):mx.pair_excess(cut(far,i,j),3) for i in range(3) for j in range(3)}
        b.extend(max(grid,key=grid.get))
        shapes=slot.voy(words)[0]
        tc,h=slot.tc(shapes)
        cols=list(zip(*shapes))
        null=[slot.tc(list(zip(*(rng.sample(col,len(col)) for col in cols))))[0] for _ in range(20)]
        c.append((tc-mean(null))/h)
        ec.append(se(null)/h)
    r.put("1a",min(a[0]-a[1],a[2]-a[3])>=.30,a,ea,"paired samples n=10")
    r.put("1b",min(b)>=1,b)
    r.put("1c",min(c)>=.05,c,ec,"column permutations n=20")


def groups(tokens,col):
    indexes=defaultdict(list)
    for i,row in enumerate(tokens):
        indexes[row[col]].append(i)
    return list(indexes.values())


def advance(rng,blocks,n):
    sizes=[len(v) for v in blocks if len(v)>1]
    for _ in range(n):
        for k in sizes:
            rng.shuffle([0]*k)


def frame(tokens,rng,score):
    pages=groups(tokens,0)
    null=[]
    if score:
        values=[v[2] for v in tokens]
        frames=[v[1] for v in tokens]
        h=runs.H(Counter(values))
        for _ in range(100):
            alt=values[:]
            for block in pages:
                shuffled=[values[i] for i in block]
                rng.shuffle(shuffled)
                for j,t in zip(block,shuffled): alt[j]=t
            null.append(runs.mi(alt,frames))
        result=(runs.mi(values,frames)-mean(null))/h,se(null)/h
    else:
        advance(rng,pages,100)
        result=None
    # Half-page samples affect the next draw stream, even when no interval is requested.
    for _ in range(200):
        advance(rng,rng.sample(pages,len(pages)//2),5)
    return result


def context(tokens,rng,score):
    blocks=groups(tokens,1)
    values=[v[2] for v in tokens]
    frames=[v[1] for v in tokens]
    z=[]
    for col in (3,4,5,0):
        if not score or col in (3,0):
            advance(rng,blocks,40)
            continue
        side=[v[col] for v in tokens]
        observed=runs.cmi(values,side,frames)
        null=[]
        for _ in range(40):
            copy=values[:]
            for block in blocks:
                shuffled=[values[i] for i in block]
                rng.shuffle(shuffled)
                for j,t in zip(block,shuffled): copy[j]=t
            null.append(runs.cmi(copy,side,frames))
        z.append(zval(observed,null) if pstdev(null) else 0.)
    return max(z) if z else None


def switches(d,r,out):
    a,b=Random(4122),Random(4124)
    # Advance over preceding reference samples by their stratum sizes only.
    for lang in ("Latin","Italian","German"):
        lines=runs.pour(d.L,[w for w in (runs.norm(t) for t in runs.bible_u(d.bib,lang)) if w])
        letters=Counter(m[1] for l in lines for w in l[2] for m in re.finditer(r"(.)\1+","".join(w)))
        for g,n in letters.most_common():
            if n>=400: frame(runs.runs(lines,g),a,False)
        if lang=="Latin": latin=lines
        for last,k in ((True,3),(False,2)):
            for x,y in switch.top_pairs(lines,last,k):
                tok=switch.tok(lines,switch.pair_fn(x,y,last))
                if lang=="Latin" and last and "first" not in locals(): first=tok
                common=switch.common(tok)
                frame(common,b,False)
                context(common,b,False)
    for p in (1.,.5):
        frame(runs.runs(runs.redraw(latin,"r",p,Random(4122)),"r"),a,False)
    advance(b,groups(first,0),1)
    frame(switch.common(first),b,False)
    context(switch.common(first),b,False)
    vals,errs,ctx,free,detail=[],[],[],[],[]
    for lg in LANG:
        lines=d.groups[lg]
        for g in "ei":
            tokens=runs.runs(lines,g)
            v,e=frame(tokens,a,True)
            vals.append(v)
            errs.append(e)
            context(tokens,a,False)
        for name,fn in switch.VOY.items():
            tokens=switch.common(fn(lines))
            v,e=frame(tokens,b,True)
            z=context(tokens,b,True)
            call="spelled" if v>=.5 else "context-set" if z>=4 else "free stroke" if z<3 else "unclear"
            if name in ("e-run","i-run"): free.append(call=="free stroke")
            elif lg=="B" or name in ("ch/sh","q before o","a/o before closer","l/r last"):
                ctx.append(call=="context-set")
            detail.append([lg,name,len(tokens),v,z,call])
    save(out,"switches","layout switch tokens R z call",detail)
    r.put("1d",max(vals)<.586,vals,errs,"page permutations n=100")
    r.put("1f",all(ctx),[sum(ctx),len(ctx)])
    r.put("1g",all(free),[sum(free),len(free)])


def gallows(d,r):
    rng=Random(4123)
    rows=bench.tokens(d.L,"AB")
    pairs=bench.pairs(rows)
    positions=defaultdict(list)
    ids={}
    for i,line in enumerate(rows):
        for j,v in enumerate(line):
            positions[v[:2][0],v[1]].append((i,j))
            ids[i,j]=v[2]
    obs=bench.agree(rows,pairs,ids)
    draws=[]
    for _ in range(500):
        new={}
        for keys in positions.values():
            vals=[ids[k] for k in keys]
            rng.shuffle(vals)
            new.update(zip(keys,vals))
        draws.append(bench.agree(rows,pairs,new))
    x,y=([a[k] for a in draws] for k in ("BP","PP"))
    z=zval(obs["BP"],x)
    m,n=mean(x),mean(y)
    u,v=obs["BP"]/m-1,obs["PP"]/n-1
    ratio=u/v
    delta=[(-a*(1+u)/m+ratio*b*(1+v)/n)/v for a,b in zip(x,y)]
    r.put("1e",z>=3 and ratio>=.5,[z,ratio],[zerr(z,500),se(delta)],"normal z and paired ratio n=500")


def closer(d,r):
    vals,errs,delta,de,good,budget=[],[],[],[],[],[]
    for lg,half,nat,minimum,cutoff in [("A",.155,.429,.42,-.140),("B",.160,.46,.4,-.176)]:
        lines=d.groups[lg]
        tokens=body.tokens(lines,body.split_voy)
        pages,ids,end=([v[j] for v in tokens] for j in (0,1,2))
        h=body.H(Counter(end))
        rng=Random(4192)
        null=[body.mi(body.shuffle_in(end,pages,rng),ids) for _ in range(50)]
        ex=body.mi(end,ids)-mean(null)
        share=ex/h
        best=body.kmeans(ids,end,3,rng,20)[0]
        dist=[body.kmeans(ids,body.shuffle_in(end,pages,rng),3,rng,5)[0] for _ in range(10)]
        q=(best-mean(dist))/ex
        vals.extend([share,q])
        errs.extend([se(null)/h,math.hypot(se(dist),q*se(null))/ex])
        good.append(half<share<nat and q>=minimum)
        t=length.m1_tokens(lines,length.split_voy,length.G.findall)
        rng=Random(4194)
        xs=[length.corr(length.strat_shuffle(t,rng)) for _ in range(200)]
        diff=length.corr(t)-mean(xs)
        z=diff/pstdev(xs)
        delta.extend([diff,z])
        de.extend([se(xs),zerr(z,200)])
        budget.append(diff<cutoff and diff<=-.05 and z<=-3)
    r.put("1h",all(good),vals,errs,"R n=50 and Q3 n=10 propagated")
    r.put("1i",all(budget),delta,de,"mean and normal z n=200")


def verify(mutate):
    require(cut([("abc","ax")],1,1)==[("b",("-",))],"empty cut")
    require(len(groups([[1,2],[1,3]],int(mutate)))==1,"page strata")


def run(dl,out):
    d=load(dl)
    r=Record(out)
    core(d,r)
    gallows(d,r)
    closer(d,r)
    r.finish("slots")
    r=Record(out)
    switches(d,r,out)
    r.finish("contexts")


if __name__=="__main__":
    cli(run,verify)
