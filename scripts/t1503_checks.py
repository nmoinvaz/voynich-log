"""Compare frozen numerical records and gate decisions across hash orders."""
import csv
import math
import sys
import re
from decimal import Decimal
from pathlib import Path


def excluded(data,out):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from t1503_blind import parse
    lines = (data/"ivtff/ZL3b-n.txt").read_text().splitlines()
    excluded = [(i,s,k,len(ws)) for i,s,k,ws in parse(lines)
                if not re.fullmatch(r"f\d+[rv]\d?\.\d+",i)]
    with (out/"excluded.csv").open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(("locus","section","kind","tokens"))
        w.writerows(excluded)
    print("Outside grammar",sorted({row[0].split(".")[0] for row in excluded}))
    for k in "LP":
        vals = [r[-1] for r in excluded if r[2]==k]
        print(k,len(vals),sum(vals))


def half(x):
    return float(Decimal(5).scaleb(Decimal(x).as_tuple().exponent-1))


def proportion(a,b,n,two=False,tail=False):
    scale = 2 if two else 1
    x,y = a/scale,b/scale
    def hits(p):
        return max(0,min(n,round(p*(n+1)-1 if tail else p*n)))
    ha,hb = hits(x),hits(y)
    if ha in (0,n) or hb in (0,n) or (not tail and (x==1/(n+1) or y==1/(n+1))):
        x = y = (ha+hb+1)/(2*n+2)
    return scale*math.sqrt((x*(1-x)+y*(1-y))/n)


def diff_se(key,x,y,n,own):
    if not n:
        return 0.
    if key.endswith(".p"):
        return proportion(x,y,n,"edge_tv" not in key,True)
    if key.endswith(".hits") or ".calibration_p05_of_300." in key:
        return n*proportion(x/n,y/n,n)
    if key=="diagnosis.calibration":
        return proportion(x,y,n)
    return math.hypot(own,own)


def targets(out):
    values = {}
    for line in (out/"plan.md").read_text().split("## Exact targets")[-1].splitlines():
        if line.startswith("| ") and not line.startswith("| Record"):
            record,key,value = line.strip("| ").split(" | ")
            values[record+"."+key] = value
    # The two failed gates are also frozen in the headline table.
    values.update({"controls_v1.calibration.found.passed":"false",
                   "controls_v1.planted.passed":"false",
                   "controls_v1.planted.differences":"2","controls.planted.differences":"0",
                   "controls_v1.gate":"false","controls.gate":"true",
                   "corpus.pool":"32280","corpus.share":"0.646",
                   "diagnosis.T599":"0.480","diagnosis.forced":"0.612",
                   "diagnosis.approx_found":"0.634","diagnosis.approx_size":"463",
                   "diagnosis.calibration":"0.065","diagnosis.excluded.Z":"326",
                   "diagnosis.excluded.A":"139","diagnosis.outside":"0.02"})
    return values


def deciding(k):
    return ((k.startswith("controls_v1.") and ".power_not_a_gate." not in k) or
            k in ("corpus.pool","corpus.share","t604.tokens","t604.label_oneoffs",
                  "t604.null_oneoff_median","t604.cut_size"))


def read(path):
    with path.open(newline="") as file:
        return {row["name"]:row for row in csv.DictReader(file)}


