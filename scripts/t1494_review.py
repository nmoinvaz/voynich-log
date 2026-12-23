"""Reviewed vertical word alignment, copying controls and permutation estimates."""
import csv
import html
import math
import random
import re
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict, namedtuple
from itertools import accumulate
from operator import getitem
from pathlib import Path
from statistics import fmean

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1494_blind import glyphs, one

Line = namedtuple("Line","lang page words gap start end")
DRAWS = 1000
SCALE = 10**13


def read(src, keep):
    lang = {}
    for raw in src:
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])",raw)
        if h:
            lang[h[1]] = h[2]
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)",raw)
        if not m or m[1] not in lang:
            continue
        pg,mark,text = m.groups()
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",text)
        start,end = mark=="@" or "<%>" in text, "<$>" in text
        text = re.sub(r"<[^>]*>","",text.replace("<->",".|."))
        text = re.sub(r"\{([^}]*)\}",r"\1" if keep else "",text)
        words = []
        internal = pending = False
        for s in re.split("[,.]",text):
            if s=="|":
                pending = bool(words)
            elif re.fullmatch("[a-z]+",s):
                internal |= pending
                pending = False
                words.append(glyphs(s))
        if words:
            yield Line(lang[pg],pg,words,internal,start,end)


def latin(path):
    table = str.maketrans(dict(æ="ae",œ="oe",ð="d",þ="th",ł="l",ß="ss",ø="o",w="uu",j="i",k="c"))
    for seg in re.finditer(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""",path.read_text(),re.S):
        for w in re.findall(r"[^\W\d_]+",html.unescape(seg[1]).lower()):
            normalized = unicodedata.normalize("NFD",w).translate(table)
            token = tuple(c for c in normalized if c.isalpha())
            if token:
                yield token


def alignment(book, rng=None):
    bypage = defaultdict(list)
    for i,row in enumerate(book):
        if not row.gap:
            bypage[row.page].append(i)
    for i in range(1,len(book)):
        top,bot = book[i-1],book[i]
        if top.page!=bot.page or top.end or bot.start or top.gap or bot.gap:
            continue
        starts = list(accumulate((len(w)+1 for w in top.words),initial=0))[:-1]
        width = sum(map(len,bot.words)) + len(bot.words)-1
        offset = 0
        for j,w in enumerate(bot.words[:-1],1):
            offset += len(w)+1
            index = bisect_right(starts,offset)-1
            yield (bot.page, min(4,offset*5//width), i%2), i,index,j
        if rng is not None:
            # The unused distant-line comparison advances the shared stream.
            count = sum(abs(k-i)>2 and (i-k)%2 for k in bypage[bot.page])
            if count:
                rng.randrange(count)


def inject(book,rate,mix,rng):
    out = [line._replace(words=line.words.copy()) for line in book]
    for _,i,a,b in alignment(out):
        if rng.random()<rate:
            top,bot = out[i-1].words,out[i].words
            if rng.random()<mix:
                top[a] = bot[b][:1]+top[a][1:]
            else:
                bot[b] = top[a][:1]+bot[b][1:]
    return out


def centered(book):
    words = Counter(w for line in book for w in line.words)
    tails = Counter()
    for w,n in words.items():
        tails[w[1:]] += n
    prior = len({w[0] for w in words})/2
    counts, totals = Counter(),Counter()
    raw = {}
    for w,n in words.items():
        base = tails[w[1:]]
        if base>=5:
            raw[w] = math.log((n+.5)/(base+prior))
            counts[w[0]] += n
            totals[w[0]] += n*raw[w]
    return {w:round((v-totals[w[0]]/counts[w[0]])*SCALE) for w,v in raw.items()}


def cell(top,bot,t):
    # Five count fields and two offset log sums can be added in one integer.
    same = top[0]==bot[0]
    kind = 1 if top==bot else 2 if one(top,bot) else 3 if same else 0
    bits = int(same) + ((1 << (16*kind)) if kind else 0)
    if same and top in t and bot in t:
        bits += (1<<64) + ((32*SCALE+t[bot])<<80) + ((32*SCALE+t[top])<<152)
    return bits


def decode(z):
    m,eq,edit,first,k = [(z>>shift)&65535 for shift in range(0,80,16)]
    def avg(shift):
        return (((z>>shift)&((1<<72)-1))-32*SCALE*k)/(SCALE*max(k,1))
    return m,avg(80),avg(152),eq,edit,first


def jackknife(values):
    m = fmean(values)
    return math.sqrt((len(values)-1)/len(values)*sum((x-m)**2 for x in values))


def summarize(raw,pairs):
    # Update the null mean and sum of squared deviations after dropping one draw.
    point, error = {}, {}
    for field, column in zip(("echo","lower","upper","exact","edit","first"),zip(*raw)):
        x, xs = column[0],column[1:]
        n = len(xs)
        mean = fmean(xs)
        ss = sum((a-mean)**2 for a in xs)
        bend = field in ("lower","upper")
        if not bend:
            point[field+"_n"] = x
        def measures(mu, sq, k):
            delta = mu-x if bend else x-mu
            stats = {field:delta, field+"_z":delta/math.sqrt(sq/k)}
            if not bend:
                stats[field+"_oe"] = x/mu
            if field=="echo":
                stats["denominator"] = pairs-mu
                stats["rate"] = delta/(pairs-mu)
            return stats
        stats = measures(mean,ss,n)
        point.update(stats)
        drops = defaultdict(list)
        for y in xs:
            z = mean+(mean-y)/(n-1)
            for key,v in measures(z,ss-(y-mean)*(y-z),n-1).items():
                drops[key].append(v)
        error.update({key:jackknife(values) for key,values in drops.items()})
    return point,error


def measure(book,rng):
    strata = defaultdict(list)
    for key,i,a,b in alignment(book,rng):
        strata[key].append((book[i-1].words[a],book[i].words[b]))
    pairs = sum(map(len,strata.values()))
    t = centered(book)
    assert pairs < 65536 and max(map(abs,t.values())) < 32*SCALE
    observed = 0
    tables = []
    fixed = 0
    for group in strata.values():
        upper,lower = zip(*group)
        grid = [[cell(a,b,t) for b in lower] for a in upper]
        indices = list(range(len(group)))
        subtotal = sum(map(getitem,grid,indices))
        observed += subtotal
        if len(indices)==1:
            fixed += subtotal
        else:
            tables.append((indices,grid))
    raw = [decode(observed)]
    shuffle = rng.shuffle
    for _ in range(DRAWS):
        total = fixed
        for idx,grid in tables:
            current = idx.copy()
            shuffle(current)
            total += sum(map(getitem,grid,current))
        raw.append(decode(total))
    values,errors = summarize(raw,pairs)
    return dict(pairs=pairs,**values),errors


def write(path,records):
    with path.open("w",newline="") as file:
        writer = csv.DictWriter(file,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({k:format(v,".12f") if isinstance(v,float) else v for k,v in row.items()})


def run(data,out,tag,mode):
    rng = random.Random(371)
    book = list(read((data/"ivtff"/(tag+"-n.txt")).read_text().splitlines(),mode=="keep"))
    rows,errors = [],[]
    def score(name,corpus):
        values,se = measure(corpus,rng)
        rows.append(dict(text=name,**values))
        errors.append(dict(text=name,**se))
        print(tag,mode,name,values["pairs"],values["echo_n"],values["rate"],
              values["lower_z"],values["upper_z"],flush=True)
        return values
    pooled = score("pooled",book)
    for layout in "AB":
        score(layout,[r for r in book if r.lang==layout])
    stream = latin(data/"bible/Latin.xml")
    base = [r._replace(words=[next(stream) for _ in r.words]) for r in book]
    score("plain",base)
    state = rng.getstate()
    for prefix,rate in [("",pooled["rate"]),("literal_",.0191)]:
        if prefix and mode!="keep":
            break
        rng.setstate(state)
        for name,mix in [("down",0.),("both",.5)]:
            sample = inject(base,rate,mix,rng)
            score(prefix+name,sample)
    write(out/(tag+"_"+mode+".csv"),rows)
    write(out/(tag+"_"+mode+"_se.csv"),errors)


def toy(mutate):
    book = list(read(["<f1r> <! $L=A>", "<f1r.1,@P0> <->ab.c",
                      "<f1r.2,+P0> a.b.ccc.d", "<f1r.3,+P0> a<->b"],True))
    assert [p[2] for p in alignment(book)]==([1,1,1] if mutate else [0,1,1])
    assert inject(book,1,0,random.Random(1))[1].words[-1]==("c",)
    t = {"a":SCALE, "aa":-SCALE}
    assert decode(cell("a","aa",t)+cell("a","z",t))==(1,-1,1,0,2,0)
    assert one("ba","a") and not one("cc","aa")
    assert math.isclose(jackknife([2,3,4]),math.sqrt(4/3))


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
