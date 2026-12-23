"""Compute the registered simulation summaries from recorded cross-page counts."""
from pathlib import Path
from random import Random
import csv
from functools import lru_cache
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1241_bar import K, OUT, data, require, seeds, t, v


def quantile(series, p):
    ordered = sorted(series)
    index = p * (len(series)-1)
    lo = int(index)
    return ordered[lo]+(index-lo)*(ordered[min(lo+1,len(series)-1)]-ordered[lo])


def label(n, size):
    if n*20 >= 19*size:
        return "stable above"
    if n*20 <= size:
        return "stable below"
    return "draw-dependent"


def decision(rows):
    require(len(rows)==2,"V0 readings")
    if any(r["label"]=="draw-dependent" or r["X"]<=r["long95"] for r in rows):
        return "supported"
    if all(r["label"]=="stable above" and r["X"]>r["long95"] for r in rows):
        return "refuted"
    return "undecided"


def checks(mutate):
    require(quantile([3,1,2,4],.5)==2.5 and quantile([1,5],.25)==2,"interpolation")
    require([label(n,20) for n in (1,2,18,19)]==
            ["stable below","draw-dependent","draw-dependent","stable above"],"inclusive limits")
    a = dict(X=7, long95=6, label="stable above")
    b = dict(a,X=7 if mutate else 6)
    require(decision([a,b])=="supported" and decision([a,a])=="refuted","tie")
    require(decision([a,dict(a,label="stable below")])=="undecided","discordance")
    require(decision([a,dict(a,label="draw-dependent")])=="supported","batch spread")
    require(bootstrap([8]*1000)==(8,8),"constant bootstrap")


def bootstrap(series):
    if max(series)==min(series):
        return series[0],series[0]
    rng = Random(seeds()[-1])
    values = [t.pct95(rng.choices(series,k=len(series))) for _ in range(2000)]
    return quantile(values,.05),quantile(values,.95)


@lru_cache(None)
def read_draws(name,key):
    draws = data(OUT/"draws"/(name+".json"))
    batches = draws["batches"]
    series = draws["long"]
    require(draws["stream"]==key and len(series)==1000,"stream or long-run length")
    require(len(batches)==K and all(len(z)==20 for z in batches),"batches")
    bars = [t.pct95(z) for z in batches]
    q = t.pct95(series)
    require(q==quantile(series,.95) and quantile(bars,.95)==t.pct95(bars),"percentiles")
    return bars,q,bootstrap(series)


def report():
    rows = []
    batches = []
    frozen = data(OUT/"frozen.json")
    require(frozen["seeds"]==seeds(),"seed identity")
    for variant,rd,cell,x,key,name in frozen["cells"]:
        bars,q,(low,high) = read_draws(name,key)
        above = [int(t.above(x,b)) for b in bars]
        for i,b in enumerate(bars):
            batches.append([variant,rd,cell,i+1,seeds()[i],round(b,8),above[i]])
        original = data(v.OUT/variant/"score.json")["cells"][rd][cell]
        require(original["X"]==x,"observed count")
        rows.append(dict(variant=variant,reading=rd,cell=cell,X=x,original_bar=original["bar"],
                         long95=q,boot05=low,boot95=high,batch05=quantile(bars,.05),
                         batch50=quantile(bars,.50),batch95=quantile(bars,.95),
                         wins=sum(above),share=sum(above)/K,label=label(sum(above),K) if cell=="B" else ""))
    with (OUT/"batches.csv").open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow("variant reading cell batch seed bar above".split())
        w.writerows(batches)
    with (OUT/"cells.csv").open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(rows[0])
        for row in rows:
            w.writerow([round(x,8) if isinstance(x,float) else x for x in row.values()])
    status = decision([r for r in rows if r["variant"]=="V0" and r["cell"]=="B"])
    (OUT/"decision.txt").write_text(status+"\n")
    print(status)


if __name__=="__main__":
    checks("--mutate=tie" in sys.argv)
    if "--test" not in sys.argv:
        report()
