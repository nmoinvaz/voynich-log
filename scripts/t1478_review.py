"""Audit panel membership and simulate the Latin control without scoring manuscript heads."""
import math
import random
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path
from statistics import mean, stdev
from xml.etree import ElementTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1478_blind import check, save, TEXTS

POURS, DRAWS, MIN_LINES, MIN_PAIRS = 20, 2000, 2, 5
RATE, ALPHA, BAR = .08, .05, 10
TRANS = str.maketrans({"æ":"ae","œ":"oe","ð":"d","þ":"th","ł":"l",
                       "ß":"ss","ø":"o","w":"uu","j":"i","k":"c"})


def latin(data):
    bank=[]
    for verse in ElementTree.parse(data/"bible/Latin.xml").iter("seg"):
        if re.fullmatch(r"b\.\w+\.\d+\.\d+",verse.get("id","")):
            for token in re.findall(r"[^\W\d_]+","".join(verse.itertext()).lower()):
                normalized=unicodedata.normalize("NFD",token).translate(TRANS)
                word="".join(c for c in normalized if c.isalpha())
                if word:
                    bank.append(word)
    return bank, sorted({w for w in bank if "f" in w or "p" in w})


def parse(lines,keep):
    languages={}
    offset=0
    for raw in lines:
        h=re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])",raw)
        if h:
            languages[h[1]]=h[2]
        m=re.match(r"<((f\d+[rv]\d?)\.\d+),([@+*=~&]?)P\w?>\s*(.*)",raw)
        if not m or m[2] not in languages:
            continue
        loc,pg,sign,body=m.groups()
        text=re.sub(r"\[([^\]]*)\]",lambda x:x[1].partition(":")[0],body)
        start=sign=="@" or "<%>" in text
        end="<$>" in text
        text=re.sub(r"<[^>]*>","",text.replace("<->","."))
        text=re.sub(r"\{([^}]*)\}",r"\1" if keep else "",text)
        width=sum(bool(re.fullmatch("[a-z]+",w)) for w in re.split("[.,]",text))
        if width:
            yield languages[pg],pg,loc,offset,width,start,end
            offset+=width


def panel(pg):
    number,side,slot=re.fullmatch(r"f(\d+)([rv])(\d?)",pg).groups()
    return int(number),side,int(slot or 0)


def pairs(names):
    first={}
    for pg in names:
        n,s,k=panel(pg)
        if (n,s) not in first or k<panel(first[n,s])[2]:
            first[n,s]=pg
    return [(first[n,"r"],first[n,"v"]) for n,s in first if s=="r" and (n,"v") in first]


def first_paragraphs(records,layout):
    bypage={}
    previous=None
    for lg,pg,loc,offset,width,start,end in records:
        if lg!=layout:
            continue
        chunks=bypage.setdefault(pg,[])
        if previous!=pg or start:
            chunks.append([])
        chunks[-1].append((loc,offset,width))
        previous=None if end else pg
    return {pg:chunks[0] for pg,chunks in bypage.items()}


def audit(records,layout,tag,listing):
    first=first_paragraphs(records,layout)
    heads={pg:p[0] for pg,p in first.items() if len(p)>=MIN_LINES}
    used_pairs=pairs(heads)
    used={pg for pair in used_pairs for pg in pair}
    used_folios={panel(pg)[0] for pg in used}
    left={pg:h for pg,h in heads.items() if pg not in used}
    new=[pg for pg in left if panel(pg)[0] not in used_folios]
    for pg,para in first.items():
        n,s,k=panel(pg)
        loc,offset,width=para[0]
        listing.append(dict(**tag,page=pg,folio=n,side=s,suffix=k,lines=len(para),
                            head=loc if pg in heads else "",offset=offset,words=width,
                            used=int(pg in used),untouched=int(pg in left),new_folio=int(pg in new)))
    info=dict(**tag,pages=len(first),heads=len(heads),leaves=len(used_pairs),used=len(used),
              left=len(left),pairs=len(pairs(left)),names=" ".join(sorted(left)),
              numbered=sum(bool(panel(pg)[2]) for pg in left),
              rectos=sum(panel(pg)[1]=="r" for pg in left),
              versos=sum(panel(pg)[1]=="v" for pg in left),
              new_heads=len(new),new_pairs=len(pairs(new)),new_names=" ".join(sorted(new)))
    return info,left