def audit(out):
    runs = [read(out/f"draws_{i}.csv") for i in range(5)]
    checks,spreads = [],[]
    goals = targets(out)
    def compare(name,k,goal,decides):
        vals = [r[k] for r in runs if k in r]
        single = k.startswith("diagnosis.") and not k.startswith("diagnosis.excluded.")
        assert len(vals)==(1 if single else 5),k
        n = int(vals[0]["draws"])
        value = vals[0]["value"]
        try:
            x = float(goal)
        except ValueError:
            assert all(r["value"]==value for r in vals)
            checks.append((name,goal,value,0,int(decides),int(value==goal)))
            return
        ys = [float(r["value"]) for r in vals]
        lo,hi = min(ys),max(ys)
        if lo!=hi:
            spreads.append((name,lo,hi,hi-lo))
        y = min(hi,max(lo,x))
        se = max(float(r["se"]) for r in vals)
        delta = diff_se(k,x,y,n,se)
        tol = half(goal)+4*delta if n or "." in goal or k=="diagnosis.approx_size" else 0.
        passed = abs(y-x)<=tol
        checks.append((name,goal,value,format(tol,".14g"),int(decides),int(passed)))

    for k,goal in goals.items():
        compare(k,k,goal,deciding(k))
    for field,goal in [("length","5.83"),("edge_tv",".519"),("found",".376"),("neighbors",".803")]:
        compare("F684."+field,"t604.labels."+field+".value",goal,False)
    for field,goal in [("length","5.41"),("edge_tv",".125"),("found",".634"),("neighbors",".915")]:
        compare("F684.null."+field,"t604.labels."+field+".median",goal,False)
    for key,goal in [("labels.h2.p",".028"),("glyph_shares.first.0.1",".518"),
                     ("glyph_shares.first.0.2",".206")]:
        compare("F684."+key,"t604."+key,goal,False)
    for name,goal in [("length",".018"),("found",".006")]:
        compare("v1."+name+".p","controls_v1.planted.measures."+name+".p",goal,True)
    for ver,key,goal in [("controls_v1","found",.095),("controls","length",.054),
                         ("controls","edge_tv",.036),("controls","h2",.023),
                         ("controls","found",.071),("controls","neighbors",.041)]:
        prefix = ver+".calibration."+key
        n = int(runs[0][prefix+".of"]["value"])
        value = int(runs[0][prefix+".hits"]["value"])/n
        tol = .0005+4*proportion(goal,value,n)
        checks.append((prefix+".share",goal,value,tol,int(ver=="controls_v1"),int(abs(value-goal)<=tol)))
    for version in ("controls_v1","controls"):
        rows = runs[0]
        hits = [int(v["value"]) for k,v in rows.items() if k.startswith(version+".calibration.") and k.endswith(".hits")]
        reps = 200 if version=="controls_v1" else 1000
        pvals = [float(v["value"]) for k,v in rows.items() if k.startswith(version+".planted.measures.") and k.endswith(".p")]
        assert len(hits)==len(pvals)==5
        observed = all(.02<=h/reps<=.08 for h in hits) and sum(p<.05 for p in pvals)<=1
        target = version=="controls"
        assert observed==(rows[version+".gate"]["value"]=="true")
        checks.append((version+".call","pass" if target else "control-failed",
                       "pass" if observed else "control-failed","component margins",
                       int(not target),int(target==observed)))
        power = [float(v["value"]) for k,v in rows.items()
                 if k.startswith(version+".power_not_a_gate.") and k.endswith(".p")]
        assert len(power)==10
        checks.append((version+".power_all","true",str(max(power)<=.002).lower(),0,0,int(max(power)<=.002)))
    differing = sum(float(runs[0][k]["value"])<.01 for k in goals
                    if k.startswith("t604.labels.") and k.endswith(".p"))
    checks.append(("F684.differ",4,differing,0,0,int(differing==4)))
    assert len({r[0] for r in checks})==len(checks)
    for file,header,table in [("checks",("name","target","recount","tolerance","deciding","pass"),checks),
                              ("spread",("name","minimum","maximum","range"),spreads)]:
        with (out/(file+".csv")).open("w",newline="") as f:
            w = csv.writer(f,lineterminator="\n")
            w.writerow(header)
            w.writerows(table)
    print("total",len(checks),"deciding",sum(row[4] for row in checks))
    print("varying",len(spreads),"max",max((r[3] for r in spreads),default=0))
    print("failures",[row for row in checks if not row[5]])
    if any(r[4] and not r[5] for r in checks):
        raise SystemExit("Deciding mismatch")


def toy(mutate):
    assert half("0.040")==.0005
    assert deciding("controls_v1.gate") and not deciding("controls.gate")
    p = 1/2002
    assert math.isclose(proportion(1/1001,1/1001,1000,False,True),
                        0 if mutate else math.sqrt(2*p*(1-p)/1000))
    assert math.isclose(diff_se("a.hits",10,10,200,0),math.sqrt(2*.05*.95*200))


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        excluded(Path(sys.argv[1]),Path(sys.argv[2]))
        audit(Path(sys.argv[2]))
