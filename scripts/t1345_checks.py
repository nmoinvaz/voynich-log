"""Check the six cells against the manuscript tables and non-gate score fields."""
from decimal import Decimal
from pathlib import Path
import csv
import math
import re
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1345_count as b

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("paragraphs lines words pairs mi_z oe same_z positive cov within es ee ss "
          "call_es call_ee call_ss verdict").split()
PRIMARY = set("paragraphs lines words pairs mi_z oe same_z positive mi_pass same_pass es".split())


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def z_error(null, z):
    m, s = st.mean(null), st.pstdev(null)
    u = [(v-m)/s for v in null]
    return st.pstdev([-v - z*(v*v-1)/2 for v in u]) / math.sqrt(len(null))


def errors(score, junction, profile):
    result = {}
    mi, same = ([float(r[k]) for r in junction] for k in ("mi","same"))
    result["mi_z"] = z_error(mi, float(score["mi_z"]))
    result["same_z"] = z_error(same, float(score["same_z"]))
    result["oe"] = abs(float(score["oe"]))*st.pstdev(same)/st.mean(same)/math.sqrt(len(same))
    within = [float(r["within"]) for r in profile]
    result["within"] = st.stdev(within)/math.sqrt(len(within))
    for key in ("es","ee","ss"):
        ratio = float(score[key])
        influence = [(ratio*w-float(r[key]))/float(score["within"])
                     for w,r in zip(within,profile)]
        result[key] = st.stdev(influence)/math.sqrt(len(influence))
    return result


def compare(expected, measured, se1=0., se2=0., percent=False):
    if not re.fullmatch(r"-?(?:\d+|\d*\.\d+)", expected):
        return 0., expected == measured
    unit = float(Decimal(1).scaleb(Decimal(expected).as_tuple().exponent))
    allowance = .5*unit if "." in expected or percent else 0.
    tol = allowance + 4*math.hypot(se1,se2)
    error = abs(float(measured)-float(expected))
    return tol, error <= tol + (1e-13 if tol else 0)


def verify(mutate):
    b.check(compare(".72","0.723",.002,.002) == compare("0.72","0.723",.002,.002),
            "leading decimal")
    b.check(compare("68","67.9",percent=True) == (.5,True), "percentage")
    b.check(compare("12","13") == (0,False), "integer mismatch")
    b.check(compare("0.19","0.194")[1], "rounding")
    b.check(compare("1.0","3.06",.3,.4)[1] == mutate, "combined error")
    b.check(compare("word-like","undecided")[1] is False, "call mismatch")


def markdown(file):
    return (ROOT/"results/t690"/(file+".md")).read_text().splitlines()


def cells(text, n):
    return [s.strip() for s in text[n-1].strip("|").split("|")]


def run(review, out):
    old = {}
    for edition, hand, *values in csv.reader(sys.stdin, delimiter="\t"):
        b.check(len(values) == len(FIELDS), "missing original cell field")
        old[edition,hand] = dict(zip(FIELDS,values))
    ids = {(ed,h) for ed in ["ZL3b","IT2a"] for h in "123"}
    b.check(set(old) == ids, "missing original cell")
    plan, report = markdown("plan"), markdown("t690")
    with (ROOT/"findings.csv").open() as f:
        line, finding = next((i,r) for i,r in enumerate(csv.reader(f),1) if r[0]=="F799")
    zls = finding[5].split(";")
    mz = re.findall(r"\d+\.\d+",zls[0])
    oe = re.findall(r"\.\d+",zls[1])
    es = re.findall(r"\.\d+",zls[3])
    b.check((len(mz),len(oe),len(es)) == (6,6,3), "finding columns")
    null, profile = (rows(review/(k+".csv")) for k in ("null","profile_null"))
    all_checks = []
    summary = rows(review/"summary.csv")
    b.check(len(summary)==6 and {(s["edition"],s["hand"]) for s in summary}==ids, "cells")
    for rec in summary:
        ed, hand = rec["edition"],rec["hand"]
        ref = old[ed,hand]
        def sample(table):
            return [v for v in table if (v["edition"],v["hand"])==(ed,hand)]
        a, p = sample(null), sample(profile)
        b.check((len(a),len(p)) == (200,20), "draw counts")
        se1, se2 = (errors(v,a,p) for v in (ref,rec))
        pos = float(rec["mi_z"]) >= 4
        neg = float(rec["same_z"]) <= -4
        rec.update(positive=str(pos and neg).lower(), mi_pass="yes" if pos else "no",
                   same_pass="yes" if neg else "no", percent=str(100*float(rec["cov"])))
        def add(source, label, key, value, measured=None):
            estimate = rec[key] if measured is None else measured
            x, y = se1.get(key,0.), se2.get(key,0.)
            tol, ok = compare(value, estimate, x, y, key=="percent")
            all_checks.append((f"{ed}.{hand}.{label}.{key}",value,estimate,tol,
                               int(key in PRIMARY),int(ok),source,x,y))

        for k in FIELDS:
            add(f"results/t690/score_{ed}_{hand}.json","stored",k,ref[k])
        i = int(hand)-1
        j = int(ed=="IT2a")
        row = cells(plan,19+i)
        b.check(row[0]==hand,"plan hand")
        for k,s in zip(("paragraphs","lines","words"),row[3+j].split(" / ")):
            add(f"results/t690/plan.md:{19+i}","plan",k,s.replace(",",""))
        for start, keys in [(11,{1:"lines",2:"pairs",7:"mi_z",8:"oe",9:"same_z",10:"positive"}),
                            (21,{2:"mi_pass",4:"same_pass"}),
                            (35,{1:"words",2:"percent",3:"es",4:"ee",5:"ss",6:"verdict"})]:
            number = start + 38*j + i
            source = f"results/t690/t690.md:{number}"
            row = cells(report, number)
            b.check(row[0]==hand,"report hand")
            for col,k in keys.items():
                value = row[col].rstrip("%")
                if k == "positive":
                    add(source,"report",k,value,"yes" if pos and neg else "no")
                else:
                    add(source,"report",k,value)
            if start==35:
                for k, call in zip(("call_es","call_ee","call_ss"),row[7].split("/")):
                    add(source,"report",k,call)
        src = f"findings.csv:{line}"
        add(src,"F799","mi_z",mz[i+3*j])
        add(src,"F799","oe",oe[i+3*j])
        if j==0:
            add(src,"F799","es",es[i])
    b.check(len({r[0] for r in all_checks})==len(all_checks),"duplicate check")
    b.save(out,"checks","name T690 recount tolerance deciding pass source SE_T690 SE_own",all_checks)
    print("checks",len(all_checks),"deciding",sum(r[4] for r in all_checks))
    print("failed",[r[0] for r in all_checks if not r[5]])
    print("refuted" if any(r[4] and not r[5] for r in all_checks) else "supported")


if __name__ == "__main__":
    b.cli(run,verify)
