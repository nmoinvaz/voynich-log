import argparse
import csv
import io
import os
import re
from collections import Counter
from functools import cache
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results/t1131"
FRAME = {
    "f70v1": (10,5), "f70v2": (19,10,1), "f71r": (10,5), "f71v": (10,5),
    "f72r1": (10,5), "f72r2": (5,15,9), "f72r3": (12,11,7), "f72v1": (20,10),
    "f72v2": (18,12), "f72v3": (18,12), "f73r": (4,16,10), "f73v": (4,16,10)
}
READINGS = ("ZL3b","IT2a")
tests = [("check","target","actual","pass")]


def check(key, target, value):
    tests.append((key,target,value,target==value))


def read(reading):
    folder = Path(os.environ["DATA"])/"ivtff"
    def lines(name):
        return (folder/(name+"-n.txt")).read_text(encoding="utf8",errors="replace").splitlines()
    pages = {m[1]:[] for row in lines("ZL3b")
             if (m:=re.match(r'<(f\w+)>\s+<![^>]*\$I=Z\b',row))}
    check(reading+" frame", sorted(FRAME), sorted(pages))
    active = False
    for row in lines(reading):
        if re.match(r'<f\w+>\s+<!',row):
            active = False
        m=re.match(r'<(f\w+)\.\d+,([@+=*&~]?)([A-Z]\w*)>\s*(.*)',row)
        if not m or m[1] not in pages:
            continue
        if not m[3].startswith('L'):
            active = False
            continue
        seq = pages[m[1]]
        if not active or not seq or m[2]=="@":
            seq.append([])
        seq[-1].append(m[4])
        active = True
    for page,sizes in FRAME.items():
        check(reading+" "+page,sizes,tuple(map(len,pages.get(page,()))))
    sizes=[len(group) for page in pages.values() for group in page]
    check(reading+' fives',15,sum(n%5==0 for n in sizes))
    check(reading+' tens',8,sizes.count(10))
    return pages


def table(name, rows, verify=False):
    buf=io.StringIO()
    csv.writer(buf,lineterminator="\n").writerows(rows)
    file=OUT/(name+".csv")
    data=buf.getvalue().encode()
    if verify:
        if file.read_bytes()!=data:
            raise SystemExit("mismatch "+name)
    else:
        file.write_bytes(data)


def require(mutation=False,verify=False):
    misses=[r for r in tests[1:] if not r[-1]]
    if misses:
        if not mutation and not verify:
            table("checks",tests)
        raise SystemExit(str(misses))
    if mutation:
        raise RuntimeError("mutation escaped")


@cache
def law(n,k,m):
    """Count ordered compositions by their number of tens."""
    if k==0:
        return Counter({0:1}) if n==m==0 else Counter()
    if m<0 or m>k or n<k+4*m:
        return Counter()
    out=Counter()
    for size in range(1,n-k+2):
        rest=law(n-size,k-1,m-int(size%5==0))
        for t,ways in rest.items():
            out[t+int(size==10)] += ways
    return out


def combine(pages):
    total=Counter({0:1})
    for page in pages:
        result=Counter()
        for i,x in total.items():
            for j,y in page.items():
                result[i+j]+=x*y
        total=result
    return total


def facts(counts,obs):
    denom=sum(counts.values())
    return (min(counts),max(counts),F(sum(k*v for k,v in counts.items()),denom),
            F(sum(v for k,v in counts.items() if k>=obs),denom))


def toy(mutate):
    bad=[]
    for n in range(1,16):
        for k in range(1,n+1):
            direct=[Counter() for _ in range(k+1)]
            for cuts in combinations(range(1,n),k-1):
                u=(0,)+cuts+(n,)
                parts=[b-a for a,b in zip(u,u[1:])]
                direct[sum(x%5==0 for x in parts)][parts.count(10)]+=1
            for m,counts in enumerate(direct):
                if law(n,k,m)!=counts:
                    bad.append((n,k,m))
    check("exhaustive through 15",[],bad)
    check("15 two divisible",{1:2},dict(law(15,2,0 if mutate else 2)))
    check("20 two divisible",{0:2,2:1},dict(law(20,2,2)))
    planted=combine([law(20,2,2)]*4)
    check("four unforced pairs",(0,8,F(8,3),F(1,81)),facts(planted,8))
    check("impossible",{},dict(law(17,2,2)))
    check("inclusive tail",F(1),facts(law(15,2,2),1)[3])


def main(args):
    toy(args.mutate)
    require(args.mutate,args.verify)
    datasets={r:read(r) for r in READINGS}
    require(False,args.verify)
    table("checks",tests,args.verify or not args.gate)
    if not args.gate:
        bypage=[("reading","page","parts","N","k","m","observed","min","max","mean","tail","compositions")]
        dist=[("reading","tens","unforced","ways","p","upper_tail")]
        results=[("reading","observed","forced_pages","minimum","maximum","mean","mean_unforced",
                  "exact_tail","tail","call")]
        for reading,pages in datasets.items():
            pieces=[]
            observed=forced=0
            for key,seq in pages.items():
                parts=list(map(len,seq))
                n,k,m=sum(parts),len(parts),sum(x%5==0 for x in parts)
                counts=law(n,k,m)
                obs=parts.count(10)
                if counts[obs]<1:
                    raise ValueError("missing observed partition "+key)
                pieces.append(counts)
                observed+=obs
                forced+=int(min(counts)>0)
                bypage.append((reading,key,"+".join(map(str,parts)),n,k,m,obs,
                               *facts(counts,obs),sum(counts.values())))
            total=combine(pieces)
            lo,hi,mean,p=facts(total,observed)
            for t,ways in sorted(total.items()):
                dist.append((reading,t,t-lo,ways,F(ways,sum(total.values())),facts(total,t)[3]))
            results.append([reading,observed,forced,lo,hi,mean,mean-lo,p,float(p)])
        call="supported" if all(row[-2]<=F(1,20) for row in results[1:]) else "undecided"
        for row in results[1:]:
            row.append(call)
        for name,rows in [("pages",bypage),("distribution",dist),("scores",results)]:
            table(name,rows,args.verify)
        print(call)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for option in ("--gate","--verify","--mutate"):
        parser.add_argument(option,action="store_true")
    main(parser.parse_args())
