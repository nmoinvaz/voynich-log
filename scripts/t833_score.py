"""Measure adjacent disagreements and omit edges touching audited IDs beside."""
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t833_gate import OUT,frozen,generator,lines,require,stat,table,toy,upper


def verified(dl):
    model,checks = frozen(dl)
    checks["toy"] = toy(False)
    for n,v in checks.items():
        require((OUT/(n+".csv")).read_bytes()==v,"changed "+n)
    with (OUT/"gate.csv").open() as f:
        rows = list(csv.DictReader(f))
    require([r["arm"] for r in rows]==["negative","plant"] and
            all(r["gate"]=="pass" for r in rows),"gate not passed")
    return model


def exclusions(path):
    with path.open() as f:
        records = list(csv.DictReader(f))
    keys = {(r["page"],int(r["number"])) for r in records}
    return keys,table("file sha256 links unique_ids",
                      [["T832/flags.csv",sha256(path.read_bytes()).hexdigest(),len(records),len(keys)]])


def exact(model):
    membership = {}
    for st,idx,m in model.strata:
        for i in idx:
            membership[i] = st,len(idx),m
    expected = []
    for i,j in model.edges:
        a,n,k = membership[i]
        b,h,r = membership[j]
        expected.append(k*(k-1)/(n*(n-1)) if a==b else (k/n)*(r/h))
    return np.array(expected)


def score(dl,source):
    model = verified(dl)
    drop,manifest = exclusions(source)
    zl,it,_,_ = lines(dl)
    flags = np.array([zl[k]!=it[k] for k in model.ids],dtype=np.uint8)
    model.verify(flags)
    keep = np.array([model.ids[i] not in drop and model.ids[j] not in drop for i,j in model.edges])
    # Fit all descriptive rows to the same draws to avoid simulation differences.
    regions = {}
    for arm,base in (("all",np.ones(len(keep),bool)),("excluding_IDs",keep)):
        for sec in ("pooled","A","B"):
            mask = base.copy()
            if sec!="pooled":
                mask &= model.language[model.edges[:,0]]==sec
            regions[arm,sec] = mask
    edges = model.edges
    observed = flags[edges[:,0]] & flags[edges[:,1]]
    expected = exact(model)
    rng = generator(3,0,2)
    samples = {k:[] for k in regions}
    for start in range(0,9999,250):
        perm = model.shuffle(rng,min(9999-start,250))
        pair_flags = perm[:,edges[:,0]] & perm[:,edges[:,1]]
        for k,mask in regions.items():
            samples[k].extend(pair_flags[:,mask].sum(axis=1,dtype=np.int64))
    results = []
    for (arm,sec),mask in regions.items():
        draws = np.array(samples[arm,sec])
        n = int(observed[mask].sum())
        require(n==int(stat(flags,edges[mask])) and len(draws)==9999,"edge count")
        used = np.unique(edges[mask])
        avg = float(draws.mean())
        ge = upper(draws,n)
        p = (1+ge)/10000
        primary = arm=="all" and sec=="pooled"
        call = ("supported" if p<=.05 else "refuted") if primary else "beside"
        scope = np.ones(len(flags),bool) if sec=="pooled" else model.language==sec
        results.append([arm,sec,int(scope.sum()),int(flags[scope].sum()),int(model.mobile[scope].sum()),
                        len(used),int(model.mobile[used].sum()),int(mask.sum()),n,
                        f"{avg:.6f}",f"{expected[mask].sum():.6f}",f"{n-avg:.6f}",
                        int((draws==n).sum()),ge,f"{p:.4f}",call])
    if not drop:
        require([r[1:-1] for r in results[:3]]==[r[1:-1] for r in results[3:]],"empty ID exclusion")
    return {"source":manifest,"score":table("arm scope lines disagreements mobile used_lines used_mobile edges S "
            "null_mean exact_mean excess ties at_or_above p decision",results),
            "draws":table("draw "+" ".join("_".join(k) for k in regions),
                          ([i,*v] for i,v in enumerate(zip(*samples.values()),1)))}


if __name__=="__main__":
    output = score(Path(sys.argv[1]),Path(sys.argv[2]))
    for n,v in output.items():
        path = OUT/(n+".csv")
        if "--verify" in sys.argv:
            require(path.read_bytes()==v,"replay "+n)
        else:
            path.write_bytes(v)
    print(output["score"].decode(),end="")
