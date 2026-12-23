"""Recount associations of zodiac label length with clock spacing."""
import argparse
import csv
import io
import os
import random
import re
from collections import Counter
from itertools import permutations
from math import comb, sqrt
from pathlib import Path
from statistics import fmean

OUT = Path(__file__).resolve().parents[1] / "results/t1146"
N = 5000
TARGET = {
    "ZL3b": ((.266,"0.0002"),(.133,"0.0308"),(.165,"0.0092")),
    "IT2a": ((.280,"0.0002"),(.108,"0.0666"),(.183,"0.0044"))
}
COLUMNS = ("room","order given room","room given order")


def parse(rows):
    result = {}
    for raw in rows:
        tag, sep, value = raw.partition(">")
        if not sep or not tag.endswith("Lz"):
            continue
        page, _, tail = tag.partition(".")
        if not re.fullmatch(r"<f\d+[rv]\d?",page):
            continue
        number, _, typ = tail.partition(",")
        if not number.isdigit() or not re.fullmatch(r"[@+=*&~]?Lz",typ):
            continue
        stamp = re.search(r"<!([0-9]{2}):([0-9]{2})>",value)
        minute = (int(stamp[1])*60+int(stamp[2]))%720 if stamp else None
        text = re.sub("<[^>]*>","",value)
        text = re.sub(r"\[([^]]*)\]",lambda m:m[1].split(":")[0],text)
        flat = re.sub("[^a-z]","",text)
        length = len(re.sub(r"c[tkpf]h|[cs]h","_",flat))
        result[page[1:],int(number)] = (typ.startswith("@"),minute,length)
    return result


def rings(base,source,minimum=8):
    groups = []
    for key,(head,minute,_) in base.items():
        if head or not groups or groups[-1][0] != key[0]:
            groups.append((key[0],key[1],[],[]))
        if minute is not None and key in source and source[key][2]:
            groups[-1][2].append(minute)
            groups[-1][3].append(source[key][2])
    return [r for r in groups if len(r[2])>=minimum]


def room(times,mutate=False):
    steps=[(b-a) if mutate else (b-a)%720 for a,b in zip(times,times[1:])]
    return [steps[0]]+[(a+b)/2 for a,b in zip(steps,steps[1:])]+[steps[-1]]


def ranks(values):
    """Twice each midrank centered at zero."""
    seen=0
    lookup={}
    for value,count in sorted(Counter(values).items()):
        lookup[value]=2*seen+count-len(values)
        seen+=count
    return [lookup[x] for x in values]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def center(a):
    mu=sum(a)/len(a)
    return [x-mu for x in a]


def remove(y,x):
    # x was centered once when preparing this ring.
    delta=center(y)
    slope=dot(x,delta)/(dot(x,x) or 1)
    return [a-slope*b for a,b in zip(delta,x)]


def corr(a,b):
    mag=dot(a,a)*dot(b,b)
    return dot(a,b)/sqrt(mag) if mag else 0.


class Design:
    def __init__(self,gaps):
        order=list(range(len(gaps)))
        self.space=center(gaps)
        self.index=center(order)
        self.targets=(ranks(gaps),ranks(remove(order,self.space)),ranks(remove(gaps,self.index)))

    def measure(self,lengths):
        y=(lengths,remove(lengths,self.space),remove(lengths,self.index))
        return tuple(corr(ranks(col),x) for col,x in zip(y,self.targets))


def recover(p):
    hits=[i for i in range(N+1) if f"{(i+1)/(N+1):.4f}"==p]
    if len(hits)!=1:
        raise ValueError((p,hits))
    return hits[0]


def interval(total,n=N):
    """Condition on the combined hit count. Compare CDFs with integer arithmetic."""
    denom=comb(2*n,total)
    low=None
    running=0
    for i in range(max(0,total-n),min(n,total)+1):
        running += comb(n,i)*comb(n,total-i)
        if low is None and 2000*running>=denom:
            low=i
        if 2000*running>=1999*denom:
            return low,i
    raise ArithmeticError("quantile missing")


def emit(name,rows,verify):
    buf=io.StringIO()
    csv.writer(buf,lineterminator="\n").writerows(rows)
    path=OUT/(name+".csv")
    data=buf.getvalue().encode()
    if verify:
        if path.read_bytes()!=data:
            raise SystemExit("verification failed: "+name)
    else:
        path.write_bytes(data)


