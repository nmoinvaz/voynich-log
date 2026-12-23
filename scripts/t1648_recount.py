"""Count paragraph twins and fit the two position effects from paragraph sums."""
import csv
import hashlib
import json
import math
import random
import re
import statistics as stats
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

FAMILIES = ("ch/sh","o/qo","t/k")
DIGEST = dict(GC2a="b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
              IT2a="7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
              GC="688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f")
N = 1000
REVIEW = '--review' in sys.argv


def store(path,rows):
    with path.open("w",newline="",encoding="utf8") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def source(path,key):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==DIGEST[key]
    return raw.decode("utf8")


def words(raw,table):
    if REVIEW:
        raw = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",raw)
        raw = re.sub(r"<![^>]*>|<@[^>]*>","",raw)
        raw = re.sub(r"\{([^}]*)\}",r"\1",raw)
        raw = re.sub(r"<[~-]>",".",raw)
        raw = re.sub(r"<[^>]*>|\s","",raw)
        out = []
        for token in filter(bool,re.split("[.,]",raw)):
            chunks = re.findall(r"@\d{3};|.",token)
            w = "".join(table.get(x,"?") for x in chunks) if table else token
            w = w.replace("'","")
            # Carry native exclusion through rendering with a zero-width marker.
            out.append(("\0" if "!" in token or "?" in token else "")+w)
        return out
    raw = re.sub(r"<![^>]*>","",raw)
    raw = re.sub(r"<[~-]>",".",raw)
    raw = re.sub(r"<[^>]*>","",raw)
    raw = re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",raw)
    raw = re.sub(r"[{}'\s]","",raw)
    return [w.translate(table) for w in re.split("[.,]",raw) if w]


def width(w):
    if REVIEW:
        return len(re.findall(r"@\d{3};|c[tkpf]h|[cs]h|.",w.lstrip("\0")))
    return len(re.findall("c[tkpf]h|[cs]h|.",w))


def middle(row):
    loc,ws = row
    keep = [j for j,w in enumerate(ws) if "?" not in w and "!" not in w and not w.startswith("\0")]
    return keep[1:-1] if loc in ("@","+") and len(keep)>=4 else []


def load(data,key):
    table = {}
    if key=="GC2a":
        text = source(Path("results/t442/t442b_tables.json"),"GC")
        mapping = json.loads(text)["GC"]
        table = mapping if REVIEW else str.maketrans(mapping)
    raw = source(data/"ivtff"/(key+"-n.txt"),key)
    paras,block = [],None
    lang = "-"
    lines = tokens = complete = 0
    for line in raw.splitlines():
        if re.match(r"^<f\w+>",line):
            m = re.search(r"\$L=(\w)",line)
            lang = m[1] if m else "-"
            block = None
        pattern = r"^<f\w+\.\d+,([@+*=~&/!]?)P\w?>(.*)" if REVIEW else r"^<f\w+\.\d+,(.)P[^>]*>(.*)"
        m = re.match(pattern,line)
        if not m:
            continue
        loc,text = m.groups()
        row = loc,words(text,table)
        lines += 1
        tokens += len(middle(row))
        if "<%>" in text:
            block = []
        if block is not None:
            block.append(row)
            if "<$>" in text:
                complete += 1
                if len(block)>=3:
                    paras.append((lang,block))
                block = None
    return paras,[lines,tokens,complete,len(paras),sum(len(p) for _,p in paras)]


def twins(paras):
    freq = Counter(row[1][j] for _,p in paras for row in p for j in middle(row))
    pairs = []
    for w in sorted(freq):
        if freq[w]<30:
            continue
        choices = []
        if w.startswith("ch"):
            choices.append((0,"sh"+w[2:]))
        if w.startswith("o"):
            choices.append((1,"q"+w))
        choices.extend((2,w[:i]+"k"+w[i+1:]) for i,x in enumerate(w) if x=="t")
        for g,v in choices:
            if freq[v]>=30:
                pairs.append((g,w,v,freq[w],freq[v]))
    return sorted(pairs),sum(freq.values())


