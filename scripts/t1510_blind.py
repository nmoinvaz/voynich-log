"""Independent page builder, variance tests and blind decision checks."""
import csv
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import pvariance

N = 20000
READINGS = ("ZL3b","IT2a")


def save(path,table):
    with path.open("w",newline="") as file:
        writer = csv.writer(file,lineterminator="\n")
        writer.writerows(table)


def read(lines):
    sections,pages = {},defaultdict(list)
    for raw in lines:
        h = re.match(r"<(f\w+)>\s+<!([^>]*)>",raw)
        if h:
            fields = dict(re.findall(r"\$(\w)=([^\s>]+)",h[2]))
            sections[h[1]] = fields.get("I"),fields.get("L")
        m = re.match(r"<(f\w+)\.\d+\w*,[@+*=&~/!]?P\w*>\s*(.*)",raw)
        if m:
            text = re.sub(r"<![^>]*>","",m[2])
            first = "<%>" in text
            text = re.sub(r"<[^>]*>","",re.sub(r"<[~-]>",".",text))
            text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",text)
            text = re.sub("[{}']","",text)
            pages[m[1]].append((first,[s for s in re.split("[.,]",text.strip()) if s]))
    return sections,pages


def macer(path):
    pages = defaultdict(list)
    with path.open(encoding="utf-8-sig") as file:
        for row in csv.DictReader(file,delimiter="\t"):
            lines = pages[row["notice"]]
            s = row["texte_edite"].casefold().replace("j","i").replace("v","u")
            lines.append((not lines,re.findall("[a-z]+",s)))
    return pages


def units(pages):
    return {p:[(i/len(lines),w) for i,(start,row) in enumerate(lines,1) if not start for w in row]
            for p,lines in pages.items() if len(lines)>=6}


def sets(data,tag):
    meta,pages = read((data/"ivtff"/(tag+"-n.txt")).read_text().splitlines())
    book = units(pages)
    herbal = [p for p in book if meta[p]==("H","A")]
    others = [p for p in book if meta[p][1]=="A" and p not in herbal]
    return book,herbal,others,(len(pages),sum(map(len,pages.values())))


def adjust(p):
    ordered = sorted(p,key=p.get)
    current = 1
    q = {}
    for i in range(len(ordered),0,-1):
        w = ordered[i-1]
        current = min(current,p[w]*len(p)/i)
        q[w] = current
    return q


def profile(pages):
    counts = Counter()
    heights = defaultdict(list)
    for page in pages:
        counts.update({w for y,w in page if "?" not in w})
        for y,w in page:
            heights[w].append(y)
    return {w:(counts[w],len(heights[w]),pvariance(heights[w]))
            for w in sorted(counts) if counts[w]*5>=len(pages)}


def plant(pages,key):
    rng = random.Random(key)
    chosen = rng.sample(range(len(pages)),round(.3*len(pages)))
    height = rng.uniform(.2,.9)
    result = list(pages)
    for i in chosen:
        page = pages[i].copy()
        h = min((y for y,_ in page),key=lambda y:abs(y-height))
        j = rng.choice([j for j,(y,_) in enumerate(page) if y==h])
        page[j] = (h,"PLANT")
        result[i] = page
    return result


def test(pages,key,only=None,draws=N):
    observed = profile(pages)
    words = [only] if only else list(observed)
    ids = {w:i for i,w in enumerate(words)}
    rng = random.Random(key+":perm")
    layout = []
    for page in pages:
        eligible = [ids[w] for y,w in page if w in ids]
        if eligible:
            layout.append((eligible,[(y,y*y) for y,w in page]))
    sizes = [observed[w][1] for w in words]
    limits = [(observed[w][2]+1e-12)*n*n for w,n in zip(words,sizes)]
    hits = [0]*len(words)
    for _ in range(draws):
        sums = [0.]*len(words)
        squares = sums.copy()
        for ix,pool in layout:
            for i,(x,xx) in zip(ix,rng.sample(pool,len(ix))):
                sums[i]+=x
                squares[i]+=xx
        for i,n in enumerate(sizes):
            hits[i] += n*squares[i]-sums[i]*sums[i]<=limits[i]
    rates = {w:(x+1)/(draws+1) for w,x in zip(words,hits)}
    q = adjust(rates) if not only else {only:min(1,rates[only]*len(observed))}
    return [(w,*observed[w],h,rates[w],q[w],len(observed)) for w,h in zip(words,hits)]


