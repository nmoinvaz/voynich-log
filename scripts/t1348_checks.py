"""Check GC measurements, classifications and aggregate calls under explicit rules."""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
import csv
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1348_blind import table

GROUPS="slots contexts junction links echo finals openings layout marks breaks placement".split()
NUM=r"[+-]?(?:\d*\.\d+|\d+)"
LABELS={
    "1a":"A_both A_first B_both B_first","1b":"A_start A_end B_start B_end",
    "1c":"A_D B_D","1d":"A_e A_i B_e B_i","1e":"z ratio","1f":"context total","1g":"free total",
    "1h":"A_R A_Q3 B_R B_Q3","1i":"A_delta A_z B_delta B_z","2a":"A_z B_z",
    "2b":"A_oe A_z B_oe B_z","3a":"A_first A_rest B_first B_rest",
    "3b":"A_rho A_low A_high B_rho B_low B_high","4b":"z","4c":"A_oe A_z B_oe B_z",
    "4d":"z","4e":"z excess","4f":"D low high","5a":"z","6a":"peak z","6b":"K low high",
    "7a":"A_es A_ee A_ss B_es B_ee B_ss","7b":"A_R B_R","7c":"A_letter A_verbose B_letter B_verbose",
    "8a":"excess z","8b":"excess z r correlation_z","8c":"A_percent A_p B_percent B_p",
    "9a":"z","9b":"z","9c":"z","9d":"z oe","9e":"z oe","10a":"A_lock B_lock",
    "10b":"A_swaps B_swaps","10c":"rate low high","11b":"F low high","11c":"e low high",
    "11d":"E low high","11e":"W low high count","11f":"D low high","L1":"A_percent B_percent",
    "L5":"A_oe A_p95 B_oe B_p95"}
FIXED={"6a","6b","10a","10b","11b","11c","11d","11e","11f"}
Z_N={"1e":500,"1i":200,"2a":200,"2b":200,"3a":100,"4b":500,"4c":200,"4d":2000,
     "4e":1000,"6a":1000,"8a":500,"8b":500,"9a":300,"9b":300,"9c":300,"9d":300,"9e":300}


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def numbers(text):
    clean=text.replace("Q3","Q").replace("E_03","E")
    return re.findall(NUM,re.sub(r"(?<=\d)-(?=\d)"," ",clean))


def compare(old,new,s,t,unit=None):
    old=str(old)
    if not re.fullmatch(NUM,old):
        return 0,int(old==str(new))
    if unit is None:
        unit=float(Decimal(1).scaleb(Decimal(old).as_tuple().exponent)) if "." in old else 0
    tol=unit/2+4*math.hypot(s,t)
    return tol,int(abs(float(old)-float(new))<=tol+1e-13)


def summarize(calls):
    counts=Counter(calls)
    n=sum(counts.values())
    rate=counts["replicates"]/n
    verdict="in doubt" if counts["contradicts"] else "stands" if rate>=.8 else "partial"
    return [n,counts["replicates"],counts["weaker"],counts["contradicts"],
            counts["unresolved"],100*rate,verdict]


def ending_class(met,z):
    if met: return "replicates"
    return "contradicts" if z>=1.645 else "unresolved"


def classify(k,met,v,jz,bad):
    if met: return "replicates","replicates"
    if k=="7b": return ending_class(met,jz),"contradicts"
    # Direction checks on rows missing their bars. Unanticipated misses require review.
    if k=="1b": opposite=max(v)==0
    elif k=="1f": opposite=any(w["call"]=="spelled" for w in bad)
    elif k in ("9a","9b","9c"): opposite=v[0]<=-1.645
    else: raise ValueError(f"additional miss requires direction review at {k}")
    flag="contradicts" if opposite else "weaker"
    return flag,flag


def verify(mutate):
    require(compare(".049",.0494,0,0)[1],"rounded")
    require(compare("3",4,0,0)[1]==0,"count")
    require(compare("0.10",.11,.002,.002)[1],"combined SE")
    require(ending_class(False,1.645)=="contradicts","opposite threshold")
    require(ending_class(False,1.02)==("contradicts" if mutate else "unresolved"),"7b significance")