def census(data,out):
    report = [("text","lines","mid_all","complete","paragraphs","used_lines","mid","rows",*FAMILIES,"forecast")]
    for key in ("GC2a","IT2a"):
        paras,counts = load(data,key)
        pairs,num = twins(paras)
        n = sum(a+b for g,w,v,a,b in pairs)
        errors = sum(a*b/(a+b) for g,w,v,a,b in pairs)
        report.append((key,*counts,num,n,*(sum(i==g for i,*_ in pairs) for g in range(3)),
                       math.sqrt(12*errors)/n))
        store(out/(key+".csv"),[("group","A","B","nA","nB"),*pairs])
        print(report[-1],flush=True)
    store(out/"counts.csv",report)


def shuffled(paras,seed):
    rng = random.Random(seed)
    result = []
    for lang,block in paras:
        copy = []
        for row in block:
            loc,ws = row
            js = middle(("+",ws)) if REVIEW else middle(row)
            changed = ws.copy()
            inside = [ws[j] for j in js]
            rng.shuffle(inside)
            for j,w in zip(js,inside):
                changed[j] = w
            copy.append((loc,changed))
        rng.shuffle(copy)
        result.append((lang,copy))
    return result


def records(paras,pairs,mode="all"):
    lookup = defaultdict(list)
    for i,(g,w,v,a,b) in enumerate(pairs):
        lookup[w].append((g,i,1))
        lookup[v].append((g,i,0))
    blocks = []
    for lang,block in paras:
        if mode in ("A","B") and mode!=lang:
            continue
        total = sum(width(w) for _,ws in block for w in ws)
        chunk = []
        prefix = 0
        for line,row in enumerate(block):
            idx = middle(row)
            positions = {j:k/(len(idx)+1) for k,j in enumerate(idx,1)}
            for j,w in enumerate(row[1]):
                size = width(w)
                if j in positions and (line or mode!="later"):
                    for g,i,y in lookup.get(w,()):
                        c = prefix/(total-size if mode=="out" else total)
                        chunk.append([g,i,y,positions[j],c])
                prefix += size
        blocks.append(chunk)
    return blocks


def flip(blocks,arm,seed):
    rng = random.Random(seed+":plant")
    column,size = (4,.0528) if arm=="planted_c" else (3,.04)
    groups = defaultdict(list)
    for block in blocks:
        for row in block:
            groups[row[1]].append(row)
    if REVIEW:
        rates = {}
        for i,rows in groups.items():
            rates[i] = (sum(r[2] for r in rows)/len(rows),sum(r[column] for r in rows)/len(rows))
        for block in blocks:
            for row in block:
                p,center = rates[row[1]]
                d = size*(row[column]-center)
                u = rng.random()
                chance = 0
                if d>0 and not row[2]:
                    chance = d/(1-p)
                if d<0 and row[2]:
                    chance = -d/p
                assert 0<=chance<=1
                if u<chance:
                    row[2] ^= 1
        return
    for i,rows in sorted(groups.items()):
        p = sum(row[2] for row in rows)/len(rows)
        center = sum(row[column] for row in rows)/len(rows)
        for row in rows:
            d = size*(row[column]-center)
            if d>0 and row[2]==0 and rng.random()<d/(1-p):
                row[2] = 1
            elif d<0 and row[2]==1 and rng.random()<-d/p:
                row[2] = 0


def packet(block,only):
    per = defaultdict(lambda:[0,0.,0.,0])
    rr = cc = rc = ry = cy = 0.
    for g,i,y,r,c in block:
        if only is not None and g!=only:
            continue
        z = per[i]
        z[0] += 1
        z[1] += r
        z[2] += c
        z[3] += y
        rr += r*r
        cc += c*c
        rc += r*c
        ry += r*y
        cy += c*y
    return rr,cc,rc,ry,cy,[(i,*v) for i,v in per.items()]


def solve(packets,groups,within):
    n = [0]*len(groups)
    r = [0.]*len(groups)
    c = r.copy()
    y = n.copy()
    rr = cc = rc = ry = cy = 0.
    for a,b,d,e,f,parts in packets:
        rr += a
        cc += b
        rc += d
        ry += e
        cy += f
        for i,k,u,v,z in parts:
            n[i] += k
            r[i] += u
            c[i] += v
            y[i] += z
    totals = [[0,0.,0.] for _ in FAMILIES]
    for g,k,u,v,z in zip(groups,n,r,c,y):
        if k:
            ry -= z*u/k
            cy -= z*v/k
            if within:
                rr -= u*u/k
                cc -= v*v/k
                rc -= u*v/k
            else:
                totals[g][0] += k
                totals[g][1] += u
                totals[g][2] += v
    for k,u,v in totals:
        if k:
            rr -= u*u/k
            cc -= v*v/k
            rc -= u*v/k
    det = rr*cc-rc*rc
    return (cc*ry-rc*cy)/det,(rr*cy-rc*ry)/det


