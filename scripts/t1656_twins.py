"""Select twins from each reading's interior type histogram only."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1652_twins import t1600

FILES = ("ZL3b","IT2a")
BASE = Path("results/t1656")


def save(path,rows):
    with path.open("w",encoding="utf8",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def choose(hist):
    return [(w,"sh"+w[2:],hist[w],hist["sh"+w[2:]]) for w in sorted(hist)
            if w.startswith("ch") and hist[w]>=30 and hist["sh"+w[2:]]>=30]


def run(data,out):
    out.mkdir(parents=True,exist_ok=True)
    twins = [("reading","ch","sh","ch_interior","sh_interior")]
    summary = [("reading","sha256","lines","interior","q_initial_interior","twins")]
    for name in FILES:
        path = data/"ivtff"/(name+"-n.txt")
        with path.open(encoding="utf8") as f:
            lines = t1600.load(f,None)
        counts = t1600.mid_counts(lines)
        pairs = choose(counts)
        assert pairs==[(w,v,counts[w],counts[v]) for w,v in t1600.twins(counts)["ch"]]
        twins.extend((name,*row) for row in pairs)
        q = sum(n for w,n in counts.items() if w.startswith("q"))
        summary.append((name,hashlib.sha256(path.read_bytes()).hexdigest(),len(lines),
                        sum(counts.values()),q,len(pairs)))
        print(summary[-1])
    save(out/"twins.csv",twins)
    save(out/"types.csv",summary)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        counts = Counter({"cha":30,"sha":30,"chb":31,"shb":29,"ach":100,"ash":100})
        assert choose(counts)==[("cha","sha",30,30 if sys.argv[1]=="--verify" else 31)]
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
