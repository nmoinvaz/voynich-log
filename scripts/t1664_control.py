"""Estimate paragraph intervals on two independent arms before scoring."""
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1664_power import AXES, SIZE, base, core, read, rows_of, sample, save

DRAWS = 1000
SEED = 1664
COPIES = 20
BAR = 18
# The inherited estimator calls its third coordinate g. It receives c_abs here.
VARS = dict(zip(AXES,base.VARS))
FIELDS = ("n",*(key for name in AXES for key in (name,name+"_low",name+"_high")))


def estimate(rows,twins):
    assert len(rows)>0
    base.SEED = SEED
    return base.estimate(rows,[g for g,a,b in twins],bootstraps=DRAWS)


def values(result):
    return (result["n"],*(result[k] for v in base.VARS for k in ("b_"+v,v+"_low",v+"_high")))


def excludes(result,axis):
    return base.excludes_zero(result,VARS[axis])


def ready(out):
    power = read(out/"power.csv")
    return power[0]["reading"]=="GC2a" and power[0]["both_pass"]=="1"


def run(data,out):
    if not ready(out):
        raise SystemExit("Forecast gate closed")
    _,units,twins,med = sample(data,"GC2a")
    source = [p for _,p in units]
    table = [("arm","copy","valid",*FIELDS,"pass","spill")]
    gate = [("arm","valid","passes","bar","spills","mean_own","mean_other","pass")]
    for arm,other in (("rel","abs"),("abs","rel")):
        own,spill = [],[]
        hits = extra = 0
        for i in range(COPIES):
            t = time.monotonic()
            key = f"{SEED}:{arm}:{i}"
            blocks = rows_of(core.copy_of(source,key),twins,med)
            try:
                base.plant(blocks,VARS[arm],SIZE,key+":plant")
            except ValueError as exc:
                if "flip chance" not in str(exc):
                    raise
                table.append((arm,i,0,*([""]*len(FIELDS)),0,""))
                print(arm,i,str(exc),flush=True)
                continue
            result = estimate(blocks,twins)["pooled"]
            ok = excludes(result,arm)
            cross = excludes(result,other)
            table.append((arm,i,1,*values(result),int(ok),int(cross)))
            hits += ok
            extra += cross
            own.append(result["b_"+VARS[arm]])
            spill.append(result["b_"+VARS[other]])
            if i%5==0:
                print(arm,i,"elapsed seconds",time.monotonic()-t,flush=True)
        gate.append((arm,len(own),hits,BAR,extra,statistics.mean(own) if own else "",
                     statistics.mean(spill) if spill else "",int(hits>=BAR)))
        print(gate[-1],flush=True)
    save(out/"controls.csv",table)
    save(out/"gate.csv",gate)


def verify(mutate):
    assert VARS=={"r":"r","rel":"c","abs":"g"}
    toy = {"c_low":0.,"c_high":1.,"g_low":-2.,"g_high":-.2}
    assert not excludes(toy,"rel") and excludes(toy,"abs")
    # A full factorial with the binary response equal to the third coordinate.
    block = [[0,z,x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)]
    result = estimate([block]*3,[("ch","a","b")])["pooled"]
    assert result["b_c"]==0 and result["b_g"]==(0 if mutate else 1)
    assert values(result)[0]==24


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
