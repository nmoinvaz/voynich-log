"""Independent page inventory and provisional Latin trial."""
import csv
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from statistics import fmean

TEXTS = ("ZL3b","IT2a")
PAGE = re.compile(r"f(\d+)([rv])(\d*)")
GLYPHS = re.compile(r"c[tfkp]h|ch|sh|[a-z]")


def check(ok,why):
    if not ok:
        raise SystemExit(why)


def save(path,records):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def tokens(body,keep=True):
    text=re.sub(r"\[([^\]]*)\]",lambda m:m[1].split(":")[0],body)
    text=re.sub(r"<[^>]*>","",text.replace("<->",".").replace("<~>","."))
    text=re.sub(r"\{([^}]*)\}",r"\1" if keep else "",text)
    return [tuple(GLYPHS.findall(w)) for w in re.split(r"[.,]",text)
            if re.fullmatch("[a-z]+",w)]


def group(lines):
    pages={"A":{},"B":{}}
    langs={}
    last=None
    for raw in lines:
        h=re.match(r"<(f\d+[rv]\d*)>.*\$L=([AB])",raw)
        if h:
            langs[h[1]]=h[2]
        m=re.match(r"<((f\d+[rv]\d*)\.\d+),([@+*=~&]?)P\w?>\s*(.*)",raw)
        if not m or m[2] not in langs:
            continue
        loc,pg,sign,body=m.groups()
        words=tokens(body)
        if not words:
            continue
        paras=pages[langs[pg]].setdefault(pg,[])
        if pg!=last or not paras or sign=="@" or "<%>" in body:
            paras.append([])
        paras[-1].append((loc,len(words)))
        last=None if "<$>" in body else pg
    return pages


def heads(pages):
    return {pg:para[0] for pg,paras in pages.items()
            for para in [next((p for p in paras if len(p)>=2),None)] if para}


def sides(names):
    grouped=defaultdict(dict)
    for pg in sorted(names):
        folio,face,_=PAGE.fullmatch(pg).groups()
        grouped[folio].setdefault(face,pg)
    return [(d["r"],d["v"]) for d in grouped.values() if len(d)==2]


def inventory(text,layout,pages):
    first=heads(pages)
    pairs=sides(first)
    used={pg for pair in pairs for pg in pair}
    left=sorted(first.keys()-used)
    summary=dict(text=text,layout=layout,pages=len(pages),heads=len(first),used=len(used),
                 left=len(left),pairs=len(sides(left)),names=" ".join(left))
    rows=[dict(text=text,layout=layout,page=pg,head=first.get(pg,("",0))[0],
               used=int(pg in used),untouched=int(pg in left)) for pg in pages]
    return summary,rows


def latin(data):
    verses=ET.parse(data/"bible/Latin.xml").iter("seg")
    return re.findall("[a-z]+"," ".join(v.text or "" for v in verses).lower())


def simulate(pages,names,bank):
    rng=random.Random(1478)
    starts=heads(pages)
    rectos=[j for j,p in enumerate(names) if PAGE.fullmatch(p)[2]=="r"]
    trials=[]
    for turn in range(20):
        cursor=rng.randrange(len(bank))
        begin=cursor
        scores={}
        additions=[]
        for pg,paras in pages.items():
            for para in paras:
                for loc,n in para:
                    if pg in names and loc==starts[pg][0]:
                        line="".join(bank[(cursor+k)%len(bank)] for k in range(n))
                        rate=lambda s:sum(c in "pf" for c in s)/len(s)
                        value=rate(line)
                        if PAGE.fullmatch(pg)[2]=="r":
                            new=rate("p"+line[1:]) if rng.random()<.08 else value
                            additions.append(new-value)
                            value=new
                        scores[pg]=value
                    cursor+=n
        vals=[scores[p] for p in names]
        threshold=sum(vals[j] for j in rectos)
        hits=0
        for _ in range(10000):
            hits+=sum(rng.sample(vals,len(rectos)))>=threshold-1e-12
        p=(hits+1)/10001
        trials.append(dict(pour=turn+1,offset=begin,rectos=len(rectos),
                           gain=fmean(additions),p=p,detected=int(p<=.05)))
    return trials


def test(mutate):
    check(tokens("ch{e}.[sh:ch],p<->f<~>o")==[("ch","e"),("sh",),("p",),("f",),("o",)],"parse")
    lines=["<f4r> $L=B","<f4r.1,@P0> <%>a<$>","<f4r.2,@P0> <%>b.c","<f4r.3,+P0> d",
           "<f4v> $L=B","<f4v.1,+P0> a","<f4v.2,+P0> b"]
    pages=group(lines)["B"]
    check(heads(pages)["f4r"]==("f4r.2",2),"head")
    check(inventory("toy","B",pages)[0]["used"]==2,"pair")
    check(sides(["f4r2","f4v2","f4v1","f5r"])==[("f4r2","f4v2" if mutate else "f4v1")],"panel")


def run(data,out):
    summaries,details=[],[]
    for text in TEXTS:
        source=data/"ivtff"/(text+"-n.txt")
        groups=group(source.read_text().splitlines())
        for layout,pages in groups.items():
            summary,records=inventory(text,layout,pages)
            summaries.append(summary)
            details.extend(records)
            if text=="ZL3b" and layout=="B":
                b=pages,summary["names"].split()
    pours=simulate(*b,latin(data))
    print("Latin",sum(t["detected"] for t in pours),fmean(t["gain"] for t in pours))
    for r in summaries:
        print(r)
    save(out/"counts.csv",summaries)
    save(out/"heads.csv",details)
    save(out/"pours.csv",pours)


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
