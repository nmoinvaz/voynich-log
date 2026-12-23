"""Independent paired-leaf audit with the reported random streams."""
import html
import math
import random
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1455_blind import headers, eligible, write, require, GLYPH

FLIPS, BOOT, POURS = 10000, 5000, 20
LEAD = .011
ALPHA, ALARMS, MINIMUM = .05, 3, 10
TAIL = .025
PF = {"p","f","cph","cfh"}
SETTINGS = (("page","AB",418,4180), ("later","BA",4186,4186))


class Line(NamedTuple):
    lang: str
    page: str
    locus: str
    start: bool
    end: bool
    offset: int
    words: list


def parse(raw, keep):
    meta = headers(raw)
    offset = 0
    for row in raw:
        m = re.match(r"<((f\d+[rv]\d?)\.\d+),([@+*=~&]?)P\w?>\s*(.*)",row)
        if not m:
            continue
        lang = meta.get(m[2],{}).get("L")
        if lang not in ("A","B"):
            continue
        text = re.sub(r"\[([^\]]*)\]",lambda v:v[1].partition(":")[0],m[4])
        start = m[3]=="@" or "<%>" in text
        end = "<$>" in text
        text = re.sub("<[^>]*>","",text.replace("<->","."))
        text = re.sub(r"\{([^}]*)\}",r"\1" if keep else "",text)
        tokens = [tuple(GLYPH.findall(w)) for w in re.split("[.,]",text)
                  if re.fullmatch("[a-z]+",w)]
        if tokens:
            yield Line(lang,m[2],m[1],start,end,offset,tokens)
            offset += len(tokens)


def heads(lines, lang, kind):
    groups = defaultdict(list)
    prev = None
    for line in lines:
        if line.lang!=lang:
            continue
        if not prev or prev.page!=line.page or line.start or prev.end:
            groups[line.page].append([])
        groups[line.page][-1].append(line)
        prev = line
    return {pg:[p[0] for i,p in enumerate(paras) if eligible(kind,i,p)]
            for pg,paras in groups.items() if any(eligible(kind,i,p) for i,p in enumerate(paras))}


def panel(pg):
    leaf,side,part = re.fullmatch(r"f(\d+)([rv])(\d?)",pg).groups()
    return int(leaf),side,int(part or 0)


def pair(pages):
    sides = defaultdict(dict)
    for page in sorted(pages,key=lambda pg:panel(pg)[2]):
        leaf,side,_ = panel(page)
        sides[leaf].setdefault(side,page)
    return [(f,d["r"],d["v"]) for f,d in sides.items() if len(d)==2]


def units(words):
    return sum(x in PF for w in words for x in w),sum(map(len,words))


def fraction(words):
    a,b = units(words)
    return a/b


def scores(pages):
    return {pg:mean(fraction(line.words) for line in group) for pg,group in pages.items()}


def differences(values,pairs):
    return [values[r]-values[v] for _,r,v in pairs]


def flips(d,rng,n=FLIPS):
    observed = sum(d)/len(d)
    hits = 0
    uniform = rng.random
    for _ in range(n):
        trial = sum(x if uniform()<.5 else -x for x in d)
        hits += trial/len(d)>=observed
    return hits,(hits+1)/(n+1)


def bounds(boot):
    ordered = sorted(boot)
    cut = int(len(boot)*TAIL)
    return ordered[cut],ordered[-cut-1]


def interval(d,rng):
    select = rng.choice
    values = [sum(select(d) for _ in d)/len(d) for _ in range(BOOT)]
    endpoints = bounds(values)
    batch = BOOT//20
    pieces = [bounds(values[j:j+batch]) for j in range(0,BOOT,batch)]
    return (*endpoints,*(stdev(v)/math.sqrt(20) for v in zip(*pieces)))


