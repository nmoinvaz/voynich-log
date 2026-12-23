"""Vowel placement distances against the frozen external feature panel."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t391_vowel_placement import sukhotin


def panel():
    out={"letter":[],"verbose":[]}
    for s in (ROOT/"results/t646/gc/t391.md").read_text().splitlines():
        cells=[x.strip() for x in s.strip("|").split("|")]
        if len(cells)>8 and cells[1] in out:
            out[cells[1]].append([float(x) for x in cells[3:9]])
    return out


def features(words,rng):
    vowels=sukhotin(words)
    patterns=[tuple(c in vowels for c in w) for w in words]
    def cross(seq):
        return sum(a!=b for a,b in zip(seq,seq[1:]))
    obs=sum(map(cross,patterns))
    draws=[sum(cross(rng.sample(w,len(w))) for w in patterns) for _ in range(20)]
    long=[w for w in patterns if len(w)>=3]
    triples=sum(any(x==y==z for x,y,z in zip(w,w[1:],w[2:])) for w in patterns)
    n=len(patterns)
    entropy=sum(k/n*math.log2(n/k) for k in Counter(patterns).values())
    values=[obs/mean(draws),mean(w[0] for w in long),mean(x for w in long for x in w[1:-1]),
            mean(w[-1] for w in long),triples/n,entropy]
    return values,obs*se(draws)/mean(draws)**2


def run(dl,out):
    d=load(dl)
    groups=panel()
    denom=list(map(pstdev,zip(*(groups["letter"]+groups["verbose"]))))
    rng=Random(391)
    values,errors=[],[]
    for lg in LANG:
        point,error=features([tuple(w) for line in d.groups[lg] for w in line[2]],rng)
        for name in ("letter","verbose"):
            center=list(map(mean,zip(*groups[name])))
            delta=[(v-c)/sd for v,c,sd in zip(point,center,denom)]
            dist=math.hypot(*delta)
            values.append(dist)
            errors.append(abs(delta[0])*error/(denom[0]*dist))
    r=Record(out)
    r.put("7c",values[0]<values[1] and values[2]<values[3],values,errors,
          "delta method n=20 with fixed published reference panel")
    r.finish("placement")


def verify(mutate):
    require(sukhotin(["ab","ac"])==({"b"} if mutate else {"a"}),"adjacency class")


if __name__=="__main__":
    cli(run,verify)
