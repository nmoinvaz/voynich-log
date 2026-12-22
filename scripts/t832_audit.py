"""Audit nominal P numbers without reassigning any manuscript line."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import csv
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t832_gate import (OUT,READINGS,coverage,inventory,matches,matrix,pages_of,require,table,toy)


def admitted(repo,dl):
    raw,lang,selection,checks = inventory(repo,dl)
    checks["toy"] = toy("")
    for n,v in checks.items():
        require((OUT/(n+".csv")).read_bytes()==v,"anchor "+n)
    with (OUT/"gate.csv").open() as f:
        tests = list(csv.DictReader(f))
    require([r["reading"] for r in tests]==list(READINGS) and
            all(r["gate"]=="pass" for r in tests),"control failure")
    return raw,lang,selection


def independent(m):
    # Search all pairs directly by the threshold inequalities, including ties.
    result = {}
    for i,row in enumerate(m):
        if row[i]<F(3,10):
            continue
        for j,cost in enumerate(row):
            if i==j or cost>F(1,10):
                continue
            rivals = [z for k,z in enumerate(row) if k!=j]
            reverse = [v[j] for k,v in enumerate(m) if k!=i]
            if rivals and min(rivals+reverse)>=cost+F(3,20):
                result[i] = j
    return result


def fmt(x):
    return f"{float(x):.7f}"


def inspect(repo,dl):
    raw,lang,selection = admitted(repo,dl)
    left = raw["ZL3b"]
    rows,excluded,proposals,grouped,summary = [],[],[],[],[]
    for name in READINGS[1:]:
        right = raw[name]
        state = coverage(left,right)
        counts = Counter(state.values())
        eligible = {k for k,v in state.items() if v=="eligible"}
        for (p,n),why in state.items():
            if why!="eligible":
                show = lambda source:" ".join(str(len(u)) for u in source.get((p,n),[]))
                excluded.append([name,p,n,why,show(left),show(right)])
        considered,flags = set(),{}
        for p,keys in pages_of(left,eligible).items():
            m = matrix([left[k][0] for k in keys],[right[k][0] for k in keys])
            found = matches(keys,m)
            ref = {keys[i]:keys[j] for i,j in independent(m).items()}
            require(ref=={k:v[0] for k,v in found.items()},"reverse-neighbor check")
            flags.update(found)
            if len(keys)>=2:
                considered.update(keys)
            for i,k in enumerate(keys):
                d = min(m[i])
                near = " ".join(str(keys[j][1]) for j,v in enumerate(m[i]) if v==d)
                rows.append([name,p,k[1],lang[p],selection[k],len(keys),fmt(m[i][i]),near,
                             fmt(d),int(k in found)])
        swaps = 0
        for k,(alt,d,best,a,b) in sorted(flags.items()):
            swap = alt in flags and flags[alt][0]==k
            swaps += swap
            proposals.append([name,k[0],k[1],alt[1],fmt(d),fmt(best),fmt(a),fmt(b),int(swap),selection[k]])
        require(swaps%2==0,"paired swaps")
        for label in ("all","T653_kept","T654_excluded","T654_readable_ends","A","B"):
            subset = {k for k,s in selection.items() if label=="all" or
                      (label=="T653_kept" and s=="kept") or
                      (label=="T654_excluded" and s!="kept") or
                      (label=="T654_readable_ends" and s=="excluded_readable") or lang[k[0]]==label}
            n = len(subset & eligible)
            q = len(subset & flags.keys())
            grouped.append([name,label,len(subset),n,len(subset & considered),q,fmt(q/n) if n else ""])
        require(eligible,"no eligible lines")
        summary.append([name,len(state),counts["missing"],counts["duplicate"],counts["short"],len(eligible),
                        len(eligible-considered),len(considered),len(flags),swaps//2,fmt(len(flags)/len(eligible)),
                        "review" if 100*len(flags)>len(eligible) else "within"])
    return {
        "audit":table("reading union_ids missing duplicate short eligible singleton testable flags swaps fraction threshold",summary),
        "excluded":table("reading page number reason ZL_lengths other_lengths",excluded),
        "distances":table("reading page number section selection candidates nominal nearest_numbers nearest_distance flag",rows),
        "flags":table("reading page number proposed nominal distance forward_margin reverse_margin swap selection",proposals),
        "exposure":table("reading sample original eligible testable flagged fraction_eligible",grouped),
    }


if __name__=="__main__":
    output = inspect(Path(sys.argv[1]),Path(sys.argv[4]))
    for n,v in output.items():
        path = OUT/(n+".csv")
        if "--verify" in sys.argv:
            require(path.read_bytes()==v,"replay "+n)
        else:
            path.write_bytes(v)
    print(output["audit"].decode(),end="")
    print("refuted" if b",review\n" in output["audit"] else "supported")
