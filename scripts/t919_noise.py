"""Descriptive check outside the decision rule for the T704 A (ii) crossing."""
from pathlib import Path
import sys
import numpy as np
import csv
from math import sqrt
from statistics import fmean

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t919_gate import save, require, groups, OUT
from t919_score import sample, fmt


def check(pages, values, label, ref):
    blocks = {}
    for p,v in zip(pages,values,strict=True):
        blocks.setdefault(p,[]).append(v)
    sums = np.array([sum(v) for v in blocks.values()])
    counts = np.array([len(v) for v in blocks.values()])
    n = len(sums)
    rng = np.random.default_rng(663)
    results = []
    for _ in range(500):
        pick = rng.integers(n, size=(2000,n))
        means = sums[pick].sum(axis=1)/counts[pick].sum(axis=1)
        if not results:
            require(fmt(np.percentile(means,[2.5,97.5])) ==
                    [ref[label+"_low"], ref[label+"_high"]], "first 2000")
        results.append(means)
    all_draws = np.concatenate(results)
    lo,hi = np.percentile(all_draws,[2.5,97.5])
    m = np.count_nonzero(all_draws<=0)
    p = m/len(all_draws)
    se = sqrt(p*(1-p)/len(all_draws))
    return [label,n,len(all_draws),*fmt([fmean(values),lo,hi]),m,f"{p:.6f}",f"{se:.7f}"]


if __name__ == "__main__":
    with (OUT/"intervals.csv").open() as f:
        ref, = [r for r in csv.DictReader(f) if (r["task"],r["reading"],r["arm"])==("704","ZL3b-A","ii")]
    pages, v, _ = sample(Path(sys.argv[1]), Path(sys.argv[4]))[704,"ZL3b-A","ii"]
    rows = [check(ids,v,k,ref) for k,ids in (("page",pages),("leaf",groups(pages)))]
    save("descriptive","unit blocks draws mean low high nonpositive fraction mcse",rows)
    print(rows)
