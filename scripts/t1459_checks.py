"""Compare individual report entries under the frozen tolerances."""
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1459_blind import require, write
from t1459_strokes import NOBS, NPOWER, NEXTRA, NSIM, NCAL, MIN_HALF, POWER_BAR, Z_BAR

ROOT = Path(__file__).resolve().parents[1]/"results"


def report(which):
    return [""]+(ROOT/which/(which+".md")).read_text().replace(chr(96),"").splitlines()


def fields(line):
    return [s.strip() for s in line.strip("|").split("|")]


def load(out,name):
    with (out/(name+".csv")).open() as f:
        return [r for r in csv.DictReader(f) if r["braces"]=="keep"]


def prop(p,q,n):
    if p in (0,1,1/(n+1)) or q in (0,1,1/(n+1)):
        q = (round(p*n)+round(q*n)+1)/(2*n+2)
    return math.sqrt(q*(1-q)/n)


class Checks:
    def __init__(self):
        self.rows = []

    def add(self,name,target,value,dec=True,n=0,se=None,rate=None):
        target = str(target)
        tol = 0
        ok = target==str(value)
        if re.fullmatch(r"[+-]?\d*\.\d+",target):
            tol = .5*10**(-len(target.split(".")[1]))
            p,q = float(target),float(value)
            if n:
                if se is None:
                    se = prop(*(rate or (p,q)),n)
                tol += 4*math.hypot(se,se)
            ok = abs(p-q)<=tol+1e-14
        self.rows.append(dict(name=name,target=target,recount=value,tolerance=tol,
                              deciding=int(dec),draws=n or "",se=se if n else "",**{"pass":int(ok)}))


def closers(out,add):
    b = report("t421b")
    s, = load(out,"summary")
    power = {(r["plant"],int(r["n"])):r for r in load(out,"power")}
    fit = {r["glyph"]:r for r in load(out,"fits")}
    for key,t in zip(("minimum","candidates","n","A","B"),(200,"l m n o r s y",15,13,2)):
        add("b3."+key,t,s[key])
    for j,n in enumerate((15,30,60,120)):
        add("b7.n"+str(n),n,power["n",n]["n"])
        add("b3.draws."+str(n),200,power["n",n]["draws"])
        for i in (9,10,11):
            label,*cells = fields(b[i])
            row = power[label,n]
            add(f"b{i}.{label}.{n}",cells[j],row["power"],True,int(row["draws"]))
    add("b13.gate","pass",s["gate"])
    for rank,(g,t) in enumerate(zip("ynlr",("-5.80","-5.92","-6.07","-6.08")),1):
        add("b15.rank."+g,rank,fit[g]["rank"])
        add("b15.ll."+g,t,fit[g]["ll"])
    add("b15.winner","y",s["winner"])
    add("b15.support",".65",s["support"],True,int(s["draws"]))
    add("b26.call","undecided",s["call"])
    ends = {(r["text"],r["glyph"]):r for r in load(out,"endings")}
    for i in (21,22):
        text,num,lst = fields(b[i])
        add(f"b{i}.total",num,ends[text,"y"]["total"],False)
        for g,p,count in re.findall(r"(\w+) (\S+) \((\d+)\)",lst):
            add(f"b{i}.{g}.count",count,ends[text,g]["count"],False)
            add(f"b{i}.{g}.share",p,ends[text,g]["share"],False)
    tokens = sorted(r["word"] for r in load(out,"tokens"))
    for j,t in enumerate(b[24].split(": ")[1].rstrip(".").split(", "),1):
        add(f"b24.token.{j}",t,tokens[j-1],False)
    for prefix in ("b30","F471"):
        add(prefix+".call","undecided",s["call"])
        add(prefix+".n",15,s["n"])
        for g,t in (("n",".99"),("y",".82"),("other",".87")):
            if g!="other" or prefix=="b30":
                add(prefix+".power."+g,t,power[g,15]["power"],True,200)
        for g,t in (("y","-5.80"),("n","-5.92")):
            add(prefix+".ll."+g,t,fit[g]["ll"])
        add(prefix+".support",".65",s["support"],True,1000)
    add("F471.gate","pass",s["gate"])
    aligned = load(out,"alignment")
    it = Counter(r["word"] for r in aligned)
    zl = Counter(tokens)
    same = sum(min(it[w],zl[w[:-1]+"b"]) for w in it)
    for prefix in ("b32","F471"):
        add(prefix+".aligned",8,sum(bool(r["paired"]) for r in aligned),False)
        add(prefix+".eb",7,sum(r["paired"].endswith("eb") for r in aligned),False)
        add(prefix+".same_forms","all","all" if same==len(aligned) else f"{same}/{len(aligned)}",False)
        for a,bword in re.findall(r"([a-z]+en)/([a-z]+eb)",b[32]):
            if prefix=="F471" and a not in ("cheen","qokeeen"):
                continue
            k = 3 if a=="cheen" and prefix=="b32" else 1
            add(prefix+"."+a,k,min(it[a],k),False)
            add(prefix+"."+bword,k,min(zl[bword],k),False)
    add("b32.cheen.count",3,it["cheen"],False)
    add("b32.cheeb.count",3,zl["cheeb"],False)
    add("b32.IT.b",0,ends["IT","b"]["all_positions"],False)
    for text,n in (("IT",14),("ZL",3)):
        add("b32."+text+".en",n,ends[text,"n"]["count"],False)
    for g,t in zip("yosdb",(".79",".08",".06",".04",".003")):
        add("b32.share."+g,t,ends["ZL",g]["share"],False)