def share(words):
    text="".join(words)
    return (text.count("p")+text.count("f"))/len(text)


def test_labels(values,labels,seed,draws):
    @lru_cache(None)
    def delta(sides):
        left=[x for x,s in zip(values,sides) if s=="r"]
        right=[x for x,s in zip(values,sides) if s=="v"]
        return mean(left)-mean(right) if left and right else 0.
    initial=delta(tuple(labels))
    rng=random.Random(seed)
    ge=0
    for _ in range(draws):
        sides=list(labels)
        rng.shuffle(sides)
        ge+=delta(tuple(sides))>=initial
    return initial,ge,(ge+1)/(draws+1)


def trial(heads,bank,choices,k):
    check(len(pairs(heads))<MIN_PAIRS,"paired branch would require a different null")
    offset=k*(len(bank)//POURS)
    labels,baseline,planted=[],[],[]
    rng=random.Random(4180+k)
    substitutions=0
    for pg,(_,start,width) in heads.items():
        side=panel(pg)[1]
        labels.append(side)
        words=[bank[(offset+start+j)%len(bank)] for j in range(width)]
        baseline.append(share(words))
        if side=="r":
            for j in range(width):
                if rng.random()<RATE:
                    words[j]=rng.choice(choices)
                    substitutions+=1
        planted.append(share(words))
    before,_,p0=test_labels(baseline,labels,4223+k,DRAWS)
    after,ge,p=test_labels(planted,labels,4223+k,DRAWS)
    return dict(pour=k+1,offset=offset,changes=substitutions,baseline=before,p0=p0,
                planted=after,added=after-before,draws=DRAWS,ge=ge,p=p,hit=int(p<=ALPHA))


def tolerances(hits,n):
    a,b=3/20,hits/n
    if a in (0,1,1/21) or b in (0,1,1/(n+1)):
        a=b=(3+hits+1)/(20+n+2)
    return .5+4*20*math.sqrt(a*(1-a)/20+b*(1-b)/n)


def gate_matches(target,observed,n,bar):
    if (target>=bar)==(observed>=bar):
        return True
    return abs(observed-target)==1 and abs(observed-target)<=tolerances(observed,n)


def compare(counts,control):
    rows=[]
    def add(name,target,value,tol=0,deciding=True):
        ok=abs(target-value)<=tol if isinstance(target,(float,int)) else target==value
        rows.append(dict(name=name,target=target,recount=value,tolerance=tol,
                         deciding=int(deciding),**{"pass":int(ok)}))
    report=(Path(__file__).resolve().parents[1]/"results/t422c/t422c.md").read_text().splitlines()
    add("T418a.3.minimum",2,MIN_LINES)
    index={(r["text"],r["layout"]):r for r in counts}
    for line in range(5,9):
        text,lg,*nums,names=[s.strip() for s in report[line-1].strip("|").split("|")]
        row=index["ZL3b" if text=="ZL" else text,lg]
        prefix=f"T422c.{line}.{text}.{lg}."
        for key,t in zip(("pages","heads","used","left","pairs"),nums):
            add(prefix+key,int(t),row[key])
        for pg in names.split(", "):
            add(prefix+pg,1,int(pg in row["names"].split()))
        add(prefix+"exact_list",names.replace(",",""),row["names"])
        add(f"T418a.{line+9}.leaves",54 if lg=="A" else 36,row["leaves"],deciding=False)
        add(prefix+"physical_pairs",row["pairs"],row["new_pairs"],deciding=False)
    z=index["ZL3b","B"]
    hits,n=control["hits"],control["pours"]
    tol=tolerances(hits,n)
    add("T422c.10.heads",10,z["left"])
    add("T422c.10.pours",20,n)
    add("T422c.10.q",.08,RATE)
    add("T422c.10.mean",.0117,control["gain"],.00005)
    add("diagnostic.mean",.0117,control["gain"],
        .00005+4*control["se"]*math.sqrt(1+n/20),False)
    add("T422c.10.alpha",.05,ALPHA)
    add("T422c.10.hits",3,20*hits/n,tol)
    add("T422c.10.denominator",20,n)
    add("T422c.10.bar",10,BAR)
    add("source.23.draws",2000,DRAWS,deciding=False)
    add("T422c.12.gate","failed",control["gate"])
    rows[-1]["pass"]=int(gate_matches(3,hits,n,BAR))
    add("T422c.12.computation","skipped",control["decision"])
    add("T422c.12.call","undecided",control["call"])
    for text in TEXTS:
        row=index[text,"B"]
        for key,t in (("heads",82),("used",72),("left",10),("pairs",1)):
            add("F480."+text+"."+key,t,row[key])
        add("F480."+text+".mostly_panels",1,int(row["numbered"]*2>row["left"]))
    for source in ("F480.text","F480.evidence"):
        add(source+".hits",3,20*hits/n,tol)
        add(source+".pours",20,n)
        add(source+".bar",10,BAR)
    add("F480.evidence.heads",10,z["left"])
    add("F480.control","failed",control["gate"])
    rows[-1]["pass"]=int(gate_matches(3,hits,n,BAR))
    add("F480.computation","skipped",control["decision"])
    add("F480.status","undecided",control["call"])
    return rows


def run(data,out):
    bank,choices=latin(data)
    summaries,listing,draws,controls=[],[],[],[]
    for mode in ("keep","delete"):
        for text in TEXTS:
            lines=(data/"ivtff"/(text+"-n.txt")).read_text().splitlines()
            records=list(parse(lines,mode=="keep"))
            for layout in "AB":
                tag=dict(braces=mode,text=text,layout=layout)
                row,left=audit(records,layout,tag,listing)
                summaries.append(row)
                if text=="ZL3b" and layout=="B":
                    sample=left
        tests=[trial(sample,bank,choices,k) for k in range(POURS)]
        hits=sum(r["hit"] for r in tests)
        added=[r["added"] for r in tests]
        failed=hits<BAR
        control=dict(braces=mode,words=len(bank),types_pf=len(choices),pours=len(tests),
                     hits=hits,gain=mean(added),se=stdev(added)/math.sqrt(len(tests)),
                     gate="failed" if failed else "passed",
                     decision="skipped" if failed else "eligible",
                     call="undecided" if failed else "requires test")
        print(control,flush=True)
        controls.append(control)
        draws.extend(dict(braces=mode,**r) for r in tests)
    checks=compare([r for r in summaries if r["braces"]=="keep"],controls[0])
    for name,rows in (("counts",summaries),("heads",listing),("controls",controls),
                      ("pours",draws),("checks",checks)):
        save(out/(name+".csv"),rows)
    failed=[r["name"] for r in checks if r["deciding"] and not r["pass"]]
    print(len(checks),"checks","refuted" if failed else "supported",failed)


def test(mutate):
    raw=["<f1r> $L=B","<f1r.1,@P0> a<~>b<$>","<f1r.2,@P0> a<->b","<f1r.3,+P0> {a}.b"]
    rows=list(parse(raw,True))
    check([r[4] for r in rows]==[1,2,2],"gap")
    check(not audit(rows,"B",{},[])[1],"first paragraph only")
    check(list(parse(raw,False))[-1][4]==1,"brace")
    sample=["f9r2","f9v2","f9r1","f9v1"]
    check(pairs(sample)==[("f9r1","f9v2" if mutate else "f9v1")],"lowest panel")
    check(test_labels([.1]*4,"rrvv",3,20)==(0,20,1),"ties")
    check(math.isclose(share(["pf","aa"]),.5),"Latin share")
    check(tolerances(0,20)>0,"boundary")
    check(gate_matches(9,10,20,10) and not gate_matches(3,10,20,10),"gate")
    double=[("B",p,p+".1",0,2,True,False) for p in sample]
    both=[line for first in double for line in (first,(*first[:5],False,True))]
    info,_=audit(both,"B",{},[])
    check(info["pairs"]==1 and info["new_pairs"]==0,"panel versus leaf")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
