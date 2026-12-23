"""Opening concentration, section chains, end lock and matched label rates."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1348_junction import qerr
from t1339_recount import count


def concentration(d,r):
    rng=Random(611)
    vals,err=[],[]
    # Keep one random stream across both layouts.
    lines={lg:[[("".join(w) if w[0]=="y" else None) for w in row]
               for p in d.P[lg] for row in p["lines"]] for lg in LANG}
    obs={lg:Counter(row[0] for row in lines[lg] if row[0]) for lg in LANG}
    top={lg:set(sorted(obs[lg],key=lambda w:(-obs[lg][w],w))[:10]) for lg in LANG}
    draws={lg:[] for lg in LANG}
    for _ in range(2000):
        for lg in LANG:
            selected=[y for row in lines[lg] if (y:=rng.choice(row))]
            draws[lg].append((sum(w in top[lg] for w in selected),len(selected)))
    for lg in LANG:
        x,y=zip(*draws[lg])
        div=sum(obs[lg].values())-mean(y)
        share=(sum(obs[lg][w] for w in top[lg])-mean(x))/div
        vals.append(100*share)
        err.append(100*se([(share*b-a)/div for a,b in draws[lg]]))
    r.put("L1",max(vals)<50,vals,err,"paired opening counts n=2000")


def lag(pages):
    n,e=0,0
    for paras in pages:
        c=Counter(x for par in paras for x in par)
        size=sum(c.values())
        if size<3: continue
        m=sum(max(len(par)-2,0) for par in paras)
        e+=m*sum(v*(v-1) for v in c.values())/(size*(size-1))
        n+=sum(a==b for par in paras for a,b in zip(par,par[2:]))
    return n/e


def chain(paras):
    rng=Random(6301)
    starts,inside,trans,pages=[defaultdict(list) for _ in range(4)]
    n=Counter()
    for p in paras: n[p["sec"]]+=len(p["lines"])-1
    layout=[]
    for p in paras:
        s=p["sec"] if n[p["sec"]]>=150 else "rest"
        seq=[line[0][0] for line in p["lines"]]
        pages[p["page"]].append(seq)
        starts[s].append(seq[0])
        inside[s].extend(seq[1:])
        for a,b in zip(seq,seq[1:]): trans[s,a].append(b)
        layout.append((p["page"],s,len(seq)))
    observed=lag(pages.values())
    draws=[]
    for _ in range(1000):
        fake=defaultdict(list)
        for page,s,k in layout:
            seq=[rng.choice(starts[s])]
            for i in range(1,k):
                seq.append(rng.choice(trans.get((s,seq[-1]),inside[s])))
            fake[page].append(seq)
        draws.append(lag(fake.values()))
    draws.sort()
    return observed,.95*draws[949]+.05*draws[950],qerr(draws,949)


def labels(d,r):
    text,lab=[],[]
    by_i,by_l=defaultdict(list),defaultdict(list)
    for line in d.text.splitlines():
        m=re.match(r"<(f\w+?)\.(\d+),([@+=*&~]?)([A-Z]\w*)>\s*(.*)",line)
        if not m or m[3] in ("!","/"): continue
        head=d.hdr.get(m[1],{})
        t=re.sub(r"<[^>]*>","",primary(m[5]).replace("<->","."))
        for w in re.split("[.,]",t):
            if not re.fullmatch("[a-z]+",w): continue
            g=GLYPH.findall(w)
            if len(g)<2: continue
            ok=g[-1] in set("ynrlmsg")
            if m[4][0]=="L": lab.append((head,ok))
            elif m[4][0] in "PRC":
                text.append(ok)
                by_i[head.get("I")].append(ok)
                by_l[head.get("L")].append(ok)
    pools=[]
    for h,_ in lab:
        pool=by_i[h.get("I")]
        pools.append(pool if len(pool)>=300 else by_l[h.get("L")] or text)
    rng=Random(409)
    obs=mean(x for _,x in lab)
    print("eligible labels",len(lab),flush=True)
    draws=sorted(sum(rng.choice(p) for p in pools)/len(lab) for _ in range(2000))
    r.put("10c",draws[10]<=obs<=draws[1989],[obs,draws[10],draws[1989]],
          [0,qerr(draws,10),qerr(draws,1989)],"empirical matched quantiles n=2000")


def lock(sample):
    allglyph=Counter(g for word in sample for g in word)
    ends=Counter(word[-1] for word in sample)
    return sum(v*v/allglyph[g] for g,v in ends.items())/len(sample)


def run(dl,out):
    d=load(dl)
    r=Record(out)
    concentration(d,r)
    vals,err,locks,le,swap=[],[],[],[],[]
    rng=Random(402)
    for lg in LANG:
        observed,lim,e=chain(d.P[lg])
        vals.extend([observed,lim])
        err.extend([0,e])
        words=[w for s in d.groups[lg] for w in s[2]]
        valid=[w for w in words if len(w)>=2]
        dist=[lock(valid[i:i+150]) for i in (rng.randrange(len(valid)-150) for _ in range(200))]
        locks.append(mean(dist))
        le.append(se(dist))
        edits=count(["".join(w) for w in words[:10000]],dict(symbols="glyphs",pool="all"))
        swap.append(edits["swap"]/edits["pairs"])
    r.put("L5",all(x<=y for x,y in zip(vals[::2],vals[1::2])),vals,err,"empirical chain quantile n=1000")
    r.put("10a",min(locks)>.580,locks,le,"window mean n=200")
    r.put("10b",max(swap)<=.0139,swap)
    labels(d,r)
    r.finish("openings")


def verify(mutate):
    require(lock(["ab","ab"])==int(not mutate),"final concentration")
    require(lag([[["x","y","x"]]])==3,"lag-two expectation")


if __name__=="__main__":
    cli(run,verify)
