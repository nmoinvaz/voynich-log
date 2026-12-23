"""Blind pass on word endings and page halves."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, pstdev

GLYPH = re.compile("c[tfpk]h|ch|sh|[a-z]")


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


def parse(raw):
    meta = headers(raw)
    for line in raw:
        m = re.match(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?>\s*(.*)",line)
        if not m or meta.get(m[2],{}).get("L") not in ("A","B"):
            continue
        text = re.sub(r"\[([^\]]*)\]",lambda v:v[1].partition(":")[0],m[3])
        text = re.sub(r"<[^>]*>|[{}]","",text.replace("<->","."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]",text)
                 if re.fullmatch("[a-z]+",w)]
        if words:
            yield m[2],m[1],words


def features(w,i,n):
    return w[0],len(w),"first" if i==0 else "last" if i==n-1 else "mid",n


def closers(zl,it,meta,out):
    rng = random.Random(1459)
    pool, targets = defaultdict(list), defaultdict(list)
    words = {}
    for pg,loc,line in zl:
        for j,w in enumerate(line):
            words[loc,j] = w
            x = features(w,j,len(line))
            pool[w[-1]].append(x)
            if w[-1]=="b":
                targets[pg].append(x)
    candidates = sorted(g for g,v in pool.items() if len(v)>=200)
    vocab = [set(col) for col in zip(*(x for v in pool.values() for x in v))]
    counts = {g:[Counter(col) for col in zip(*pool[g])] for g in candidates}

    def ll(g,x):
        return sum(math.log((counts[g][i][v]+1)/(len(pool[g])+len(vocab[i]))) for i,v in enumerate(x))

    scores = {x:[ll(g,x) for g in candidates] for v in pool.values() for x in set(v)}
    def fit(sample):
        return {g:sum(seq)/len(sample) for g,seq in zip(candidates,zip(*(scores[x] for x in sample)))}
    def winner(sample):
        vals = fit(sample)
        return max(vals,key=vals.get)
    plants = []
    other = [g for g in candidates if g not in ("n","y")]
    for n in (15,30,60,120):
        for label in ("n","y","other"):
            hits = 0
            for _ in range(200):
                g = label if label!="other" else rng.choice(other)
                hits += winner(rng.sample(pool[g],n))==g
            plants.append(dict(label=label,n=n,hits=hits,power=hits/200))
    write(out/"plants.csv",plants)
    votes = Counter(winner([x for pg in rng.choices(list(targets),k=len(targets)) for x in targets[pg]])
                    for _ in range(1000))
    result = fit(pool["b"])
    write(out/"fits.csv",[dict(glyph=g,count=len(pool[g]),ll=result[g],support=votes[g]/1000)
                          for g in candidates])
    en = [(loc,i) for _,loc,line in it for i,w in enumerate(line) if w[-2:]==("e","n")]
    counts = Counter(meta[p]["L"] for p,v in targets.items() for x in v)
    write(out/"alignment.csv",[dict(A=counts["A"],B=counts["B"],en=len(en),
                                    aligned=sum(k in words for k in en),
                                    eb=sum(words.get(k,())[-2:]==("e","b") for k in en))])
    write(out/"endings.csv",[dict(text=t,glyph=g,n=n) for t,rows in [("ZL",zl),("IT",it)]
                             for g,n in Counter(w[-1] for _,_,line in rows for w in line
                                                if len(w)>=2 and w[-2]=="e").most_common()])


def standard(v):
    m = sum(v)/len(v)
    a = [x-m for x in v]
    s = math.sqrt(sum(x*x for x in a)) or 1
    return [x/s for x in a]


def permute(groups,rng,n):
    ix = list(range(n))
    for block in groups:
        for a,b in zip(block,rng.sample(block,len(block))):
            ix[a]=b
    return ix


def zscore(values, groups, rng, draws, kind):
    e,f,i,j = map(standard,values)
    if kind=="full":
        a,b,c,d = values
        e = f = standard([x+y for x,y in zip(a,b)])
        i = j = standard([x+y for x,y in zip(c,d)])
    if kind=="within":
        i,j=j,i
    def calc(order):
        return sum(e[u]*j[v]+i[u]*f[v] if kind=="cross" else e[u]*j[v]+f[u]*i[v]
                   for u,v in enumerate(order))/2
    actual = calc(range(len(e)))
    null = [calc(permute(groups,rng,len(e))) for _ in range(draws)]
    return actual,(actual-mean(null))/(pstdev(null) or 1)


def strokes(lines,meta,lang):
    by = defaultdict(list)
    for pg,_,line in lines:
        if meta[pg]["L"]==lang:
            by[pg].append(line)
    blocks = defaultdict(list)
    pools = []
    for pg,para in by.items():
        halves = para[:len(para)//2],para[len(para)//2:]
        runs = [[max(map(len,re.findall(g+"+","".join(w)))) for ln in half for w in ln if g in w]
                for g in "ei" for half in halves]
        if min(map(len,runs))>=5:
            blocks[tuple(meta[pg].get(k) for k in "QLHI")].append(len(pools))
            pools.append(runs)
    return pools,[b for b in blocks.values() if len(b)>1]


def trial(pools,blocks,rng,s,kind):
    order = permute(blocks,rng,len(pools))
    pages = []
    for k,v in enumerate(order):
        sign = rng.choice((-1,1))
        page = pools[k][:2]+pools[v][2:]
        pages.append([sum(max(1,x+sign) if rng.random()<s else x for x in a)/len(a) for a in page])
    return zscore(list(zip(*pages)),blocks,rng,100,kind)[1]


def halves(lines,meta,label):
    rng = random.Random(1459)
    rows = []
    for lang in "BA":
        pools,blocks = strokes(lines,meta,lang)
        values = list(zip(*[[sum(a)/len(a) for a in p] for p in pools]))
        # Subtracting a layout constant cancels in a correlation.
        full,fz = zscore(values,blocks,rng,2000,"full")
        if lang=="B":
            grid = {s:mean(trial(pools,blocks,rng,s,"full") for _ in range(10))
                    for s in (.05,.075,.10,.125,.15)}
            chosen = next((s for s,z in grid.items() if z>=fz),.15)
        neg = sum(trial(pools,blocks,rng,0,"cross")<2 for _ in range(50))/50
        power = sum(trial(pools,blocks,rng,chosen,"cross")>=2 for _ in range(50))/50
        recheck = sum(trial(pools,blocks,rng,chosen,"cross")>=2 for _ in range(200))/200 if lang=="B" else ""
        print(label,lang,neg,power,"pass" if neg>=.95 and power>=.8 else "FAIL",flush=True)
        x,z = zscore(values,blocks,rng,2000,"cross")
        within,wz = zscore(values,blocks,rng,2000,"within")
        rows.append(dict(text=label,lang=lang,pages=len(pools),share=chosen,negative=neg,
                         power=power,recheck=recheck,full=full,full_z=fz,x=x,z=z,within=within,wz=wz))
    return rows,[dict(text=label,share=s,z=z) for s,z in grid.items()]


def run(data,out):
    parsed,meta = {},{}
    for label,file in [("ZL","ZL3b-n.txt"),("IT","IT2a-n.txt")]:
        raw = (data/file).read_text().splitlines()
        parsed[label],meta[label] = list(parse(raw)),headers(raw)
    closers(parsed["ZL"],parsed["IT"],meta["ZL"],out)
    result,grid = [],[]
    for label in parsed:
        r,g = halves(parsed[label],meta[label],label)
        result.extend(r)
        grid.extend(g)
    write(out/"halves.csv",result)
    write(out/"grid.csv",grid)


def test(mutate):
    rows = ["<f2r> $L=A","<f2r.1,@P0> ch{e}eb,[ckh:k]o<->yi","<f2r.2,+L0> b"]
    line = list(parse(rows))[0][2]
    require(line[0]==("ch","e","e","b") and line[1][0]=="ckh","units")
    require(features(line[0],0,3)==("ch",4,"first",3+int(mutate)),"features")
    require(features(tuple("ceb"),1,3)==features(tuple("cib"),1,3),"penultimate")
    rng = random.Random(1)
    order = permute([[0,2]],rng,3)
    require(order[1]==1 and sorted(order)==[0,1,2],"strata")
    x,z = zscore([[0,1,2]]*4,[[0,1,2]],rng,20,"cross")
    require(math.isclose(x,1) and z>0,"cross-half")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