HEADER = ("type","pages","tokens","spread","hits","p","bh_or_bound","family")


def controls(data,latin,out):
    report = [("reading","found","total","pass")]
    for tag in READINGS:
        book,herbal,_,_ = sets(data,tag)
        pages = [book[p] for p in herbal]
        rows = []
        for i in range(20):
            key = f"1282:{tag}:plant:{i}"
            start = time.monotonic()
            row = test(plant(pages,key),key,"PLANT")[0]
            if i==0:
                print(tag,"first plant seconds",time.monotonic()-start,row,flush=True)
            rows.append((i,*row))
        found = sum(r[-2]<.01 for r in rows)
        save(out/(tag+"_plants.csv"),[("index",*HEADER),*rows])
        report.append((tag,found,20,int(found>=16)))
        print(tag,found,flush=True)
    pages = list(units(macer(latin)).values())
    rows = test(pages,"1282:latin:macer")
    save(out/"macer.csv",[HEADER,*rows])
    found = [r[0] for r in rows if r[-2]<.01]
    print("Macer",len(pages),len(rows),found,flush=True)
    report.append(("Macer",len(found),len(rows),int(bool(found))))
    save(out/"controls.csv",report)


def score(data,out,tag):
    with (out/"controls.csv").open() as file:
        assert [r["pass"] for r in csv.DictReader(file)]==["1"]*3
    book,herbal,other,counts = sets(data,tag)
    pages = [book[p] for p in herbal]
    rows = test(pages,"1282:"+tag+":herbal")
    save(out/(tag+"_herbal.csv"),[HEADER,*rows])
    n = sum(r[-2]<.01 for r in rows)
    print(tag,counts,len(pages),len(other),len(rows),n,sorted(rows,key=lambda r:r[-3])[:2],flush=True)
    draws = [("draw","unique","family","strict_win")]
    for i in range(200):
        key = f"1282:{tag}:draw:{i}"
        picked = random.Random(key).choices(other,k=len(herbal))
        copies = [book[p] for p in picked]
        # A count of zero cannot strictly exceed any nonnegative count.
        win = n>0 and n>sum(r[-2]<.01 for r in test(copies,key))
        draws.append((i,len(set(picked)),len(profile(copies)),int(win)))
    save(out/(tag+"_draws.csv"),draws)
    save(out/(tag+"_counts.csv"),[("pages","lines","herbal","other","types","passing","wins"),
                                  (*counts,len(herbal),len(other),len(rows),n,sum(r[-1] for r in draws[1:]))])


def toy(mutate):
    meta,pages = read(["<f1r> <! $I=H $L=A>", "<f1r.1,@P0> <%>ab.c",
                       "<f1r.2,+P0> x<->a{b},[y:z].q?"]+["<f1r.3,+P0> y"]*4)
    page = units(pages)["f1r"]
    assert page[0]==(2/6,"x") and "q?" not in profile([page])
    assert math.isclose(adjust({"a":.01,"b":.012,"c":.4})["a"],.03 if mutate else .018)
    assert test([[(.5,"x"),(.5,"x")]],"toy",draws=20)[0][4]==20


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        data,latin,out = map(Path,sys.argv[1:4])
        out.mkdir(exist_ok=True)
        if sys.argv[4]=="controls":
            controls(data,latin,out)
        else:
            score(data,out,sys.argv[4])
