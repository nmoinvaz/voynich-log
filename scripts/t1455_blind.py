"""Blind paired-leaf comparison and Latin layout controls."""
import csv
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

GLYPH = re.compile("c[tfpk]h|ch|sh|[a-z]")
ARMS = (("page","A",.08), ("later","B",.10))


def require(ok, msg):
    if not ok:
        raise SystemExit(msg)


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def headers(rows):
    result = {}
    for raw in rows:
        page = re.match(r"<(f\d+[rv]\d?)>",raw)
        if page:
            result[page[1]] = dict(re.findall(r"\$(\w)=(\w+)",raw))
    return result


def layout(raw, meta):
    pages = {}
    for line in raw:
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)",line)
        if not m or meta.get(m[1],{}).get("L") not in ("A","B"):
            continue
        text = re.sub(r"\[([^\]]*)\]",lambda x:x[1].partition(":")[0],m[3])
        text = re.sub(r"<[^>]*>|[{}]","",text.replace("<->","."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]",text)
                 if re.fullmatch("[a-z]+",w)]
        if words:
            paras = pages.setdefault(m[1],[])
            if not paras or m[2]=="@" or "<%>" in m[3]:
                paras.append([])
            paras[-1].append(words)
    return pages


def eligible(kind, index, para):
    return len(para)>=2 and (index==0 if kind=="page" else index>0)


def share(line):
    return sum("p" in g or "f" in g for word in line for g in word)/sum(map(len,line))


def collect(pages, meta, kind, lang):
    sides = defaultdict(list)
    halves = defaultdict(list)
    for page, paras in pages.items():
        if meta[page]["L"]!=lang:
            continue
        leaf, side = re.match(r"f(\d+)([rv])",page).groups()
        key = meta[page].get("F","?")
        for i, para in enumerate(paras):
            if eligible(kind,i,para):
                x = share(para[0])
                sides[leaf,side].append(x)
                if key in "abcdefuvwxyz":
                    halves["outer" if key in "abcdef" else "inner",side].append(x)
    paired = [(leaf, mean(values), mean(sides[leaf,"v"])) for (leaf,side),values in sides.items()
              if side=="r" and (leaf,"v") in sides]
    return paired, halves


def pour(pages, latin, kind, q, rng):
    start = rng.randrange(len(latin))
    negative, positive = {}, {}
    for page, paras in pages.items():
        negative[page], positive[page] = [], []
        for i, para in enumerate(paras):
            new = []
            for line in para:
                new.append([latin[(start+j)%len(latin)] for j in range(len(line))])
                start += len(line)
            negative[page].append(new)
            altered = new[:]
            if "r" in page and eligible(kind,i,para):
                altered[0] = ["p"+w[1:] if rng.random()<q else w for w in new[0]]
            positive[page].append(altered)
    return negative, positive


def flip(diff, rng, n):
    obs = sum(diff)
    hits = sum(sum(x if rng.getrandbits(1) else -x for x in diff)>=obs for _ in range(n))
    return (hits+1)/(n+1)


def interval(diff, rng, n):
    boot = sorted(sum(rng.choices(diff,k=len(diff)))/len(diff) for _ in range(n))
    return [boot[math.ceil(n*f)-1] for f in (.025,.975)]


def controls(pages, meta, latin):
    rng = random.Random(1455)
    output = []
    for kind,lang,q in ARMS:
        neg, pos, delta, base = [], [], [], []
        for _ in range(20):
            arms = pour(pages,latin,kind,q,rng)
            pairs = [collect(arm,meta,kind,lang)[0] for arm in arms]
            plain, plant = [[a-b for _,a,b in values] for values in pairs]
            neg.append(flip(plain,rng,10000))
            pos.append(flip(plant,rng,10000))
            base.append(mean(plain))
            delta.append(mean(plant)-mean(plain))
        alarms = sum(p<=.05 for p in neg)
        hits = sum(p<=.05 for p in pos)
        output.append(dict(kind=kind,leaves=len(plain),false=alarms,detected=hits,
                           negative=mean(base),added=mean(delta),passed=int(alarms<=3 and hits>=10)))
    return output


def run(data,out,phase):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    meta = headers(raw)
    zl = layout(raw,meta)
    if phase=="controls":
        text = (data.parent/"bible"/"Latin.xml").read_text()
        latin = re.findall("[a-z]+"," ".join(re.findall(r"<seg\b[^>]*>(.*?)</seg>",text,re.S)).lower())
        write(out/"controls.csv",controls(zl,meta,latin))
        return
    require(phase=="measure" and (out/"controls.csv").exists(),"controls first")
    it = layout((data/"IT2a-n.txt").read_text().splitlines(),meta)
    rng = random.Random(1455)
    result, halves = [], []
    for kind,_,_ in ARMS:
        for label,pages in (("ZL",zl),("IT2a",it)):
            for lang in "AB":
                pairs, groups = collect(pages,meta,kind,lang)
                d = [r-v for _,r,v in pairs]
                lo,hi = interval(d,rng,5000)
                result.append(dict(kind=kind,text=label,lang=lang,leaves=len(pairs),
                                   recto=mean(r for _,r,_ in pairs),verso=mean(v for _,_,v in pairs),
                                   difference=mean(d),lo=lo,hi=hi,p=flip(d,rng,10000)))
                if kind=="page":
                    for (half,side), values in groups.items():
                        halves.append(dict(text=label,lang=lang,half=half,side=side,n=len(values),
                                           share=mean(values)))
    write(out/"summary.csv",result)
    write(out/"halves.csv",halves)


def test(mutate):
    raw = ["<f1r> $L=A $F=a","<f1r.1,@P0> cph.abc","<f1r.2,+P0> o",
           "<f1r.3,+P0> <%>f.a","<f1r.4,+P0> y","<f1v> $L=A $F=a",
           "<f1v.1,@P0> a.b","<f1v.2,+P0> d","<f1v.3,@P0> f",
           "<f2v> $L=A $F=z","<f2v.1,@P0> p","<f2v.2,+P0> y"]
    meta = headers(raw)
    pages = layout(raw,meta)
    pairs, halves = collect(pages,meta,"page","A")
    require(pairs==[("1",.5 if mutate else .25,0)],"page head")
    require(halves["inner","v"]==[1],"unpaired")
    require(not collect(pages,meta,"later","A")[0],"short later paragraph")
    a,b = pour(pages,["abc"],"page",1,random.Random(1))
    require(b["f1r"][0][0]==["pbc","pbc"] and a["f1v"]==b["f1v"],"plant")
    require(flip([0,0],random.Random(1),10)==1,"ties")
    require(interval([.25],random.Random(1),10)==[.25,.25],"resample")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
