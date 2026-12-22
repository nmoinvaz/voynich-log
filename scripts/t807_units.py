"""Trace one branch replacement at a time on the frozen input positions."""
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
import csv
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t807_branches import (U, OUT, args, baseline, check, choose, cleaned,
                          fixtures, GROUP, records, save, vx)
import t409_label_closers as labels

original = U.selected
U.glyph_count = lru_cache(None)(U.glyph_count)
U.glyphs = lru_cache(None)(U.glyphs)
U.distinct = lru_cache(None)(U.distinct)


def selected(line,rare):
    for j,w,gap in original(line,rare):
        yield (j,w),w,gap


def variants(raw):
    for i,m,k,typ in records(raw):
        for num,g in enumerate(GROUP.finditer(m[4]),1):
            for b in range(2,g[1].count(":")+2):
                yield i,k,typ,num,b,raw[i][:m.start(4)]+choose(m[4],num,b)


def project(x,kind):
    if not isinstance(x,tuple):
        return x
    if len(x)==2 and isinstance(x[0],int) and isinstance(x[1],str):
        j,w = x
        g = U.glyphs(w)
        return j,{"initial":g[0],"final":g[-1],"length":len(g)}[kind]
    return tuple(project(v,kind) for v in x)


def view(value,field):
    if field=="junction":
        return (project(value[0],"final"),project(value[1],"initial"))
    return project(value,field)


def fields(n):
    if n in ("gap","break","gap-page-break","page-break","ordinary"):
        return ["junction"]
    if n in ("catch","catch-quire"):
        return []
    return ["initial","final","length"]


def local(k,typ,text,mode,eligible):
    out = defaultdict(dict)
    words = cleaned(choose(text),mode=="normal").split(".")
    valid = [(j,w) for j,w in enumerate(words) if re.fullmatch("[a-z]+",w)]
    for j,w in valid:
        out["type-"+typ][k+(j,)]=(j,w)
        if eligible and typ in "LPRC" and len(labels.G.findall(w))>=2:
            g = labels.G.findall(w)
            out["closer-"+("label" if typ=="L" else "text")][k+(j,)]=(j,g[-1] in labels.CLOSE)
    return out


def local_p(line):
    out = defaultdict(dict)
    if not line:
        return out
    k = line.key
    words = list(original(line,False))
    for j,(slot,w,gap) in enumerate(words):
        out["word"][k+(slot,)] = slot,w
        if j:
            left,prev,_ = words[j-1]
            pair = ((left,prev),(slot,w))
            out["neighbors"][k+(j,)] = pair
            if gap is None:
                out["ordinary"][k+(j,)] = pair
        if j>=2:
            out["trigram"][k+(j,)] = tuple((i,t) for i,t,_ in words[j-2:j+1])
    return out


def add(target,source):
    for n,values in source.items():
        target[n].update(values)


def update(before,after):
    for n in before.keys() | after.keys():
        a,b=before.get(n,{}),after.get(n,{})
        if a==b:
            continue
        for k in a.keys()|b.keys():
            if a.get(k)==b.get(k):
                continue
            state = "gain" if k not in a else "loss" if k not in b else "changed"
            yield n,k,state,"word"
            for field in ([] if n.startswith("closer-") else fields(n)):
                if state!="changed" or view(a[k],field)!=view(b[k],field):
                    yield n,k,state,field


def tests(fault):
    key = "f1r",1
    x = {"first":{key:(0,"or")}}
    y = {"first":{key:(0,"ol" if fault!="glyph" else "al")}}
    check({f for n,k,s,f in update(x,y)}=={"word","final"},"glyph check")
    check({s for n,k,s,f in update(x,{})}=={"loss"},"lost key")
    check({s for n,k,s,f in update({},y)}=={"gain"},"gained key")
    check(len(list(update(x,x)))==0,"identity")


def keytext(k):
    return ".".join(map(str,k))