def run(review,out):
    data=defaultdict(list)
    for f in GROUPS:
        for row in read(review/(f+".csv")): data[row["row"]].append(row)
    require(set(data)==set(LABELS),"missing measurements")
    checks=[]
    def check(name,old,new,source,decide=False,s=0.,t=0.,method="exact",unit=None):
        tol,ok=compare(old,new,s,t,unit)
        checks.append((name,old,new,tol,int(decide),ok,source,s,t,method))
    switches=read(review/"switches.csv")
    bad=[w for w in switches if w["switch"] not in ("e-run","i-run") and
         (w["layout"]=="B" or w["switch"] not in ("k/t","d before final y")) and w["call"]!="context-set"]
    ending=read(review/"ending.csv")[0]
    jz=float(ending["z"])
    table_lines=(ROOT/"results/t646/table.md").read_text().splitlines()
    plan_lines=(ROOT/"results/t646/plan.md").read_text().splitlines()
    info={r.split("|")[1].strip():re.search(r"\((F\d+)\)",r)[1] for r in plan_lines[69:113]}
    source_f="findings.csv:791"
    decisions=[]
    records={}
    # Use original full precision where the row outputs preserve it.
    orig=ROOT/"results/t646/gc"
    precise={}
    for line in (orig/"t327.out").read_text().splitlines():
        o=json.loads(line)
        name=o["lang"]
        if o["pairing"]=="word i -> word i+1" and (o["fx"],o["fy"])==("L","F"):
            precise["2a",name+"_z"]=o["mi_z"]
            precise["2b",name+"_z"]=o["same_z"]
        if o["pairing"]=="line start -> next line start" and o["fx"]==o["fy"]=="F":
            precise["4c",name+"_z"]=o["same_z"]
    for lg,direction in json.loads((orig/"item3.out").read_text())["res"].items():
        precise["3a",lg+"_first"]=direction["f_given_rest"]
        precise["3a",lg+"_rest"]=direction["rest_given_f"]
    marks=json.loads((orig/"t383a.json").read_text())["voynich_AB"]
    for k,kind,var in [("9a","plume","next"),("9b","plume","prime"),("9c","loop","prime"),
                       ("9d","plume","par"),("9e","plume","crowd")]:
        precise[k,"z"]=marks[kind]["vars"][var]["z"]

    for k,printed,strict_ref in table():
        line=next(i for i,s in enumerate(table_lines,1) if s.startswith("| "+k+" |"))
        src=f"results/t646/table.md:{line}"
        fields=LABELS[k].split()
        targets=numbers(printed)
        if k in FIXED: targets=targets[:-1]
        require(len(targets)==len(fields)==len(data[k]),f"{k} field count {targets}")
        vals=[float(w["value"]) for w in data[k]]
        met=bool(int(data[k][0]["met"]))
        require([int(w["index"]) for w in data[k]]==list(range(1,len(fields)+1)),k+" order")
        require(all(bool(int(w["met"]))==met for w in data[k]),k+" inconsistent call")
        for label,old,row in zip(fields,targets,data[k]):
            se=float(row["se"])
            original=se
            if k in Z_N and (label.endswith("z") or k=="3a"):
                original=zerr(float(precise.get((k,label),old)),Z_N[k])
            if k=="8c" and label.endswith("_p"):
                p=float(old)
                original=math.sqrt(p*(1-p)/2000)
            check(k+"."+label,old,row["value"],src,False,original,se,row["method"])
            records[k,label]=(row["value"],original,se,row["method"])
        issue,strict=classify(k,met,vals,jz,bad)
        ref="unresolved" if k=="7b" else strict_ref
        check(k+".issue",ref,issue,source_f if k=="7b" else src,True)
        check(k+".strict",strict_ref,strict,src)
        if k=="1f":
            require(len(bad)==1,"switch exceptions")
            for name,expected in [("layout","A"),("switch","a/o before closer"),("call","unclear")]:
                check("1f."+name,expected,bad[0][name],src)
            zz=float(bad[0]["z"])
            check("1f.context_z","3.8",zz,"results/t646/README.md:25",False,
                  zerr(3.8,40),zerr(zz,40),"normal z n=40")
        if k in ("7a","7b","7c"):
            if k=="7a":
                classes=["word-like" if all(a/1.5<=x<=b*1.5 for x,(a,b) in zip(xs,ranges))
                          else "outside" for xs,ranges in
                          [(vals[:3],[(.09,.25),(.08,.23),(.10,.33)]),
                           (vals[3:],[(.08,.19),(.07,.17),(.09,.28)])]]
                expected=["word-like"]*2
            elif k=="7b":
                classes=data[k][0]["detail"].split(" / ")
                expected=["agreement-like","undecided"]
            else:
                classes=["letter" if x<y else "verbose" for x,y in zip(vals[::2],vals[1::2])]
                expected=["letter"]*2
            for lg,a,b in zip(LANG,expected,classes):
                check(k+"."+lg+"_class",a,b,src)
        decisions.append((k,info[k],issue,strict,"weaker" if issue=="unresolved" else issue,src))
    require(len(decisions)==42,"row count")
    save(out,"calls","row finding issue strict readme source",decisions)
    names="testable replicate weaker contradict unresolved percent verdict".split()
    tally=[]
    def totals(label,calls,expected,source,deciding=False):
        got=summarize(calls)
        tally.append([label,*got])
        if expected:
            for name,old,new in zip(names,expected,got):
                if old is None: continue
                check(label+"."+name,old,new,source,deciding,unit=1 if name=="percent" else None)
    totals("issue",[x[2] for x in decisions],[42,38,3,0,1,90,"stands"],source_f,True)
    totals("readme",[x[4] for x in decisions],None,"results/t646/README.md:47")
    for level,ln in [("row",55),("finding",56),("item",57)]:
        bucket=defaultdict(list)
        for k,f,_,strict,*rest in decisions:
            key={"row":k,"finding":f,"item":re.match(r"\d+|L",k)[0]}[level]
            bucket[key].append(strict)
        flags=[max(g,key=["replicates","weaker","contradicts"].index) for g in bucket.values()]
        expected=[x.strip().rstrip("%") for x in table_lines[ln-1].strip("|").split("|")][1:]
        # The archived column counts excluded rows. It has no unresolved column.
        expected[4]=None
        totals("strict_"+level,flags,expected,f"results/t646/table.md:{ln}")
    save(out,"tally","convention "+" ".join(names),tally)
    for k,label,old in [("2a","A_z","40.0"),("2a","B_z","123.9"),("6a","peak",".054"),
                        ("6a","z","6.9"),("7b","A_R",".078"),("8a","excess",".138"),
                        ("8a","z","33.8"),("9a","z","6.90"),("11b","F",".217")]:
        value,x,y,method=records[k,label]
        check(f"F790.{k}.{label}",old,value,source_f,False,x,y,method)
    for k,ln,ids in [("7b",23,["A_R","B_R"]),("1b",24,LABELS["1b"].split()),
                     ("1f",25,["context","total"]),("9b",26,["z"])]:
        report=(ROOT/"results/t646/README.md").read_text().splitlines()
        for label,old in zip(ids,numbers(report[ln-1].split("|")[4])):
            value,x,y,method=records[k,label]
            check(f"README.{k}.{label}",old,value,f"results/t646/README.md:{ln}",False,x,y,method)
    check("7b.jack_se",".016",ending["jack_se"],"results/t646/README.md:45")
    check("7b.A_threshold",".062",ending["threshold"],"results/t646/README.md:45")
    check("7b.threshold_distance","1.0",jz,source_f)
    require(len(set(c[0] for c in checks))==len(checks),"duplicate check")
    save(out,"checks","name T646 recount tolerance deciding pass source SE_T646 SE_own method",checks)
    print("checks",len(checks),"deciding",sum(c[4] for c in checks))
    print("failed",[c[:6] for c in checks if not c[5]])
    print("refuted" if any(c[4] and not c[5] for c in checks) else "supported")


if __name__=="__main__":
    cli(run,verify)
