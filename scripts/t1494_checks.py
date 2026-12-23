"""Compare frozen figures to the reconstructed layout tests."""
import csv
import math
import re
import sys
from pathlib import Path

def targets(path):
    rows = {}
    labels = ["pooled","A","B","plain","down","both","gen_plain","gen_down","gen_both"]
    for section in path.read_text().split("### ")[1:3]:
        reading = section.splitlines()[0]
        main = [line.split("|")[1:-1] for line in section.splitlines()
                if line.startswith(("| Voynich","| Latin","| T331")) and line.count("|")==11]
        classes = [line.split("|")[1:-1] for line in section.splitlines()
                   if line.startswith(("| Voynich","| Latin","| T331")) and line.count("|")==5]
        assert len(main)==len(classes)==9
        for label, row, extra in zip(labels,main,classes):
            vals = dict(zip(("pairs","echo_n","echo_oe","echo","echo_z","lower","lower_z","upper","upper_z"),
                            (v.strip() for v in row[1:])))
            for kind,cell in zip(("exact","edit","first"),extra[1:]):
                values = re.findall(r"[+-]?\d+(?:\.\d+)?",cell)
                assert len(values)==4
                vals.update({kind+field:v for field,v in zip(("_n","_oe","","_z"),values)})
            rows[reading,label] = vals
    return rows

def gate(label, lower, upper):
    if label.endswith("plain"):
        return lower<2 and upper<2
    if label.endswith("down"):
        return lower>=3 and upper<2
    return lower>=2 and upper>=2


def direction(lower,upper):
    if lower>=3 and upper<2:
        return "supported"
    if min(lower,upper)>=2 or upper>=3:
        return "refuted"
    return "abstain" if max(lower,upper)<2 else "undecided"


def allowance(printed,se=0,own=1000,original=1000):
    half = .5 * 10**(-len(printed.partition(".")[2]))
    return half + 4*math.hypot(se,se*math.sqrt(own/original))


def alternatives(lower,upper,lt,ut,decision):
    return {decision(a,b) for a in (lower-lt,lower,lower+lt)
            for b in (upper-ut,upper,upper+ut)}


def read(path):
    with path.open(newline="") as file:
        return {r["text"]:{k:float(v) for k,v in r.items() if k!="text"} for r in csv.DictReader(file)}


def audit(out,mode):
    targets_by_row = targets(out/"plan.md")
    checks = []
    precision = []
    def add(name,goal,value,tol,decides,match):
        checks.append((name,goal,value,tol,int(decides),match))
    def exact(name,goal,value,decides=True):
        add(name,goal,value,0,decides,int(value==goal))
    for reading in ("ZL3b","IT2a"):
        main = read(out/(reading+"_"+mode+".csv"))
        errors = read(out/(reading+"_"+mode+"_se.csv"))
        def compare(label,text,key,goal,decides,table=False):
            name = reading+"."+label
            if text.startswith("gen_"):
                add(name,goal,goal,"as printed",False,"carried")
                return
            v = main[text][key]
            integer = key=="pairs" or key.endswith("_n")
            tol = 0 if integer else allowance(goal,errors[text][key])
            if table:
                precision.append(round(v,len(goal.partition(".")[2]))==float(goal))
            add(name,goal,int(v) if integer else format(v,".12f"),format(tol,".12g"),
                decides,int(abs(v-float(goal))<=tol))
        for (tag,text),values in targets_by_row.items():
            if tag!=reading:
                continue
            for key,goal in values.items():
                decides = text in ("pooled","plain","down","both") and not key.startswith(("exact","edit","first"))
                compare(text+"."+key,text,key,goal,decides,True)
        compare("injection_rate","pooled","rate","0.0191" if reading=="ZL3b" else "0.0209",True)
        if reading=="ZL3b":
            for key,goal in dict(echo_oe="1.10",echo="+319",echo_z="6.9",denominator="16729",
                                 lower="+.027",lower_z="2.2",upper="-.008",upper_z="-0.7",rate=".0191").items():
                compare("F381."+key,"pooled",key,goal,True)
            for cls,goals in [("exact",("186","1.51","+63")),("edit",("622","1.25","+125")),
                              ("first",("2179","1.06","+129"))]:
                for suffix,goal in zip(("_n","_oe",""),goals):
                    compare("F381.B."+cls+suffix,"B",cls+suffix,goal,False)
            compare("F381.range_max","down","lower_z","18",True)
            compare("F381.range_min","gen_down","lower_z","8.6",False)
        else:
            for key,goal in dict(lower="+.002",lower_z="0.1",upper="-.026",upper_z="-2.1").items():
                compare("F381."+key,"pooled",key,goal,True)
        passed,compatible = True,True
        for label in ("plain","down","both","gen_plain","gen_down","gen_both"):
            carried = label.startswith("gen_")
            values = targets_by_row[reading,label] if carried else main[label]
            lo,up = float(values["lower_z"]),float(values["upper_z"])
            observed = gate(label,lo,up)
            if carried:
                exact(reading+".gate."+label,True,observed)
                possible = observed
            else:
                lt,ut = (allowance("0.0",errors[label][f]) for f in ("lower_z","upper_z"))
                possible = True in alternatives(lo,up,lt,ut,lambda a,b:gate(label,a,b))
                add(reading+".gate."+label,True,observed,"z margins",True,int(possible))
            passed &= observed
            compatible &= possible
        add(reading+".controls",True,passed,"gate margins",True,int(compatible))
        lo,up = (main["pooled"][f] for f in ("lower_z","upper_z"))
        lt,ut = (allowance("0.0",errors["pooled"][f]) for f in ("lower_z","upper_z"))
        expected = "undecided" if reading=="ZL3b" else "abstain"
        observed = direction(lo,up) if passed else "control-failed"
        ok = compatible and expected in alternatives(lo,up,lt,ut,direction)
        add(reading+".call",expected,observed,"z margins",True,int(ok))
        print(reading,mode,"controls",passed,"call",observed)
    assert len(set(row[0] for row in checks))==len(checks)
    name = "checks.csv" if mode=="keep" else "delete_checks.csv"
    with (out/name).open("w",newline="") as file:
        w = csv.writer(file,lineterminator="\n")
        w.writerow(("name","target","recount","tolerance","deciding","pass"))
        w.writerows(checks)
    fails = [row[0] for row in checks if row[-1]==0]
    print(mode,"rounded table",sum(precision),len(precision),"total",len(checks),
          "deciding",sum(r[4] for r in checks),"carried",sum(r[5]=="carried" for r in checks),
          "failed",len(fails),fails[:8])
    return all(r[-1] for r in checks if r[4])


def toy(mutate):
    assert direction(2.2,-.7)=="undecided"
    assert direction(.1,-2.1)=="abstain"
    assert gate("down",3,-2.1) and not gate("both",3,-2.1)
    assert gate("plain",1.99,-3) != mutate
    assert math.isclose(allowance("1.10",.01),.005+.04*math.sqrt(2))
    assert alternatives(3.,0.,.1,.1,direction)=={"supported","undecided"}


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        path = Path(sys.argv[1])
        audit(path,"delete")
        if not audit(path,"keep"):
            raise SystemExit("Deciding mismatch")
