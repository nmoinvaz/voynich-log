"""Convert native GC loci in memory and keep separate line views."""
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, pstdev, stdev
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_blind import ROOT, cli, require, save

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
GLYPH = re.compile("c[ktpf]h|[cs]h|[a-z]")
MAP = ROOT / "results/t442/t442b_tables.json"
LANG = "AB"


def primary(t):
    return re.sub(r"\{([^}]*)\}",r"\1",re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",t))


def gap_set(dl):
    result=set()
    for name in ("ZL3b","IT2a"):
        for s in (dl/(name+"-n.txt")).read_text().splitlines():
            m=LOC.match(s)
            if m and m[4].startswith("P"):
                clean=re.sub(r"<!.*?>|<@[^>]*>", "",primary(m[5]))
                clean=re.sub("<[^>]*>","",re.sub("<[-~]>","|",clean))
                if re.search(r"\|[.,\s|]*[^.,\s|]",clean):
                    result.add((m[1],int(m[2])))
    return result


def render(s, mapping, gaps, inside=False):
    m=LOC.match(s)
    if not m:
        return s
    pieces=[]
    for part in re.split(r"(<[^>]*>|[.,])",m[5]):
        if part.startswith("<") or part in ".,": pieces.append(part)
        else:
            units=re.findall(r"@\d{3};|\S",primary(part))
            pieces.extend(mapping.get(x,"?") for x in units)
    text="".join(pieces)
    if m[4].startswith("P") and (m[1],int(m[2])) in gaps:
        a,sep,z=text.rpartition(".")
        text=a+"<->"+z if inside and a else text+"<->"
    return s[:m.start(5)]+text


def parse(lines):
    hdr, rows, counts = {}, [], Counter()
    for s in lines:
        head=re.match(r"<(f\d+[rv]\d?)>",s)
        if head:
            hdr[head[1]]=dict(re.findall(r"\$(\w)=(\w+)",s))
        m=LOC.match(s)
        if not m or not m[4].startswith("P") or m[3] in "/!" and m[3]: continue
        pg=m[1]
        lg=hdr.get(pg,{}).get("L")
        if lg not in ("A","B"): continue
        text=m[5]
        words, flags=[], []
        gap=False
        counts["paragraph_loci"]+=1
        counts["gap_flags"]+=int("<->" in text)
        clean=re.sub("<[^>]*>","",text.replace("<->",".|."))
        for x in re.split("[.,]",clean):
            if x=="|": gap=True
            elif re.fullmatch("[a-z]+",x):
                words.append(GLYPH.findall(x))
                flags.append(len(words)>1 and gap)
                gap=False
            elif x:
                counts["invalid"]+=1
        if words:
            rows.append((lg,pg,words,flags,m[3]=="@" or "<%>" in text,"<$>" in text))
            counts["lines"]+=1
            counts["words"]+=len(words)
            counts["internal"]+=any(flags)
    return hdr,rows,counts


def paragraphs(lines, hdr, lang):
    units=[]
    for lg,pg,words,gaps,start,end in lines:
        if lg!=lang: continue
        if start or not units or pg!=units[-1]["page"]:
            units.append(dict(page=pg,sec=hdr[pg].get("I"),lines=[]))
        units[-1]["lines"].append([tuple(w) for w in words])
    return units


def load(dl, inside=False):
    dl=dl.resolve()
    mapping=json.loads(MAP.read_text())["GC"]
    gaps=gap_set(dl)
    data=[render(s,mapping,gaps,inside) for s in (dl/"GC2a-n.txt").read_text().splitlines()]
    hdr,lines,counts=parse(data)
    pars={lg:paragraphs(lines,hdr,lg) for lg in LANG}
    return SimpleNamespace(text="\n".join(data)+"\n",hdr=hdr,L=lines,P=pars,counts=counts,
                           dl=dl,bib=dl.parent/"bible",groups={l:[v for v in lines if v[0]==l] for l in LANG})


def zerr(z,n):
    return math.sqrt((1+z*z/2)/n)


def se(values):
    return stdev(values)/math.sqrt(len(values))


def zval(obs,draws):
    return (obs-mean(draws))/pstdev(draws)


class Record:
    def __init__(self,out):
        self.out=out
        self.rows=[]

    def put(self,key,passed,values,errors=None,method="exact",detail=""):
        errors=errors or [0]*len(values)
        require(len(values)==len(errors),key)
        print(key,passed,*values,detail,flush=True)
        for i,(v,s) in enumerate(zip(values,errors),1):
            self.rows.append([key,i,v,s,method if s else "exact",int(passed),detail])

    def finish(self,name):
        save(self.out,name,"row index value se method met detail",self.rows)


def verify(mutate):
    item="<f1r.2,@P0> <%>[c:d].@253;,x"
    args=(item,{"c":"e","@253;":"a"},{("f1r",2)})
    require(render(*args).endswith("<%>e.a,?<->"),"GC units")
    require(render(*args,True).endswith("<%>e<->a,?"),"internal gap")
    _,lines,_=parse(["<f1r> $L=A",render(*args,True)])
    require(lines[0][3]==[False,not mutate],"gap flags")


def run(dl,out):
    out.mkdir(parents=True,exist_ok=True)
    vals=[]
    for inside in (False,True):
        d=load(dl,inside)
        vals.append((int(inside),hashlib.sha256(d.text.encode()).hexdigest(),*d.counts.values()))
        print(inside,d.counts)
    save(out,"adapter","inside sha256 "+" ".join(d.counts.keys()),vals)


if __name__=="__main__":
    cli(run,verify)

# Legacy statistical helpers read four path arguments at import time.
if __name__ != "__main__":
    saved = sys.argv
    try:
        sys.argv = [saved[0]] + ["."]*4
        import mx
    finally:
        sys.argv = saved
