"""Compare every archived measurement and the prespecified summary rows."""
import csv
import math
import random
import sys
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1510_blind import N, READINGS, adjust, save
from t1510_review import read

ROOT = Path("results/t1510")
TARGET = Path("results/t1284/run1")
OWN = ROOT/"review"
checks = [("name","target","recount","tolerance","deciding","pass")]


def add(name,a,b,tol=None,dec=True):
    ok = str(a)==str(b) if tol is None else abs(float(a)-float(b))<=tol+1e-15
    checks.append((name,a,b,0 if tol is None else f"{tol:.15g}",int(dec),int(ok)))


def compare(name,a,b,se=0,dec=True):
    digits = len(str(a).partition(".")[2])
    add(name,a,b,4*se+.5*10**(-digits),dec)


def err(x,y,n=N,fx=1.,fy=1.,exchange=True):
    a,b = (x+1)/(n+1),(y+1)/(n+1)
    if not exchange:
        a,b = x/n,y/n
    if min(x,y)==0 or max(x,y)==n:
        a = b = (x+y+1)/(2*n+2)
    return math.sqrt((fx*fx*a*(1-a)+fy*fy*b*(1-b))/n)


def envelope(table):
    order = sorted(table,key=lambda w:int(table[w]["hits"]))
    best = math.inf
    out = {}
    for i in range(len(order),0,-1):
        w = order[i-1]
        h = int(table[w]["hits"])
        if (h+1)*len(order)/i < best:
            factor,raw = len(order)/i,h
            best = factor*(h+1)
        out[w] = (raw,factor)
    return out


def extreme(xs,fn):
    rng = random.Random(1510)
    return stdev(fn(rng.choices(xs,k=len(xs))) for _ in range(2000))


def tables(name,key):
    items = []
    for path in (TARGET,OWN):
        rows = read(path/(name+".csv"))
        data = {r[key]:r for r in rows}
        assert len(data)==len(rows)
        items.append(data)
    a,b = items
    for key in sorted(set(a)^set(b)):
        add(f"{name}.{key}.present",int(key in a),int(key in b))
    return a,b


def family(name,summary=()):
    a,b = tables(name,"word")
    fa,fb = envelope(a),envelope(b)
    listed = {r[0]:r[1:] for r in summary}
    for word in sorted(listed.keys()-b.keys()):
        add(f"report.{name}.{word}.present",1,0)
    for word in sorted(a.keys()&b.keys()):
        x,y = a[word],b[word]
        h,k = int(x["hits"]),int(y["hits"])
        u,f = fa[word]
        v,g = fb[word]
        se = {"p":err(h,k),"p_bh":err(u,v,N,f,g),"hits":N*err(h,k)}
        for col in x:
            key = f"{name}.{word}.{col}"
            if col in ("word","pages","units","occurrences"):
                add(key,x[col],y[col],dec=False)
            else:
                compare(key,x[col],y[col],se.get(col,0),False)
        if word in listed:
            for col,t in zip(("pages","occurrences","variance","p","p_bh"),listed[word]):
                key = f"report.{name}.{word}.{col}"
                if col in ("pages","occurrences"):
                    add(key,t,y[col])
                else:
                    compare(key,t,(k+1)/(N+1) if col=="p" else y[col],se.get(col,0))
    hits = sorted(w for w,r in b.items() if float(r["p_bh"])<.01)
    return b,hits


def control(name,units,n,words,dec):
    b,found = family("controls_"+name)
    add(name+".units",units,next(iter(b.values()))["units"],dec=dec)
    add(name+".types",n,len(b),dec=dec)
    add(name+".passing",len(words),len(found),dec=dec)
    add(name+".names"," ".join(sorted(words))," ".join(found),dec=dec)
    return bool(found)


def plants(tag):
    a,b = tables("controls_plant_"+tag,"plant")
    for i in sorted(a.keys()&b.keys(),key=int):
        x,y = a[i],b[i]
        h,k = int(x["hits"]),int(y["hits"])
        f,g = int(x["types"]),int(y["types"])
        se = {"p_bh":err(h,k,N,f,g),"hits":N*err(h,k)}
        for col in x:
            key = f"{tag}.plant.{i}.{col}"
            if col in ("height","p_bh","hits"):
                compare(key,x[col],y[col],se.get(col,0),False)
            else:
                add(key,x[col],y[col],dec=col=="plant_pages")
    if tag=="ZL3b":
        add("timing.family",48,b["0"]["types"],dec=False)
        compare("timing.hits",0,b["0"]["hits"],N*err(0,int(b["0"]["hits"])),False)
    add(tag+".plants",20,len(b))
    passed = sum(int(r["found"]) for r in b.values())
    compare(tag+".plant.pass",20,passed,20*err(20,passed,20,exchange=False))
    for fn,t in [(min,".0023"),(max,".0024" if tag=="ZL3b" else ".00235")]:
        x,y = [fn(d.values(),key=lambda r:float(r["p_bh"])) for d in (a,b)]
        se = err(int(x["hits"]),int(y["hits"]),N,int(x["types"]),int(y["types"]))
        compare(tag+".plant."+fn.__name__,t,y["p_bh"],se)
        compare("F1439."+tag+"."+fn.__name__,".0023",y["p_bh"],se,False)
    add(tag+".plant.threshold",16,math.ceil(.8*len(b)))
    add(tag+".plant.gate","pass","pass" if passed>=16 else "fail")
    return passed>=16


