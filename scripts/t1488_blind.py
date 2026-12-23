"""Pre-review reconstruction of the folded-sheet comparison."""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import chain, combinations, cycle, islice, product
from pathlib import Path
from statistics import fmean, linear_regression

TIMM = "timm_gen/repo/executable/generate/generated_text.txt"
ZL = "ivtff/ZL3b-n.txt"


def glyphs(w):
    return tuple(re.findall(r"c[ktfp]h|[cs]h|[a-z]", w))


def read(lines, retain=True):
    headers = {}
    content = defaultdict(list)
    for text in lines:
        h = re.match(r"<(f\d+[rv])\d?>\s+<!", text)
        if h:
            headers.setdefault(h[1], dict(re.findall(r"\$(\w)=(\w+)", text)))
        m = re.match(r"<(f\d+[rv])\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)", text)
        if m:
            s = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", m[2])
            s = re.sub("<[^>]*>", "", s.replace("<->", "."))
            s = re.sub(r"\{([^}]*)\}", r"\1" if retain else "", s)
            ws = [glyphs(w) for w in re.split("[.,]", s) if re.fullmatch("[a-z]+", w)]
            if ws:
                content[m[1]].extend(ws)
    return headers, dict(content)


def select(h, words):
    parts = defaultdict(dict)
    for p in words:
        a = h[p]
        if "B" in a and a["F"] in "abcdefuvwxyz":
            side = int(a["F"] in "uvwxyz")
            parts[a["Q"], int(a["B"])][side, p[-1]] = p
    result = {}
    for (q, sheet), panels in parts.items():
        if len(panels) != 4:
            continue
        pages = tuple(panels[k] for k in sorted(panels))
        langs = {h[p].get("L") for p in pages}
        if len(langs) != 1 or h[pages[0]].get("L") not in ("A","B"):
            continue
        if min(len(words[p]) for p in pages) < 30:
            continue
        if ord(h[pages[2]]["P"]) - ord(h[pages[1]]["P"]) == 1:
            continue
        result[q, sheet, h[pages[0]]["L"]] = pages
    return result


def vectors(pages):
    tokens = list(chain.from_iterable(pages.values()))
    popular = [g for g,_ in Counter(chain.from_iterable(tokens)).most_common(14)]
    markers = []
    for cut, size, limit in [(slice(1),1,8), (slice(-1,None),1,6), (slice(2),2,8),
                             (slice(-2,None),2,8), (slice(None),1,10)]:
        freq = Counter(w[cut] for w in tokens if len(w) >= size)
        markers.extend((cut, t) for t,_ in freq.most_common(limit))
    by_type = {w: [w.count(g)/len(w) for g in popular] +
               [float(w[c] == v) for c,v in markers] + [len(w)] for w in dict.fromkeys(tokens)}
    summary = {}
    for p, ws in pages.items():
        cols = zip(*(by_type[w] for w in ws))
        summary[p] = len(ws), [(sum(x),sum(a*a for a in x)) for x in cols]
    return summary


def metric(a,b):
    n, u = a
    m, v = b
    terms = []
    for (x,s), (y,t) in zip(u,v):
        var = (s+t)/(n+m) - ((x+y)/(n+m))**2
        if var > 1e-12:
            terms.append((x/n-y/m)**2/var)
    return 1000*(fmean(terms) - 1/n - 1/m)


def boot(values, seed=1488, draws=2000):
    r = random.Random(seed)
    means = sorted(fmean(r.choices(values,k=len(values))) for _ in range(draws))
    return means[int(draws*.025)], means[int(draws*.975)]


def synthetic(h, sheets, words, stream, loose):
    order = list(chain.from_iterable(sheets[k] for k in sorted(sheets)))
    if not loose:
        order.sort(key=lambda p:(h[p]["Q"], h[p]["P"]))
    source = cycle(stream)
    return {p: list(islice(source,len(words[p]))) for p in order}


def estimate(h, sheets, pages):
    stats = {}
    for lang in "AB":
        stats.update(vectors({p:pages[p] for k, ps in sheets.items() if k[2]==lang for p in ps}))
    def gap(p,q):
        return abs(ord(h[p]["P"])-ord(h[q]["P"]))
    def d(p,q):
        return metric(stats[p],stats[q])
    fit = defaultdict(list)
    for k,j in combinations(sheets,2):
        if k[0]==j[0] and k[2]==j[2]:
            for p,q in product(sheets[k],sheets[j]):
                fit[k[0],k[2]].append((gap(p,q),d(p,q)))
    rows = []
    for (q,s,lang), ps in sheets.items():
        training = fit[q,lang]
        if len({x for x,_ in training}) < 2:
            continue
        slope, base = linear_regression(*zip(*training))
        pairs = list(product(ps[:2],ps[2:]))
        observed = fmean(d(a,b) for a,b in pairs)
        distance = fmean(gap(a,b) for a,b in pairs)
        pred = base + slope*distance
        same = (d(*ps[:2])+d(*ps[2:]))/2 - (base+slope)
        rows.append((q,s,lang,observed,pred,distance,observed-pred,same))
    return rows


def main(data,out):
    h,words = read((data/ZL).read_text().splitlines())
    sheets = select(h,words)
    stream = [glyphs(w) for line in (data/TIMM).read_text().splitlines()
              if not line.startswith("#") for w in line.split() if re.fullmatch("[a-z]+",w)]
    out.mkdir(parents=True,exist_ok=True)
    overall = [["corpus","subset","eligible","sheets","cross","expected","gap","excess",
                "low","high","below","same"]]
    detail = [["corpus","quire","sheet","lang","cross","expected","gap","excess","same"]]
    print("Scribe controls carried as printed")
    for name in ("loose","binding","Voynich"):
        corpus = words if name=="Voynich" else synthetic(h,sheets,words,stream,name=="loose")
        entries = estimate(h,sheets,corpus)
        detail.extend([name,*r] for r in entries)
        for subset in ("A+B","A","B"):
            rows = [r for r in entries if r[2] in subset]
            residuals = [r[6] for r in rows]
            means = [fmean(r[j] for r in rows) for j in range(3,7)]
            overall.append([name,subset,len(sheets),len(rows),*means,*boot(residuals),
                            sum(x<0 for x in residuals),fmean(r[7] for r in rows)])
            if subset=="A+B":
                print(overall[-1],flush=True)
    for name, table in [("blind",overall),("blind_sheets",detail)]:
        with (out/(name+".csv")).open("w",newline="") as file:
            csv.writer(file,lineterminator="\n").writerows(table)


def toy(mutate):
    h,ws = read(["<f8r> <! $L=A>", "<f8r.1,@P0> a{b}.ckh<->[cth:sh],ol"])
    assert ws["f8r"] == [("a","b"), ("ckh",), ("cth",), ("o","l")]
    assert boot([4,4,4]) == (4,4)
    assert metric((2,[(2,2)]),(2,[(0,0)])) == (0 if mutate else 3000)
    headers = {}
    for i, p in enumerate(["f1r","f1v","f4r","f4v"]):
        headers[p] = dict(L="A",Q="A",F="a" if i<2 else "z",P="ABGH"[i],B="1")
    pages = {p:[("a",)]*30 for p in headers}
    assert len(select(headers,pages)) == 1
    headers["f4r"]["P"] = "C"
    assert not select(headers,pages)


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        main(*map(Path,sys.argv[1:]))
