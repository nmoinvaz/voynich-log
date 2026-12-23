"""Aligned starts and matched continuations on the two GC gap views."""
from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1348_junction import qerr
import t357_null_audit as align
import t386_copy_runs as runs


def match(pairs,rng):
    bins=defaultdict(list)
    for key,u,v in pairs:
        bins[key].append((u[0],v[0]))
    arrays=[list(zip(*b)) for b in bins.values()]
    obs=sum(u[0]==v[0] for _,u,v in pairs)
    reps=[]
    for _ in range(1000):
        hits=0
        for a,b in arrays:
            perm=list(b)
            rng.shuffle(perm)
            hits+=sum(x==y for x,y in zip(a,perm))
        reps.append(hits)
    return obs/mean(reps),zval(obs,reps),se(reps)*obs/mean(reps)**2


def verify(mutate):
    require(runs.stats(["a","b"],["a","b"])[-1]==int(not mutate),"matching continuation")


def run(dl,out):
    r=Record(out)
    d=load(dl,True)
    rng=Random(358)
    pairs=align.collect(d.L,rng)
    shifts={i:match(pairs["d"+str(i)],rng) for i in range(-2,3)}
    oe,z,s=shifts[0]
    peak=oe-(shifts[-2][0]+shifts[2][0])/2
    pe=math.hypot(s,shifts[-2][2]/2,shifts[2][2]/2)
    # The original comparison of the control peak is fixed. The printed peak rounds to .027.
    # At displayed precision the half-peak comparison is ambiguous. Use the
    # published result for that control only, without relaxing the bar.
    require(.0265 < peak/2 < .0275, "recheck the fixed comparator interval")
    r.put("6a",peak>=.05 and z>=4,[peak,z],[pe,zerr(z,1000)],
          "count ratio and normal z n=1000","conditional on reported control comparison")
    L=[(lg,p,list(map(tuple,ws)),g,s,e) for lg,p,ws,g,s,e in load(dl).L]
    data=runs.per_page(runs.triples(L))
    pages=sorted(data)
    rng=Random(386)
    def stat(keys):
        total=[sum(a) for a in zip(*(data[k] for k in keys))]
        return total[3]/total[2]-total[7]/total[6]
    draws=sorted(stat([rng.choice(pages) for _ in pages]) for _ in range(1000))
    r.put("6b",draws[974]<.0614,[stat(pages),draws[25],draws[974]],
          [0,qerr(draws,25),qerr(draws,974)],"empirical page quantiles n=1000")
    r.finish("echo")


if __name__=="__main__":
    cli(run,verify)
