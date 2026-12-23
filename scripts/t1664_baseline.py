"""Post-hoc check of the pre-plant baseline on the same shuffled copies."""
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1664_control import SEED, SIZE, VARS, base, core, read, rows_of, sample, save


def direct(blocks,classes):
    # Compute the centered regression directly from rows, independently of the bootstrap sums.
    trials = Counter()
    first = Counter()
    predictors = defaultdict(list)
    for block in blocks:
        for t,y,*xs in block:
            trials[t] += 1
            first[t] += y
            predictors[classes[t]].append(xs)
    means = {k:[statistics.fmean(col) for col in zip(*v)] for k,v in predictors.items()}
    gram = [[0.]*3 for _ in range(3)]
    rhs = [0.]*3
    for block in blocks:
        for t,y,*xs in block:
            v = [x-m for x,m in zip(xs,means[classes[t]])]
            for i,u in enumerate(v):
                rhs[i] += u*(y-first[t]/trials[t])
                for j,z in enumerate(v):
                    gram[i][j] += u*z
    return base.solve(gram,rhs)


def run(data,out):
    _,units,twins,med = sample(data,"GC2a")
    source = [p for _,p in units]
    classes = [g for g,a,b in twins]
    check = [("arm","copy","r_before","rel_before","abs_before","rel_change","abs_change","max_error")]
    for row in read(out/"controls.csv"):
        if row["valid"]!="1":
            continue
        arm,i = row["arm"],row["copy"]
        key = f"{SEED}:{arm}:{i}"
        blocks = rows_of(core.copy_of(source,key),twins,med)
        start = direct(blocks,classes)
        base.plant(blocks,VARS[arm],SIZE,key+":plant")
        end = direct(blocks,classes)
        error = max(abs(x-float(row[v])) for x,v in zip(end,("r","rel","abs")))
        assert error<1e-10,(arm,i,error)
        check.append((arm,i,*start,end[1]-start[1],end[2]-start[2],error))
    for arm in ("rel","abs"):
        cols = list(zip(*(r[2:] for r in check[1:] if r[0]==arm)))
        print(arm,[statistics.fmean(col) for col in cols[:-1]],max(cols[-1]),flush=True)
    save(out/"baseline.csv",check)


def verify(mutate):
    toy = [[[0,y,x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)]]
    assert direct(toy,["ch"])==[0,0 if mutate else 1,0]


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