def catches(raw):
    # Carry the spellings of the keyed page edges used by T294.
    words = {}
    for i,m,k,typ in records(raw):
        if typ!="P":
            continue
        t = re.sub(r"\{([^}]*)\}",r"\1",re.sub(r"<[^>]*>","",choose(m[4])))
        words[k] = re.split("[.,]",t)
    out = U.catchwords(raw,False)
    for n,sample in out.items():
        for pair,sides in sample.items():
            sample[pair] = tuple(tuple((i,j,words[pg,int(i)][j]) for i,j in side)
                                 for pg,side in zip(pair,sides))
    return out


def measure(raw,mode,repo):
    kept = mode=="normal"
    rows = U.parse(raw,kept)
    untagged = [r for r in U.parse(raw,kept,True) if r.lang=="?"]
    pages = {r.key[0]:r.lang for r in rows}
    hands = {r.key[0]:r.hand for r in rows}
    order = [m[1] for s in raw if (m:=re.match(r"<(f\d+[rv]\d?)>",s))]
    headers = {m[1]:s for s in raw if (m:=re.match(r"<(f\d+[rv]\d?)>",s))}
    lookup = {r.key:(seq,i) for seq in (rows,untagged) for i,r in enumerate(seq)}
    U.selected = selected
    base = U.positions(rows,False,order,hands,untagged)
    if kept:
        base.update(catches(raw))
    original_counts = list(csv.DictReader(open(OUT.parent/"t763/positions.csv")))
    for r in original_counts:
        if r["reading"]=="ZL3b" and r["parser"]==mode and r["scope"]=="All":
            n = r["unit"]
            check(len(base[n])==int(r["union"])-int(r["added"]),"T763 "+mode+" "+n)
    if kept:
        check(len(base["catch"])==225,"catchwords")
    extra = defaultdict(dict)
    for i,m,k,typ in records(raw):
        add(extra,local(k,typ,m[4],mode,labels.LOC.match(raw[i])))
    for r in rows:
        add(extra,local_p(r))
    if kept:
        check(sum(len(v) for n,v in extra.items() if n.startswith("closer-"))==
              len(labels.words(repo/"voynich_20261028/data/ZL3b-n.txt")),"T409 loader")
        check(len(extra["closer-label"])==1072,"T409 labels")
    for n,v in {**base,**extra}.items():
        for scope in ("All","A","B"):
            if scope!="All" and n.startswith("catch"):
                continue
            total = sum(scope=="All" or pages.get(k[0])==scope for k in v)
            if total:
                yield ("total",mode,scope,n,total)
    for i,k,typ,num,b,new in variants(raw):
        old = raw[i]
        local0 = local(k,typ,old.split(">",1)[1].strip(),mode,labels.LOC.match(old))
        local1 = local(k,typ,new.split(">",1)[1].strip(),mode,labels.LOC.match(old))
        changed = list(update(local0,local1))
        if typ=="P" and k in lookup:
            seq,index = lookup[k]
            prev = seq[index]
            alt = U.parse([headers[k[0]],new],kept,True)[0]
            if prev.words!=alt.words:
                if seq is rows:
                    changed.extend(update(local_p(prev),local_p(alt)))
                seq[index] = alt
                current = U.positions(rows,False,order,hands,untagged)
                seq[index] = prev
                changed.extend(update({n:v for n,v in base.items() if not n.startswith("catch")},current))
        if kept:
            raw[i]=new
            after=catches(raw)
            raw[i]=old
            changed.extend(update({n:v for n,v in base.items() if n.startswith("catch")},after))
        for n,key,state,field in sorted(changed):
            yield ("event",i+1,num,b,mode,n,pages.get(key[0],"-"),keytext(key),field,state)
    U.selected = original


def run(repo,dl,fault):
    fixtures(fault)
    tests(fault)
    raw=(dl/"ivtff/ZL3b-n.txt").read_text().splitlines()
    baseline(repo,dl,raw,fault)
    for mode in ("normal","braceless"):
        if fault in ("normal","braceless") and mode!=fault:
            continue
        totals,events=[],[]
        for kind,*row in measure(raw,mode,repo):
            (totals if kind=="total" else events).append(row)
        save("base_"+mode,"reader scope unit n",totals)
        save("events_"+mode,"line group branch reader unit language key field state",events)
        print(mode,len(totals),len(events),flush=True)


if __name__=="__main__":
    run(Path(args[1]),Path(args[4]),args[5] if len(args)>5 else "")
