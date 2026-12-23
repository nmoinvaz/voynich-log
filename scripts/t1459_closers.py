"""Count final glyphs and recover sources from withheld samples."""
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1459_blind import require, write
from t1459_strokes import corpus

MINIMUM = 200
BOOT = 1000


def features(w,j,size):
    position = 0 if not j else 2 if j+1==size else 1
    return (w[0] if len(w)>1 else "#",min(6,len(w)),position,sum(size>t for t in (5,7,9)))


def axes(samples):
    return [Counter(col) for col in zip(*samples)]


def score(token,base,widths,n,held=None):
    return sum(math.log((col[x]+.5-(held[j][x] if held else 0))/(n+widths[j]/2))
               for j,(col,x) in enumerate(zip(base,token)))


def model(lines,mode,outputs):
    pools = defaultdict(list)
    bylang = defaultdict(list)
    pages = defaultdict(list)
    for lg,pg,loc,line in lines:
        for j,w in enumerate(line):
            f = features(w,j,len(line))
            bylang[lg].append(f)
            pools[lg,w[-1]].append(f)
            if w[-1]=="b":
                pages[pg].append((lg,f))
                outputs["tokens"].append(dict(braces=mode,lang=lg,locus=loc,slot=j+1,word="".join(w)))
    target = sum(pages.values(),[])
    need = Counter(lg for lg,_ in target)
    size = len(target)
    glyphs = sorted({g for lg,g in pools if g!="b"})
    common = [g for g in glyphs if all(len(pools[lg,g])>=MINIMUM for lg in "AB")]
    for g in glyphs:
        outputs["candidates"].append(dict(braces=mode,glyph=g,A=len(pools["A",g]),
                                          B=len(pools["B",g]),common=int(g in common)))
    widths = {lg:list(map(len,axes(vals))) for lg,vals in bylang.items()}
    base = {k:axes(v) for k,v in pools.items() if k[1] in common}
    normal = {(lg,g,t):score(t,base[lg,g],widths[lg],len(pools[lg,g]))
              for lg in "AB" for g in common for t in set(bylang[lg])}

    def compare(sample,source=None):
        scores = {}
        for g in common:
            if g!=source:
                scores[g]=fmean(normal[lg,g,t] for lg,t in sample)
                continue
            contributions = []
            for lg in "AB":
                vals = [t for a,t in sample if a==lg]
                held = axes(vals)
                n = len(pools[lg,g])-len(vals)
                contributions.extend(score(t,base[lg,g],widths[lg],n,held) for t in vals)
            scores[g]=fmean(contributions)
        return max(scores,key=scores.get),scores

    rng = random.Random(4212)
    gate = True
    for name in ("n","y","other"):
        for n in (size,30,60,120):
            draws = 200 if n==size else 100
            hits = 0
            counts = {lg:max(1,round(n*need[lg]/size)) for lg in "AB"}
            for _ in range(draws):
                g = name if name!="other" else rng.choice([x for x in common if x not in "ny"])
                batch = [(lg,t) for lg,k in counts.items() for t in rng.sample(pools[lg,g],k)]
                hits += compare(batch,g)[0]==g
            outputs["power"].append(dict(braces=mode,plant=name,n=n,draws=draws,hits=hits,
                                         power=hits/draws,**counts))
            if n==size:
                gate &= hits/draws>=.8
    print(mode,"control",gate,flush=True)
    winner,values = compare(target)
    wins = Counter()
    if gate:
        keys = list(pages)
        for _ in range(BOOT):
            sub = [v for _ in keys for v in pages[rng.choice(keys)]]
            wins[compare(sub)[0]]+=1
    for rank,g in enumerate(sorted(common,key=values.get,reverse=True),1):
        outputs["fits"].append(dict(braces=mode,rank=rank,glyph=g,ll=values[g],wins=wins[g] if gate else ""))
    support = wins[winner]/BOOT
    call = ("form of "+winner if support>=.8 else "undecided") if gate else "control-failed"
    outputs["summary"].append(dict(braces=mode,minimum=MINIMUM,candidates=" ".join(common),
                                   n=size,A=need["A"],B=need["B"],pages=len(pages),winner=winner,
                                   support=support if gate else "",draws=sum(wins.values()),gate="pass" if gate else "FAIL",call=call))


def align(texts,mode,outputs):
    panels = {}
    for label,lines in texts.items():
        pages = defaultdict(list)
        ends = Counter()
        final = Counter()
        glyphs = Counter()
        for lg,pg,loc,line in lines:
            pages[pg].append((loc,line))
            ends.update(w[-1] for w in line if len(w)>1 and w[-2]=="e")
            glyphs.update(x for w in line for x in w)
            final.update(w[-1] for w in line)
        panels[label] = pages
        n = sum(ends.values())
        for g in dict.fromkeys([*ends,"b","n"]):
            outputs["endings"].append(dict(braces=mode,text=label,glyph=g,total=n,count=ends[g],
                                           share=ends[g]/n,all_final=final[g],all_positions=glyphs[g]))
    for pg,rows in panels["IT"].items():
        other = panels["ZL"][pg]
        for j,(loc,line) in enumerate(rows):
            for k,w in enumerate(line):
                if w[-2:]!=("e","n"):
                    continue
                row = dict(braces=mode,IT=loc,slot=k+1,word="".join(w),ZL="",paired="",reason="lines")
                if len(rows)==len(other):
                    there,words = other[j]
                    row.update(ZL=there,reason="words")
                    if len(line)==len(words):
                        row.update(paired="".join(words[k]),reason="aligned")
                outputs["alignment"].append(row)


def test(mutate):
    require(features(("a",),0,1)==("#",1,0,0),"single")
    require(features(tuple("abcdefg"),9,10)==("a",6,2,3),"caps")
    base = axes([("a",),("a",),("b",)])
    value = math.exp(score(("a",),base,[2],2,axes([("a",)])))
    require(math.isclose(value,.75 if mutate else .5),"holdout")
    out = defaultdict(list)
    line = [tuple("en")]
    align({"IT":[("A","p","a",line),("A","p","b",line)],
           "ZL":[("A","p","c",[tuple("eb")]),("A","p","d",line*2)]},"test",out)
    require([r["paired"] for r in out["alignment"]]==["eb",""],"alignment")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        rows = defaultdict(list)
        for mode in ("keep","delete"):
            texts,_ = corpus(Path(sys.argv[1]),mode=="keep")
            model(texts["ZL"],mode,rows)
            align(texts,mode,rows)
        for name,values in rows.items():
            write(Path(sys.argv[2])/(name+".csv"),values)