def fit(blocks,pairs,mode="all",only=None,draws=N):
    groups = [p[0] for p in pairs]
    within = mode=="twin"
    if REVIEW and within:
        by_id = defaultdict(list)
        for chunk in blocks:
            for _,i,_,r,c in chunk:
                by_id[i].append((r,c))
        centers = {i:(stats.mean(u),stats.mean(v)) for i,vals in by_id.items()
                   for u,v in [zip(*vals)]}
        blocks = [[(g,i,y,r-centers[i][0],c-centers[i][1]) for g,i,y,r,c in chunk]
                  for chunk in blocks]
        within = False
    packets = [packet(block,only) for block in blocks]
    point = solve(packets,groups,within)
    rng = random.Random(1642)
    n = len(packets)
    slopes = []
    for _ in range(draws):
        sample = [packets[rng.randrange(n)] for _ in range(n)] if REVIEW else rng.choices(packets,k=n)
        slopes.append(solve(sample,groups,within))
    return point,slopes


def summary(point,slopes):
    values = []
    for i,b in enumerate(point):
        ordered = sorted(x[i] for x in slopes)
        values.extend([b,ordered[24],ordered[-25],stats.stdev(ordered)])
    return values


COLS = ("r","r_lo","r_hi","r_sd","c","c_lo","c_hi","c_sd")


def controls(data,out,timing=False):
    paras,_ = load(data,"GC2a")
    pairs,_ = twins(paras)
    table = [("arm","copy",*COLS,"pass")]
    for arm in ("planted_c","planted_r"):
        count = 0
        for i in range(20):
            seed = f"1642:{arm}:{i}"
            blocks = records(shuffled(paras,seed),pairs)
            flip(blocks,arm,seed)
            if timing:
                t = time.perf_counter()
                fit(blocks,pairs,draws=1)
                print("one bootstrap pass",time.perf_counter()-t,flush=True)
                return
            vals = summary(*fit(blocks,pairs))
            ok = (vals[5]<=0<=vals[6])==(arm=="planted_r")
            count += ok
            table.append((arm,i,*vals,int(ok)))
        print(arm,count,flush=True)
    store(out/"controls.csv",table)


def score(data,out):
    hits = Counter(r["arm"] for r in read(out/"controls.csv") if r["pass"]=="1")
    if min(hits["planted_c"],hits["planted_r"])<18:
        print("control-failed")
        return
    table = [("text","sample","pair",*COLS)]
    raw = [("text","sample","draw","r","c")]
    for key in ("GC2a","IT2a"):
        paras,_ = load(data,key)
        pairs,_ = twins(paras)
        for mode in ("all","A","B","later","out","twin"):
            blocks = records(paras,pairs,mode)
            for i,label in enumerate((*FAMILIES,"pool")):
                b,slopes = fit(blocks,pairs,mode,i if i<3 else None)
                vals = summary(b,slopes)
                table.append((key,mode,label,*vals))
                if label=="pool" and mode in ("all","later"):
                    raw.extend((key,mode,j,*row) for j,row in enumerate(slopes))
                    print(key,mode,vals,flush=True)
    store(out/"estimates.csv",table)
    store(out/"draws.csv",raw)


def verify(mutate):
    if REVIEW:
        assert width("@253;ch")==2
        assert middle(("+",words("a.!a.1.b.c.d",{"!":"sh","1":"ch","a":"a","b":"b","c":"c","d":"d"})))==[2,3,4]
    assert width("chshcthckhcphcfh?")==7
    assert middle(("+",["a","?","b","c","d"]))==[2,3]
    test = [[(0,0,1,0.,0.),(0,0,0,1.,0.),(0,0,1,0.,1.),(0,0,0,1.,1.)]]
    assert solve([packet(test[0],None)],[0],False)==(1 if mutate else -1,0)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        data,out = map(Path,sys.argv[1:3])
        out.mkdir(exist_ok=True)
        stage = sys.argv[3]
        if stage=="time":
            controls(data,out,True)
        else:
            {"counts":census,"controls":controls,"score":score}[stage](data,out)
