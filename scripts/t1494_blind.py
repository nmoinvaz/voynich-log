"""Provisional line-pair alignment and chance-match controls."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
from statistics import fmean, pstdev
from xml.etree import ElementTree


def glyphs(w):
    return tuple(re.findall(r"c[ktpf]h|[cs]h|[a-z]", w))


def lines(src):
    lang, prev = {}, None
    rows = []
    for line in src:
        h = re.match(r"<(f\w+)>\s+<!.*\$L=([AB])",line)
        if h:
            lang[h[1]] = h[2]
        m = re.match(r"<(f\w+)\.\d+\w*,(.)P\w?>\s*(.*)",line)
        if not m or m[1] not in lang:
            continue
        page, flag, text = m.groups()
        starts = flag=="@" or "<%>" in text or page!=prev
        prev = None if "<$>" in text else page
        if "<->" in text:
            prev = None
            continue
        raw = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",text)
        raw = re.sub(r"<[^>]*>|[{}]","",raw)
        ws = [glyphs(w) for w in re.split(r"[.,]",raw) if re.fullmatch("[a-z]+",w)]
        if ws:
            rows.append((lang[page],starts,ws))
        else:
            prev = None
    return rows


def latin(path):
    for _,element in ElementTree.iterparse(path):
        if element.tag=="seg":
            for w in re.findall(r"[^\W\d_]+","".join(element.itertext()).lower()):
                yield tuple(w)
        element.clear()


def pairs(book):
    return [(i-1,i,j) for i,(_,start,row) in enumerate(book) if i and not start
            for j in range(1,min(len(row),len(book[i-1][2])))]


def pour(book,source,mode,p):
    rng = random.Random(1494)
    text = [(lang,start,list(islice(source,len(ws)))) for lang,start,ws in book]
    for a,b,j in pairs(book):
        if mode and rng.random()<p:
            if mode==2 and rng.random()<.5:
                a,b = b,a
            text[b][2][j] = text[a][2][j][:1] + text[b][2][j][1:]
    return text


def one(a,b):
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b))==1
    if len(a)>len(b):
        a,b = b,a
    if len(b)!=len(a)+1:
        return False
    i = 0
    while i<len(a) and a[i]==b[i]:
        i+=1
    return a[i:]==b[i+1:]


def fit(book):
    words = Counter(w for _,_,ws in book for w in ws)
    initial,tail = Counter(), Counter()
    for w,n in words.items():
        initial[w[0]]+=n
        tail[w[1:]]+=n
    logp = {w:math.log((n+1)/(tail[w[1:]]+len(initial))) for w,n in words.items()}
    sums = Counter()
    for w,n in words.items():
        sums[w[0]] += n*logp[w]
    return {w:logp[w]-sums[w[0]]/initial[w[0]] for w in words}


def packed(a,b,t):
    same = a[0]==b[0]
    kind = 1 if a==b else 2 if one(a,b) else 3 if same else 0
    val = (1 << (16*kind)) if kind else 0
    if same:
        val += 1 + (round((20+t[b])*10**9)<<64) + (round((20+t[a])*10**9)<<120)
    return val


def unpack(x):
    n,e,o,g = [(x>>k)&65535 for k in (0,16,32,48)]
    low,up = [((x>>k)&((1<<56)-1))/(n*10**9)-20 for k in (64,120)]
    return n,low,up,e,o,g


def score(book,draws=1000):
    rng = random.Random(1494)
    model = fit(book)
    sums = [0]*(draws+1)
    prev = []
    count = 0
    for _,start,row in book:
        words = row[1:]
        choices = [list(range(len(words))) for _ in sums]
        for perm in choices[1:]:
            rng.shuffle(perm)
        if not start and prev and words:
            count += min(len(prev),len(words))
            grid = [[packed(a,b,model) for b in words] for a in prev]
            for k,(u,v) in enumerate(zip(last,choices)):
                sums[k] += sum(grid[i][j] for i,j in zip(u,v))
        prev,last = words,choices
    columns = zip(*(unpack(s) for s in sums))
    result = {"pairs":count}
    for key,vals in zip(("echo","lower","upper","exact","edit","first"),columns):
        obs,rest = vals[0],vals[1:]
        mu = fmean(rest)
        if key in ("lower","upper"):
            delta = mu-obs
        else:
            result[key+"_n"] = obs
            result[key+"_oe"] = obs/mu
            delta = obs-mu
        result[key] = delta
        result[key+"_z"] = delta/pstdev(rest)
    return result


def main(data,out):
    rows = []
    for tag in ("ZL3b","IT2a"):
        book = lines((data/"ivtff"/(tag+"-n.txt")).read_text().splitlines())
        for j,label in enumerate(("plain","perseveration","both")):
            row = score(pour(book,latin(data/"bible/Latin.xml"),j,.0191))
            rows.append(dict(reading=tag,text=label,**row))
            print(tag,label,row["lower_z"],row["upper_z"],flush=True)
        for label in ("A+B","A","B"):
            row = score([r for r in book if r[0] in label])
            rows.append(dict(reading=tag,text=label,**row))
            print(tag,label,row["pairs"],row["echo_n"],row["lower_z"],row["upper_z"],flush=True)
    with (out/"blind.csv").open("w",newline="") as file:
        w = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def toy(mutate):
    book = lines(["<f1r> <! $L=A>", "<f1r.1,@P0> a.b.c", "<f1r.2,+P0> d.b.e",
                  "<f1r.3,+P0> b<->a","<f1r.4,+P0> x.y.z"])
    assert pairs(book)==[(0,1,1),(0,1,2)]
    assert one("ab","ac") and one("abc","ac") and not one("abc","a")
    assert unpack(packed("a","a",{"a":.25}))==(1,.25,.25,1,0,0)
    out = pour(book,iter(map(tuple,"abcdefghi")),1,1)
    assert out[1][2][1]==(("e",) if mutate else ("b",))


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        main(*map(Path,sys.argv[1:]))
