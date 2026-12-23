"""Check the paired rows, control calibration, half-quire cells and ledger."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1455_blind import write, require
from t1455_review import LEAD, ALPHA, ALARMS, MINIMUM, TAIL

N_SIGN, N_BOOT, N_LATIN = 10000, 5000, 20
FIELDS = "leaves recto verso difference lo hi p"
REPORT = {
    "page": [
        "54 .062 .063 -.0008 -.0177 .0155 .5358",
        "36 .068 .055 .0122 -.0027 .0267 .0566",
        "54 .063 .063 -.0003 -.0163 .0149 .5158",
        "36 .070 .056 .0142 -.0013 .0292 .0374"],
    "later": [
        "29 .041 .043 -.0019 -.0128 .0077 .6158",
        "30 .049 .044 .0051 -.0085 .0174 .2302",
        "30 .042 .043 -.0010 -.0108 .0075 .5656",
        "30 .049 .043 .0067 -.0062 .0190 .1584"]}
HALVES = [".062 27 .069 27", ".060 30 .057 30", ".069 21 .059 18", ".062 20 .055 23",
          ".062 27 .070 27", ".061 30 .056 30", ".070 21 .059 18", ".065 20 .056 23"]


def decide(passed, rows):
    if not passed:
        return "control-failed"
    if all(float(r["p"])<=.01 for r in rows):
        return "supported"
    if all(float(r["hi"])<LEAD for r in rows):
        return "refuted"
    return "undecided"


def uncertainty(field, target, row):
    hit = field in ("detected","false")
    if field in ("lo","hi"):
        n, ref = int(row["boot"]), N_BOOT
        own = float(row["se_"+field])
        return own, own*math.sqrt(n/ref)
    if hit:
        n, ref = int(row["pours"]), N_LATIN
        x, y = int(row[field]), int(target)
        q = x/n
    elif field=="p":
        n, ref = int(row["flips"]), N_SIGN
        x, y = int(row["hits"]), max(0,round(float(target)*(ref+1)-1))
        q = float(row[field])
    else:
        return 0,0
    if x in (0,n) or y in (0,ref):
        q = (x+y+1)/(n+ref+2)
    own = math.sqrt(q*(1-q)/n)
    other = own*math.sqrt(n/ref)
    return (own*n,other*ref) if hit else (own,other)


def comparisons(out,mode):
    def load(name):
        with (out/(name+".csv")).open() as stream:
            return [row for row in csv.DictReader(stream) if row["braces"]==mode]
    scores = {(r["kind"],r["text"],r["lang"]):r for r in load("summary")}
    controls = {r["kind"]:r for r in load("controls")}
    halves = {(r["text"],r["lang"],r["half"],r["side"]):r for r in load("halves")}
    result = []

    def check(prefix,source,row,fields,targets):
        for field,expected in zip(fields.split(),targets.split(),strict=True):
            value = str(row[field])
            own,other = uncertainty(field,expected,row)
            if field in ("false","detected","p","lo","hi"):
                places = len(expected.partition(".")[2])
                tolerance = .5*10**-places + 4*math.hypot(own,other)
                ok = abs(float(value)-float(expected))<=tolerance
            elif field in ("recto","verso","difference","negative","added","share"):
                places = len(expected.partition(".")[2])
                tolerance = .5*10**-places
                ok = round(float(value),places)==float(expected)
            else:
                tolerance = 0
                ok = value==expected
            result.append({"name":prefix+"."+("mean" if field=="negative" else field), "target":expected,"recount":value,
                           "tolerance":tolerance,"deciding":1,"pass":int(ok),
                           "source":source,"se_own":own,"se_target":other})

    for kind, code, languages, finding, control, decision in [
        ("page","t418a","AB","F448","54 2 12 .0010 0.08 .0114","undecided"),
        ("later","t418f","BA","F450","29 1 19 .0004 0.1 .0138","refuted")]:
        here = f"results/{code}/{code}.md:"
        ledger = "findings.csv:"+("449" if kind=="page" else "451")
        ctl = controls[kind]
        n, false, det, neg, q, addition = control.split()
        ctl.update(lead=LEAD, alpha=ALPHA, limit=ALARMS, minimum=MINIMUM)
        check(code+".design",here+"5",ctl,"pours","20")
        check(code+".negative",here+"7",ctl,"leaves false pours negative alpha limit",
              f"{n} {false} 20 {neg} 0.05 3")
        check(code+".positive",here+"8",ctl,"leaves detected pours lead q added alpha minimum",
              f"{n} {det} 20 0.011 {q} {addition} 0.05 10")
        check(code+".control",here+"10",ctl,"passed","1")
        check(finding+".negative",ledger,ctl,"false pours",f"{false} 20")
        check(finding+".positive",ledger,ctl,"detected pours passed",f"{det} 20 1")
        if kind=="page":
            check(code+".design",here+"3",scores[kind,"ZL","A"],"flips boot","10000 5000")
        check(code+".interval",here+"12",dict(level=round(100*(1-2*TAIL))),"level","95")
        if kind=="page":
            check("F448.evidence",ledger,dict(lead=LEAD),"lead","0.011")
        primary = []
        for j,text in enumerate(("ZL","IT2a")):
            for k,lang in enumerate(languages):
                index = 2*j+k
                r = scores[kind,text,lang]
                check(f"{code}.{text}.{lang}",here+str(14+index),r,FIELDS,REPORT[kind][index])
                if k==0:
                    primary.append(r)
                    vals = REPORT[kind][index].split()
                    check(f"{code}.decision.{text}",here+"19",r,"p hi",vals[-1]+" "+vals[-2])
        call = decide(int(ctl["passed"]),primary)
        check(code+".decision",here+"19",dict(lead=LEAD,call=call),"lead call","0.011 "+decision)
        check(finding,ledger,dict(lead=LEAD,call=call),"lead call","0.011 "+decision)

    for i,values in enumerate(HALVES):
        text,lang,half = ("ZL","IT2a")[i//4],"AB"[i//2%2],("outer","inner")[i%2]
        for j,side in enumerate("rv"):
            fields = " ".join(values.split()[2*j:2*j+2])
            check(f"half.{text}.{lang}.{half}.{side}",f"results/t418a/t418a.md:{25+i}",
                  halves[text,lang,half,side],"share n",fields)

    for j,text in enumerate(("ZL","IT2a")):
        a,b,f = scores["page",text,"A"],scores["page",text,"B"],scores["later",text,"B"]
        prefix = "F448."+text
        source = "findings.csv:449"
        if j==0:
            check(prefix+".prose",source,a,"recto verso lo hi",".062 .063 -.018 .016")
        check(prefix+".prose",source,a,"leaves difference p",("54 -.0008 .54","54 -.0003 .52")[j])
        check(prefix+".B",source,b,"difference p",(".012 .057",".014 .037")[j])
        check(prefix+".evidence",source,a,"recto verso hi",(".062 .063 .0155",".063 .063 .0149")[j])
        check(prefix+".evidence.B",source,b,"difference",(".012",".014")[j])
        prefix = "F450."+text
        source = "findings.csv:451"
        check(prefix+".prose",source,f,"recto verso difference p",
              (".041 .043 -.0019 .62",".042 .043 -.0010 .57")[j])
        if j==0:
            check(prefix+".prose",source,f,"hi",".008")
        check(prefix+".evidence",source,f,"recto verso p",(".041 .043 .62",".042 .043 .57")[j])
    return result


def run(out):
    results = comparisons(out,"keep")
    alternate = comparisons(out,"delete")
    for row,other in zip(results,alternate,strict=True):
        require(row["name"]==other["name"],"alignment")
        row["deleted"] = other["recount"]
    require(len(results)==len({r["name"] for r in results}),"duplicate")
    write(out/"checks.csv",results)
    failed = [row for row in results if not row["pass"]]
    print(len(results),"deciding",len(failed),"failed")
    for row in failed:
        print(row)


def test(mutate):
    rows = [dict(p=.05,hi=.010),dict(p=.02,hi=.011)]
    require(decide(True,rows)==("refuted" if mutate else "undecided"),"strict upper")
    rows[1]["hi"] = .009
    require(decide(True,rows)=="refuted" and decide(False,rows)=="control-failed","gate")
    require(decide(True,[dict(p=.01,hi=.04)]*2)=="supported","support")
    se,ref = uncertainty("false","0",dict(pours=20,false=0))
    require(se==ref and se>0,"pooled boundary")
    require(uncertainty("lo",".01",dict(boot=5000,se_lo=.002))==(.002,.002),"quantile")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[2]))
