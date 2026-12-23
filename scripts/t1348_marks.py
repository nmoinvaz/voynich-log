"""Recompute mark effects from mixed frames and right-context counts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
import t383_context as m


def skip(tokens,rng):
    sizes=[len(s) for s in m.strata(tokens)]
    for _ in range(300):
        for k in sizes:
            rng.shuffle([0]*k)


def calculate(tokens,variables,rng):
    mixed=set.intersection(*({x["frame"] for x in tokens if x["mark"]==v} for v in (0,1)))
    specs={k:m.prep(tokens,k,mixed) for k in variables}
    flags=[x["mark"] for x in tokens]
    blocks=m.strata(tokens)
    def stats(labels):
        for k,spec in specs.items():
            info,counts,_=m.cmi(spec,labels)
            yield k,(info,counts.get(variables[k],0))
    observed=dict(stats(flags))
    draws={k:[] for k in specs}
    for _ in range(300):
        alt=flags[:]
        for ix in blocks:
            v=[flags[i] for i in ix]
            rng.shuffle(v)
            for i,f in zip(ix,v): alt[i]=f
        for k,v in stats(alt):
            draws[k].append(v)
    results={}
    for k,(info,num) in observed.items():
        mi,cnt=zip(*draws[k])
        z=zval(info,mi)
        oe=num/mean(cnt) if num else 0.
        results[k]=(z,oe,oe*se(cnt)/mean(cnt) if num else 0.)
    return results


def verify(mutate):
    t=[{"frame":"a","page":1,"mark":i} for i in (0,1)]
    require(len(m.strata(t))==int(not mutate),"mark strata")


def run(dl,out):
    d=load(dl)
    r=Record(out)
    rng=Random(383)
    # The original stream advances with mixed-frame sizes before the manuscript.
    latin=m.pour(d.L,[x for x in map(m.clean,m.bible_u(d.bib,"Latin")) if x])
    for rule in ("none","pos","crowd","prime","juncM"):
        skip(m.tokens(m.plant_latin(latin,rule,rng),m.LATIN["u"]),rng)
    skip(m.tokens(m.plant_voynich(d.L,rng),m.CLASSES["plume"]),rng)
    p=calculate(m.tokens(d.L,m.CLASSES["plume"]),
                {"next":None,"prime":None,"par":"first-line","crowd":"long"},rng)
    loop=calculate(m.tokens(d.L,m.CLASSES["loop"]),{"prime":None},rng)
    for k,z in [("9a",p["next"][0]),("9b",p["prime"][0]),("9c",loop["prime"][0])]:
        r.put(k,z>=5,[z],[zerr(z,300)],"normal z n=300")
    for k,var in (("9d","par"),("9e","crowd")):
        z,oe,e=p[var]
        r.put(k,(z>=5 and oe>1)==(k=="9d"),[z,oe],[zerr(z,300),e],"normal z and count mean n=300")
    r.finish("marks")


if __name__=="__main__":
    cli(run,verify)
