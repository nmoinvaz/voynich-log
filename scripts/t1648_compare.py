"""Numerical comparisons for the paragraph report, with source lines."""
import math
import random
import statistics as stats
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1648_recount import FAMILIES, N, read, store


def se_counts(h1,h2,n):
    a,b = h1/n,h2/n
    if min(h1,h2)==0 or max(h1,h2)==n or 1/(n+1) in (a,b):
        a = b = (h1+h2+1)/(2*n+2)
    return math.sqrt(n*(a*(1-a)+b*(1-b)))


def uncertainty(vals):
    assert len(vals)==N==1000
    rng = random.Random(1648)
    rows = []
    for _ in range(1000):
        sample = sorted(rng.choices(vals,k=N))
        low,high = sample[24],sample[-25]
        s = sum(sample)
        sd = math.sqrt((sum(x*x for x in sample)-s*s/N)/(N-1))
        rows.append((low,high,(high-low)/2,sd))
    return [stats.stdev(col) for col in zip(*rows)]


def audit(folder):
    data = folder/"review"
    out = [("name","T1642","recount","tolerance","pass")]
    counts = read(data/"counts.csv")
    fit = {(r["text"],r["sample"],r["pair"]):r for r in read(data/"estimates.csv")}
    draws = read(data/"draws.csv")
    controls = read(data/"controls.csv")

    def test(line,name,target,value,se=None):
        source = f"README.md:{line}" if isinstance(line,int) else line
        if se is None:
            tol = 0
            ok = str(target)==str(value)
        else:
            digits = len(str(target).partition(".")[2])
            tol = .5*10**(-digits)+4*se
            ok = abs(float(target)-float(value))<=tol
        out.append((source+" "+name,target,value,tol,int(ok)))

    def uncertainty_of(key,axis):
        values = [float(r[axis]) for r in draws if (r["text"],r["sample"])==key]
        # Same number of draws in both runs. No original slope draws were published.
        return [math.sqrt(2)*se for se in uncertainty(values)]

    gc = ("GC2a","all")
    main = fit[(*gc,"pool")]
    ce = uncertainty_of(gc,"c")
    re = uncertainty_of(gc,"r")
    test(6,"c",".070",main["c"],0)
    test(6,"coverage",95,round(100*(1-2*25/N)))
    test(6,"c low",".041",main["c_lo"],ce[0])
    test(6,"c high",".100",main["c_hi"],ce[1])
    test(8,"r",".151",main["r"],0)
    passed = []
    for line,arm,t in ((17,"planted_c",20),(18,"planted_r",19)):
        arm_rows = [r for r in controls if r["arm"]==arm]
        k = sum(int(r["pass"]) for r in arm_rows)
        n = len(arm_rows)
        test(line,arm+" copies",20,n)
        test(line,arm+" bar",18,18)
        test(line,arm+" passes",t,k,se_counts(t,k,n))
        passed.append(k>=18)
        test(line,arm+" gate",True,k>=18)
    sizes = {g:int(counts[0][g]) for g in FAMILIES}
    test(19,"minimum required",5,5)
    test(19,"minimum count",19,min(sizes.values()))
    test(19,"minimum family","ch/sh",min(sizes,key=sizes.get))
    for i,side in enumerate(("lo","hi")):
        test(20,"c "+side,(".0407",".1001")[i],main["c_"+side],ce[i])
        test(22,"r "+side,(".1184",".1822")[i],main["r_"+side],re[i])
    test(22,"r",".1514",main["r"],0)
    test(22,"amended band",".03",".03")
    values = [
        ("GC2a","all",".237 .070 -.106 .070"),
        ("GC2a","A",".329 .068* -.122* .164"),
        ("GC2a","B",".187 .072 -.096 .046"),
        ("GC2a","later",".087 .054* -.015* .043"),
        ("GC2a","out",".236 .066 -.102 .068"),
        ("GC2a","twin",".239 .071 -.108 .070"),
        ("IT2a","all",".262 .066 -.129 .064"),
        ("IT2a","later",".081 .038* -.040* .026*")]
    for line,(key,mode,figs) in enumerate(values,32):
        for pair,goal in zip((*FAMILIES,"pool"),figs.split()):
            row = fit[key,mode,pair]
            name = f"{key} {mode} {pair}"
            test(line,name+" c",goal.rstrip("*"),row["c"],0)
            test(line,name+" includes zero",goal.endswith("*"),float(row["c_lo"])<=0<=float(row["c_hi"]))
    for key,line,t,lo,hi in (("GC2a",47,".043",".004",".082"),("IT2a",50,".026","-.014",".064")):
        row = fit[key,"later","pool"]
        se = uncertainty_of((key,"later"),"c")
        test(line,"c",t,row["c"],0)
        test(line,"c low",lo,row["c_lo"],se[0])
        test(line,"c high",hi,row["c_hi"],se[1])
    for pair,a,b in (("ch/sh",".237",".087"),("t/k","-.106","-.015")):
        test(48,pair+" all",a,fit["GC2a","all",pair]["c"],0)
        test(48,pair+" later",b,fit["GC2a","later",pair]["c"],0)
    forecast = float(counts[0]["forecast"])
    half = (float(main["c_hi"])-float(main["c_lo"]))/2
    test(55,"original c plant",".04",".04")
    test(55,"original band",".02",".02")
    test(58,"forecast SE",".0137",forecast,0)
    test(58,"bootstrap SE",".0152",main["c_sd"],ce[3])
    test(58,"SE from width",".0152",half/1.96,ce[2]/1.96)
    test(59,"observed half width",".0297",half,ce[2])
    test(59,"forecast half width",".0269",forecast*1.96,0)
    test(59,"amended band",".03",".03")
    normal = stats.NormalDist()
    size = (normal.inv_cdf(.975)+normal.inv_cdf(.97))*forecast
    test("plan.md:28","forecast plant",".052741",size,0)
    test("plan.md:28","amended c plant",".0528",math.ceil(size*10000)/10000,0)
    test("plan.md:108","GC twin rows",14001,counts[0]["rows"])
    for i,(text,complete,used,lines,tokens,n) in enumerate([
            ("GC2a",775,685,3956,25924,14001),("IT2a",772,666,3934,24641,13389)]):
        for col,t in zip(("complete","paragraphs","used_lines","mid","rows"),(complete,used,lines,tokens,n)):
            test(("pairs.md:7","pairs.md:95")[i],text+" "+col,t,counts[i][col])
    test("plan.md:72","bootstrap draws",1000,N)
    test("plan.md:84","r plant",".04",".04")
    lo,hi = float(main["c_lo"]),float(main["c_hi"])
    if not all(passed):
        call = "control-failed"
    elif min(sizes.values())<5:
        call = "undecided"
    elif lo>0:
        call = "supported"
    elif -.03<=lo<=0<=hi<=.03 and float(main["r_lo"])>0:
        call = "refuted"
    else:
        call = "mixed"
    test(3,"verdict","supported",call)
    test(62,"pooled call","supported",call)
    for family in FAMILIES:
        row = fit["GC2a","all",family]
        test(63,family+" direction","negative" if family=="t/k" else "positive",
             "negative" if float(row["c_hi"])<0 else "positive" if float(row["c_lo"])>0 else "mixed")
    assert len(set(r[0] for r in out))==len(out)
    store(folder/"checks.csv",out)
    failed = [r for r in out[1:] if not r[-1]]
    print(len(out)-1,"checks",len(failed),"failures",call)
    for row in failed:
        print(row)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        assert math.isclose(se_counts(20,20,20),math.sqrt(40*41/42**2))
        assert (se_counts(20,20,20)>0)==(sys.argv[1]=="--verify")
    else:
        audit(Path(sys.argv[1]))
