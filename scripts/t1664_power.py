"""Calculate the two powers from predictors and twin totals without fitting real labels."""
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1664_counts import READINGS, base, core, read, sample, save

SIZE = .08
LEVEL = .97
AXES = ("r","rel","abs")


def rows_of(paras,twins,median):
    index = core.index_of(twins)
    blocks = []
    for para in paras:
        rows = []
        for _,w,before,_,total,r in core.mid_tokens(para):
            for t,y in index.get(w,()):
                rows.append([t,y,r,before/total,min(3.,before/median)])
        blocks.append(rows)
    return blocks


def power(se):
    normal = statistics.NormalDist()
    return normal.cdf(SIZE/se-1.96)+normal.cdf(-SIZE/se-1.96)


def design(data,out):
    table = [("reading","median","rows","correlation","se_r","se_rel","se_abs",
              "shift","power_rel","power_abs","bar","both_pass")]
    for inventory in read(out/"counts.csv"):
        name = inventory["reading"]
        _,units,twins,median = sample(data,name)
        assert float(inventory["median"])==median
        blocks = rows_of([p for _,p in units],twins,median)
        classes = [g for g,_,_ in twins]
        # Destroy the observed association within each twin. Only its margin enters.
        frozen = [r for r in read(out/"twins.csv") if r["reading"]==name]
        counts = Counter(row[0] for block in blocks for row in block)
        left = [int(r["n_first"]) for r in frozen]
        assert len(frozen)==len(twins)
        for t,r in enumerate(frozen):
            assert (r["family"],r["first"],r["partner"])==twins[t]
            assert counts[t]==left[t]+int(r["n_partner"])
        for block in blocks:
            for row in block:
                t = row[0]
                row[1] = int(left[t]>0)
                left[t] -= row[1]
        assert not any(left)
        se,matrix = base.design_se(blocks,classes)
        corr = matrix[1][2]/math.sqrt(matrix[1][1]*matrix[2][2])
        pr,pa = map(power,se[1:])
        assert sum(counts.values())==int(inventory["memberships"])
        table.append((name,median,sum(counts.values()),corr,*se,SIZE,pr,pa,LEVEL,int(min(pr,pa)>=LEVEL)))
        print(table[-1],flush=True)
    assert [r[0] for r in table[1:]]==list(READINGS)
    save(out/"power.csv",table)


def verify(mutate):
    # Check the cap with a paragraph longer than three median units.
    p = ("f1r","A",[(True,[("z",12),("a",1),("b",1),("z",1)])])
    row = rows_of([p],[("ch","a","b")],4)[0][-1]
    assert row==[0,0,2/3,13/15,3.]
    # Perfectly balanced binary cube gives independent slope variances.
    blocks = [[[0,int(x),x,y,z] for x in (0.,1.) for y in (0.,1.) for z in (0.,1.)]]
    se,_ = base.design_se(blocks,["ch"])
    assert all(math.isclose(s,math.sqrt(.125)) for s in se)
    assert (power(.02)>.97 and power(.03)<.97)==(not mutate)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        design(Path(sys.argv[1]),Path(sys.argv[2]))