def draws(tag,passing):
    a,b = tables("draws_"+tag,"draw")
    add(tag+".draws",200,len(b))
    for i in sorted(a.keys()&b.keys(),key=int):
        for col,x in a[i].items():
            add(f"{tag}.draw.{i}.{col}",x,b[i][col],dec=col in ("pool","pages"))
    xs,ys = [[int(r["templates"]) for r in data.values()] for data in (a,b)]
    wins = sum(passing>y for y in ys)
    compare(tag+".wins",0,wins,200*err(0,wins,200,exchange=False))
    targets = (15,"28.1",46) if tag=="ZL3b" else (13,"24.6",43)
    for fn,target in zip((min,mean,max),targets):
        def se(z):
            return stdev(z)/math.sqrt(len(z)) if fn==mean else extreme(z,fn)
        compare(tag+".draws."+fn.__name__,target,fn(ys),math.hypot(se(xs),se(ys)))
    return wins


def audit():
    lines = (ROOT/"plan.md").read_text().splitlines()
    add("exchanges",20000,N)
    gate = [plants(tag) for tag in READINGS]
    gate.append(control("macer",76,99,["gradus","si","uel"],True))
    add("macer.gate","pass","pass" if gate[-1] else "fail")
    control("dioscorides",582,42,["δύναμιν","καὶ","σὺν","τε"],False)
    adds = []
    for tag in READINGS:
        z = tag=="ZL3b"
        counts = read(OWN/(tag+".csv"))[0]
        targets = dict(headers=227 if z else 225,lines=4130 if z else 4118,herbal=95,other=19)
        for col,t in targets.items():
            add(tag+"."+col,t,counts[col])
        add(tag+".cut",19,math.ceil(int(counts["herbal"])/5))
        listed = [[s.strip() for s in l.split("|")[2:-1]] for l in lines
                  if l.startswith("| "+tag+" |") and len(l.split("|"))==9 and not l.split("|")[2].strip().isdigit()]
        assert len(listed)==5
        table,found = family("herbal_"+tag,listed)
        add(tag+".types",47 if z else 46,len(table))
        add(tag+".passing",0,len(found))
        adds.append((len(found),draws(tag,len(found))))
        other,found = family("exploratory_other_"+tag)
        add(tag+".once.pages",19,next(iter(other.values()))["units"],dec=False)
        add(tag+".once.cut",4,math.ceil(int(counts["other"])/5),dec=False)
        add(tag+".once.types",108 if z else 106,len(other),dec=False)
        add(tag+".once.passing",0,len(found),dec=False)
        w = min(other,key=lambda w:float(other[w]["p_bh"]))
        a,_ = tables("exploratory_other_"+tag,"word")
        h,f = envelope(a)[w]
        k,g = envelope(other)[w]
        compare(tag+".once.min",".48" if z else ".13",other[w]["p_bh"],err(h,k,N,f,g),False)
    if not all(gate):
        call = "control-failed"
    elif all(n>=2 and wins>=190 for n,wins in adds):
        call = "supported"
    elif all(n==0 for n,wins in adds):
        call = "refuted"
    else:
        call = "undecided"
    add("T1284.call","refuted",call)
    add("F1439.call","refuted",call)
    assert len({r[0] for r in checks})==len(checks)
    save(ROOT/"checks.csv",checks)
    failed = [r for r in checks[1:] if not r[-1]]
    print("checks",len(checks)-1,"deciding",sum(r[-2] for r in checks[1:]),"failed",len(failed))
    print("T1284",call,"recount","refuted" if any(r[-2] for r in failed) else "supported")
    for r in failed[:10]:
        print(r)


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        assert err(0,0)>0
        assert math.isclose(err(0,0,20),math.sqrt(2*(1/42)*(41/42)/20))
        toy = {i:1/1001 if i==0 else 2/1001 if i<10 else 1 for i in range(48)}
        assert (adjust(toy)[0]<.01)==(sys.argv[1]=="--verify")
        assert envelope({"x":{"hits":0},"y":{"hits":0}})["x"]==(0,1)
    else:
        audit()
