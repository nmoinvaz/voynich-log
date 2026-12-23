"""Audit table cells, repeated claims, control decisions and the reported conclusion."""
import csv
import math
import re
import sys
from pathlib import Path
from statistics import stdev

FIELDS = ("n","cross","pred","gap","excess","low","high","below","total","same")
SEEDS = ("21","22","23")


def load(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def tolerance(goal, se=0., own=2000, target=2000):
    half = .5*10**-len(goal.split(".")[1])
    return half + 4*math.hypot(se,se*math.sqrt(own/target))


def gate(lo, hi, loose, lo_tol, hi_tol):
    if loose:
        return hi < 0, hi < hi_tol
    return lo <= 0 <= hi, lo <= lo_tol and hi >= -hi_tol


def audit(out):
    data = {(r["text"],r["subset"]):r for r in load(out/"keep_scores.csv")}
    pairs = load(out/"keep_pairs.csv")
    checks = []
    margins = {}

    def add(name, expected, got, tol, decides, ok):
        checks.append((name,expected,got,tol,int(decides),int(ok)))

    def exact(name, expected, got, decides=True):
        add(name,expected,got,0,decides,str(expected)==str(got))

    def number(label, key, field, goal, decides=True):
        row = data[key]
        value = row[field]
        if field in ("n","below","total"):
            exact(label,goal,value,decides)
            return
        se, n = 0., 2000
        if field in ("low","high"):
            se = float(row[field+"_se"])
        elif key[0].split(".")[0] in SEEDS and field != "gap":
            suffix = key[0].split(".")[1]
            se = stdev(float(data[s+"."+suffix,key[1]][field]) for s in SEEDS)
            n = 1
        tol = tolerance(goal,se,n,n)
        margins[key,field] = tol
        add(label,goal,value,format(tol,".10f"),decides,abs(float(value)-float(goal))<=tol)

    sheets = {(r["quire"],r["sheet"]) for r in pairs}
    exact("eligible",34,len(sheets))
    for q,s in sorted(sheets):
        cross = [r for r in pairs if (r["quire"],r["sheet"])==(q,s) and r["relation"]=="cross"]
        exact("cross_pairs."+q+s,4,len({(r["a"],r["b"]) for r in cross}))
    lines = (out/"plan.md").read_text().splitlines()
    table = [line.strip("|").strip().split(" | ") for line in lines if line.count("|")==10]
    if len(table)!=29:
        raise SystemExit("Missing planned table cells")
    rounded = 0
    covered = set()
    for i,cells in enumerate(table[2:],5):
        label,sub = cells[:2]
        if label=="Voynich":
            text = label
        else:
            text = ("Timm" if label.startswith("Timm") else re.search(r"seed (\d+)",label)[1])
            text += ".loose" if "loose" in label else ".binding"
        key = text,sub
        covered.add(key)
        stem = f"line{i}.{text}.{sub}."
        if label.startswith("Scribe"):
            exact(stem+"seed",text.split(".")[0],data[key]["text"].split(".")[0],sub=="A+B")
        nums = cells[2:6]+re.findall(r"[+-]?\d+\.\d+",cells[6])+cells[7].split("/")+[cells[8]]
        if len(nums)!=len(FIELDS):
            raise SystemExit("Malformed numeric row")
        for field,goal in zip(FIELDS,nums):
            decides = (sub=="A+B" and field!="same") or (text=="Voynich" and field=="excess")
            number(stem+field,key,field,goal,decides)
            places = len(goal.partition(".")[2])
            rounded += round(float(data[key][field]),places)==float(goal)
    assert len(covered)==len(data)==27
    print("Table matches at printed precision",rounded,"of",len(data)*len(FIELDS))

    passed = compatible = True
    for k,row in data.items():
        text,sub = k
        if sub!="A+B" or text=="Voynich":
            continue
        lt,ht = margins[k,"low"],margins[k,"high"]
        yes,ok = gate(float(row["low"]),float(row["high"]),text.endswith(".loose"),lt,ht)
        passed &= yes
        compatible &= ok
        add("gate."+text,True,yes,"endpoint margins",True,ok)
    for label in ["line34.controls","F303.controls"]:
        add(label,"PASS","PASS" if passed else "FAIL","endpoint margins",True,compatible)
    for seed,high,low,bhigh in zip(SEEDS,["-5.81","-6.12","-3.97"],
                                  ["-6.50","-3.26","-1.91"],["+1.87","+5.06","+10.16"]):
        number("line33."+seed+".loose.high",(seed+".loose","A+B"),"high",high)
        for field,value in [("low",low),("high",bhigh)]:
            number("line33."+seed+".binding."+field,(seed+".binding","A+B"),field,value)
    for text,field,value in [("loose","high","-3.79"),("binding","low","-6.70"),("binding","high","+7.58")]:
        number("line34."+text+"."+field,("Timm."+text,"A+B"),field,value)

    v = ("Voynich","A+B")
    for prefix,values in [("line35",("-12.12","-16.59","-7.72")),
                          ("F303.brief",("-12.1","-16.6","-7.7")),
                          ("F303.detail",("-12.12","-16.59","-7.72"))]:
        for field,value in zip(("excess","low","high"),values):
            number(prefix+"."+field,v,field,value)
    for lang,short,long in [("A","-14.7","-14.66"),("B","-8.3","-8.31")]:
        number("F303.brief."+lang,("Voynich",lang),"excess",short)
        number("F303.detail."+lang,("Voynich",lang),"excess",long)
    for field,value in [("below","25"),("total","30")]:
        number("F303."+field,v,field,value)
    for order,value in [("loose","-10.83"),("binding","+0.11")]:
        number("F303.Timm."+order,("Timm."+order,"A+B"),"excess",value)
    for seed,value in zip(SEEDS,["-2.2","+0.9","+3.9"]):
        number("F303.binding."+seed,(seed+".binding","A+B"),"excess",value)
    for fn,value in [(min,"-14.2"),(max,"-9.9")]:
        key = fn([(s+".loose","A+B") for s in SEEDS], key=lambda k:float(data[k]["excess"]))
        number("F303.loose."+fn.__name__,key,"excess",value)
    exact("F303.stronger_A",True,float(data["Voynich","A"]["excess"])<float(data["Voynich","B"]["excess"]))
    negative,ok = gate(float(data[v]["low"]),float(data[v]["high"]),True,0,margins[v,"high"])
    add("line35.robust",True,passed and negative,"endpoint margins",True,compatible and ok)
    exact("F303.exploratory",True,"exploratory" in (out.parent/"t301.md").read_text().splitlines()[-1])
    assert len(set(row[0] for row in checks))==len(checks)
    with (out/"checks.csv").open("w",newline="") as file:
        w = csv.writer(file,lineterminator="\n")
        w.writerow(("name","target","recount","tolerance","deciding","pass"))
        w.writerows(checks)
    print("Checks",len(checks),"deciding",sum(r[4] for r in checks),
          "failures",[r[0] for r in checks if not r[5]])
    if any(r[4] and not r[5] for r in checks):
        raise SystemExit("Deciding failure")


def toy(mutate):
    assert tolerance("0.00")==.005
    assert math.isclose(tolerance("2.3",1,4,1),.05+4*math.sqrt(5))
    assert gate(-3,.01,True,.1,.1)==(False,True)
    assert gate(-3,.01,False,.1,.1)==(True,True)
    assert gate(-3,.5,True,.1,.1)==(False,mutate)


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        audit(Path(sys.argv[1]))