def toy(mutate):
    rows=[("test","expected","actual","pass")]
    def test(label,expected,actual):
        rows.append((label,expected,actual,expected==actual))
    z=parse(["<f2v.1,@Lz> <!11:45>ch[sh:y].{cth}","<f2v.2,+Lz> <!12:15>o",
             "<f2v.3,+Lz> x","<f2v.4,@Lz> <!01:00>zy","<f2v.5,+L0> <!01:30>zy"])
    it=parse(["<f2v.2,@Lz> ok","<f2v.1,+Lz> o","<f2v.4,+Lz> ?"])
    test("ZL sample",[("f2v",1,[705,15],[3,1])],rings(z,z,2))
    test("IT keyed to ZL",[("f2v",1,[705,15],[1,2])],rings(z,it,2))
    test("wrap and endpoints",[30,45,40,20],room([705,15,75,95],mutate))
    test("midranks",[0,-3,0,3],ranks([2,1,2,7]))
    test("constant",0.,corr(ranks([1,1]),ranks([1,2])))
    # The symmetric space vector has zero covariance with index.
    space=[3,2,1,1,2,3]
    d=Design(space)
    test("room only",(1.,0.,1.),d.measure(space))
    test("order only",(0.,1.,0.),d.measure([1,2,3,4,5,6]))
    small=Design([1,2,3])
    test("all six orders",[-1,-.5,-.5,.5,.5,1],sorted(small.measure(y)[0]
                                                      for y in permutations((1,2,3))))
    test("zero exceedances",0,recover("0.0002"))
    test("zero interval",(0,0),interval(0))
    test("one total",(0,1),interval(1))
    test("nontrivial central interval",(1,9),interval(10,10))
    test("all exceedances",(N,N),interval(2*N))
    return rows


def average(rows):
    return tuple(fmean(v) for v in zip(*rows))


def score(verify):
    data=Path(os.environ["DATA"])/"ivtff"
    contents={name:parse((data/(name+"-n.txt")).read_text(encoding="utf8").splitlines())
              for name in TARGET}
    checks=[("reading","measure","quantity","target","observed","lower","upper","pass")]
    def compare(kind,key,goal,value,lo,hi):
        checks.append((name,kind,key,goal,value,lo,hi,lo<=value<=hi))

    detail=[("reading","page","first_locus","labels",*COLUMNS)]
    table=[("reading","measure","published_rho","rho","published_p","p","original_hits",
            "new_hits","low","high")]
    for name,targets in TARGET.items():
        sample=rings(contents["ZL3b"],contents[name])
        compare("units","rings",20,len(sample),20,20)
        compare("units","labels",258,sum(len(row[3]) for row in sample),258,258)
        models=[]
        true=[]
        for page,loc,times,sizes in sample:
            d=Design(room(times))
            rho=d.measure(sizes)
            detail.append((name,page,loc,len(times),*rho))
            true.append(rho)
            models.append((d,sizes))
        obs=average(true)
        counts=[0]*3
        rng=random.Random("1146 "+name)
        for _ in range(N):
            drawn=average(d.measure(rng.sample(y,len(y))) for d,y in models)
            for j,v in enumerate(drawn):
                counts[j]+=int(v>=obs[j])
        for key,(ref,p),value,hits in zip(COLUMNS,targets,obs,counts,strict=True):
            original=recover(p)
            lo,hi=interval(original+hits)
            compare(key,"rho",ref,value,ref-.0005,ref+.0005)
            compare(key,"upper count",original,hits,lo,hi)
            table.append((name,key,ref,value,p,(hits+1)/(N+1),original,hits,lo,hi))
    for label,rows in [("rings",detail),("scores",table),("checks",checks)]:
        emit(label,rows,verify)
    failed=[r for r in checks[1:] if not r[-1]]
    if failed:
        raise SystemExit("refuted "+str(failed))
    print("supported")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for flag in ("--toy","--verify","--mutate"):
        p.add_argument(flag,action="store_true")
    args=p.parse_args()
    rows=toy(args.mutate)
    fails=[row for row in rows[1:] if not row[-1]]
    if fails:
        raise SystemExit(str(fails))
    if args.mutate:
        raise RuntimeError("mutation escaped")
    emit("toy",rows,args.verify or not args.toy)
    if not args.toy:
        score(args.verify)