def strokes(out,add):
    c = report("t421c")
    grid = {(r["text"],float(r["share"])):r for r in load(out,"grid")}
    controls = {(r["text"],r["lang"],r["arm"]):r for r in load(out,"controls")}
    metrics = {(r["text"],r["lang"]):r for r in load(out,"correlations")}

    def z(name,target,row,key,dec=False):
        add(name,target,row[key+"_z"],dec,NOBS,float(row[key+"_se"]))

    def calibration(name,text,s,plant,actual):
        r = grid[text,float(s)]
        add(name+".s",s,r["share"])
        add(name+".plant",plant,r["plant"],True,NCAL,float(r["se"]))
        z(name+".full",actual,metrics[text,"B"],"full",True)

    add("c3.minimum",5,MIN_HALF)
    add("c3.null",2000,NOBS)
    add("c3.controls",50,NPOWER)
    for j in range(9,19):
        calibration(f"c{j}",*fields(c[j]))
    for j in range(24,28):
        text,lang,s,neg,pos,gate = fields(c[j])
        for arm in ("original","fixed"):
            r = controls[text,lang,arm]
            primary = arm=="original"
            prefix = f"c{j}" if primary else f"fixed{j}"
            add(prefix+".s",s,r["share"],primary)
            for key,t in (("neg",neg),("pos",pos)):
                p,mu = t.strip(")").split(" (")
                add(prefix+"."+key,p,r[key],primary,NPOWER)
                add(prefix+"."+key+"_mean",mu,r[key+"_mean"],primary,NPOWER,float(r[key+"_se"]))
            add(prefix+".gate",gate,r["gate"],primary)
    for j in range(33,37):
        text,lang,pages,x,xz,*other = fields(c[j])
        r = metrics[text,lang]
        add(f"c{j}.pages",pages,r["x_pages"])
        add(f"c{j}.x",x,r["x"],j==33)
        z(f"c{j}.x_z",xz,r,"x",j==33)
        for key,pair in zip(("full","e","i","within"),other):
            coef,t = pair.strip(")").split(" (")
            add(f"c{j}."+key,coef,r[key],False)
            z(f"c{j}."+key+"_z",t,r,key,key=="full" and lang=="B")
    for lang in "BA":
        calls = []
        for text in ("ZL","IT"):
            gate = controls[text,lang,"original"]["gate"]
            add("c38."+text+lang,"pass" if text+lang=="ZLB" else "FAIL",gate)
            xz = float(metrics[text,lang]["x_z"])
            calls.append("control-failed" if gate=="FAIL" else "held" if xz>=2 else
                         "not held" if xz<.5 else "undecided")
        call = ("control-failed" if "control-failed" in calls else
                calls[0] if calls[0]==calls[1] else "undecided")
        for prefix in ("c38","c42","F472"):
            add(prefix+"."+lang+".call","control-failed",call)
    add("c42.bar",".80",POWER_BAR)
    add("c42.recheck",200,NEXTRA,False)
    add("c44.z_bar",2,Z_BAR,False)
    add("c2.1.draws",200,NEXTRA,False)
    add("c2.10.bar",".80",POWER_BAR,False)
    add("c2.3.draws",200,NEXTRA,False)
    add("c2.3.null",300,NSIM,False)
    for j,text in enumerate(("ZL","IT")):
        ctl = controls[text,"B","original"]
        a = controls[text,"A","original"]
        extra = controls[text,"B","recheck"]
        m = metrics[text,"B"]
        ma = metrics[text,"A"]
        prefix = "c42."+text
        add(prefix+".selected",".15",ctl["share"])
        add(prefix+".percent",".15",ctl["share"])
        calibration(prefix,text,".15",("3.08","3.05")[j],("2.99","2.90")[j])
        add(prefix+".pages",38,ma["x_pages"])
        add(prefix+".gate",("pass","FAIL")[j],ctl["gate"])
        for p in ("c42.","F472."):
            add(p+text+".A",(".46",".34")[j],a["pos"],True,NPOWER)
            if p=="c42." or j:
                add(p+text+".B",(".84",".78")[j],ctl["pos"],True,NPOWER)
        add("F472."+text+".negative",".98",ctl["neg"],True,NPOWER)
        add("F472."+text+".gate",("pass","FAIL")[j],ctl["gate"])
        for p in ("c44.","F472."):
            add(p+text+".x",(".19",".17")[j],m["x"],p=="c44." and not j)
            z(p+text+".x_z",("3.06","2.60")[j],m,"x",p=="c44." and not j)
            add(p+text+".within",".14",m["within"],False)
        if not j:
            add("c44.ZL.pages",66,m["x_pages"])
            add("c44.ZL.call","held","held" if float(m["x_z"])>=2 and ctl["gate"]=="pass" else "other")
        add("c44."+text+".plant",("2.90","2.74")[j],ctl["pos_mean"],False,
            NPOWER,float(ctl["pos_se"]))
        z("c44."+text+".within_z",("2.57","2.64")[j],m,"within")
        for key,coef,t in (("i",".58","3.7"),("e",(".48",".53")[j],("1.5","2.0")[j])):
            add("c44."+text+"."+key,coef,m[key],False)
            z("c44."+text+"."+key+"_z",t,m,key)
        add("c46."+text+".x",(".33",".22")[j],ma["x"],False)
        z("c46."+text+".x_z",("1.46",".65")[j],ma,"x")
        add("c2."+text+".gate",("pass","FAIL")[j],extra["gate"],False)
        add("c2."+text+".log_pos",(".845",".74")[j],extra["pos"],False,NEXTRA)
        add("c2."+text+".log_neg",(".975",".95")[j],extra["neg"],False,NEXTRA)
        add("c2."+text+".s",".15",extra["share"],False)
        add("c2."+text+".mean",("2.87","2.71")[j],extra["pos_mean"],False,
            NEXTRA,float(extra["pos_se"]))
        for key,levels in (("neg",(".97 .95 1.00",".95 .92 .98")),
                           ("pos",(".84 .79 .90",".74 .68 .80"))):
            rate = ((.975,.95) if key=="neg" else (.845,.74))[j]
            for suffix,t in zip(("","_lo","_hi"),levels[j].split()):
                labels = ["c2.table"]
                if key=="pos":
                    labels += ["c42.extra","c2.read"]
                    if j:
                        labels.append("F472.extra")
                for label in labels:
                    add(label+"."+text+"."+key+suffix,t,extra[key+suffix],False,NEXTRA,
                        rate=(rate,float(extra[key])))
    add("F472.bar",".80",POWER_BAR)
    add("F472.recheck",200,NEXTRA,False)


def test(mutate):
    c = Checks()
    c.add("first",".25",.255)
    c.add("second",".25",.256)
    c.add("third","FAIL","pass",False)
    c.add("fourth",".78",1,True,50)
    require([r["pass"] for r in c.rows]==[1,int(mutate),0,1],"comparison")
    require(math.isclose(prop(0,0,10),math.sqrt(21/4840)),"pooled")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        folder = Path(sys.argv[2])
        checks = Checks()
        closers(folder,checks.add)
        strokes(folder,checks.add)
        rows = checks.rows
        require(len(set(r["name"] for r in rows))==len(rows),"duplicate")
        write(folder/"precision.csv",[dict(name=r["name"],draws=r.pop("draws"),se=r.pop("se"))
                                      for r in rows])
        write(folder/"checks.csv",rows)
        print(Counter((r["deciding"],r["pass"]) for r in rows))
        print("refuted" if any(r["deciding"] and not r["pass"] for r in rows) else "supported")