def latin_words(data):
    raw = (data.parent/"bible"/"Latin.xml").read_text()
    conv = str.maketrans({"æ":"ae","œ":"oe","ð":"d","þ":"th","ł":"l","ß":"ss","ø":"o",
                          "w":"uu","j":"i","k":"c"})
    for verse in re.finditer(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""",raw,re.S):
        for w in re.findall(r"[^\W\d_]+",html.unescape(verse[1]).lower()):
            token = "".join(c for c in unicodedata.normalize("NFD",w) if c.isalpha())
            if token:
                yield token.translate(conv)


def pour(heads,latin,replacements,k,seed,q):
    start = k*(len(latin)//POURS)
    rng = random.Random(seed+k)
    result = {}
    for pg,group in heads.items():
        shares = []
        for line in group:
            words = [latin[(start+line.offset+j)%len(latin)] for j in range(len(line.words))]
            if q and panel(pg)[1]=="r":
                words = [rng.choice(replacements) if rng.random()<q else w for w in words]
            shares.append(fraction(words))
        result[pg] = mean(shares)
    return result


def controls(pages, pairs, latin, replacements, seed, rng, tag, per_pour, calibration):
    def arm(q):
        return [differences(pour(pages,latin,replacements,k,seed,q),pairs) for k in range(POURS)]
    base = arm(0)
    neg = [flips(d,rng)[1] for d in base]
    false = sum(p<=ALPHA for p in neg)
    pos = []
    for j in range(1,26):
        q = .02*j
        plant = arm(q)
        added = [mean(b)-mean(a) for a,b in zip(base,plant)]
        calibration.append(dict(**tag,q=q,added=mean(added)))
        if mean(added)>=LEAD:
            pos = [flips(d,rng)[1] for d in plant]
            break
    detected = sum(p<=ALPHA for p in pos)
    for k in range(POURS):
        per_pour.append(dict(**tag,pour=k,offset=k*(len(latin)//POURS),negative=mean(base[k]),
                             p_negative=neg[k],positive=mean(plant[k]),added=added[k],
                             p_positive=pos[k] if pos else ""))
    return dict(**tag,leaves=len(pairs),pours=POURS,flips=FLIPS,latin=len(latin),
                replacements=len(replacements),false=false,detected=detected,
                negative=mean(map(mean,base)),q=q if pos else "",added=mean(added),
                passed=int(false<=ALARMS and detected>=MINIMUM and bool(pos)))


def measure(lines, meta, kind, lang, tag, rng, leaves, halves, audit):
    pages = heads(lines,lang,kind)
    pairs = pair(pages)
    values = scores(pages)
    d = differences(values,pairs)
    hits,p = flips(d,rng)
    lo,hi,se_lo,se_hi = interval(d,rng)
    used = {pg for _,r,v in pairs for pg in (r,v)}
    for f,r,v in pairs:
        leaves.append(dict(**tag,leaf=f,recto_page=r,verso_page=v,nr=len(pages[r]),nv=len(pages[v]),
                           recto=values[r],verso=values[v],difference=values[r]-values[v]))
    buckets = defaultdict(list)
    for pg,group in pages.items():
        code = meta.get(pg,meta.get(re.sub(r"\d$","",pg),{})).get("F","?")
        side = panel(pg)[1]
        half = "outer" if code in "abcdef" else "inner"
        buckets[half,side].append(values[pg])
        for line in group:
            pf,total = units(line.words)
            audit.append(dict(**tag,page=pg,locus=line.locus,paired=int(pg in used),
                              code=code,words=len(line.words),pf=pf,glyphs=total,share=pf/total))
    if kind=="page":
        for (half,side),seq in buckets.items():
            halves.append(dict(**tag,half=half,side=side,n=len(seq),share=mean(seq)))
    return dict(**tag,leaves=len(pairs),recto=mean(values[r] for _,r,v in pairs),
                verso=mean(values[v] for _,r,v in pairs),difference=sum(d)/len(d),
                lo=lo,hi=hi,p=p,hits=hits,flips=FLIPS,boot=BOOT,se_lo=se_lo,se_hi=se_hi)


def run(data,out):
    raw = {name:(data/file).read_text().splitlines()
           for name,file in [("ZL","ZL3b-n.txt"),("IT2a","IT2a-n.txt")]}
    meta = headers(raw["ZL"])
    latin = list(latin_words(data))
    replacements = sorted({w for w in latin if "p" in w or "f" in w})
    gate, pours, grid, matches, halves, leaves, audit = [], [], [], [], [], [], []
    for mode in ("keep","delete"):
        corpus = {key:list(parse(value,mode=="keep")) for key,value in raw.items()}
        streams = {}
        for kind,order,seed,plant_seed in SETTINGS:
            streams[kind] = random.Random(seed)
            pages = heads(corpus["ZL"],order[0],kind)
            result = controls(pages,pair(pages),latin,replacements,plant_seed,streams[kind],
                              dict(braces=mode,kind=kind),pours,grid)
            print(result,flush=True)
            gate.append(result)
        for file,rows in [("controls",gate),("pours",pours),("calibration",grid)]:
            write(out/(file+".csv"),rows)
        for kind,order,_,_ in SETTINGS:
            for text,lines in corpus.items():
                for lang in order:
                    tag = dict(braces=mode,kind=kind,text=text,lang=lang)
                    matches.append(measure(lines,meta,kind,lang,tag,streams[kind],leaves,halves,audit))
    for file,rows in [("summary",matches),("halves",halves),("leaves",leaves),("heads",audit)]:
        write(out/(file+".csv"),rows)


def test(mutate):
    raw = ["<f2r> $L=B","<f2r.1,@P0> a<$>","<f2r.2,+P0> p.ch.{cfh}",
           "<f2r.3,+P0> y","<f2v> $L=B","<f2v.1,+P0> aa","<f2v.2,+P0> a"]
    lines = list(parse(raw,True))
    require(set(heads(lines,"B","page"))=={"f2v"},"first paragraph")
    later = heads(lines,"B","later")
    require(scores(later)["f2r"]==2/3 and later["f2r"][0].offset==1,"later")
    require(pair(["f3r2","f3v","f3r1","f4r"])==[(3,"f3r1" if not mutate else "f3r2","f3v")],
            "panel choice")
    require(pour(later,["aaa","b","p","f"],["pp"],0,7,0)["f2r"]==2/3,"offset")
    require(pour(later,["a"],["ff"],0,7,1)["f2r"]==1,"replacement")
    require(bounds(range(100))==(2,97) and flips([0],random.Random(3),5)==(5,1),"resampling")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        test(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
