"""Rebuild the partner comparison with the reviewed page pool and binding curve."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations, cycle, islice, product
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1488_blind import TIMM, ZL, glyphs as units, metric, read, select, vectors

N = 2000
SEEDS = (21, 22, 23)


def template(lines):
    sizes, freq = [], Counter()
    active = False
    for line in lines:
        if re.match(r"<f\w+>\s+<!", line):
            active = "$L=B" in line
            if active:
                sizes.append([])
        m = re.match(r"<f\w+\.\d+\w*,.P[^>]*>\s*(.*)", line)
        if active and m:
            text = re.sub(r"<![^>]*>", "", m[1])
            text = re.sub(r"<[^>]*>", " ", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"@\d+;?", "?", re.sub("[{}]", "", text))
            parts = re.split(r"[.,\s]+", re.sub("[!%]", "", text))
            words = [w for w in parts if re.fullmatch("[a-z]+", w)]
            if words:
                sizes[-1].append(len(words))
                freq.update(words)
    bank, weights = zip(*freq.most_common(147))
    return [s for s in sizes if len(s) > 1], bank, list(accumulate(weights))


# The order of the local edit inventory determines the seeded draws.
EDITS = [x.split("/") for x in (
    "e/ee ee/e ee/eee ch/sh sh/ch k/t t/k a/o o/a ol/or or/ol al/ar ar/al ol/al or/ar "
    "dy$/y$ y$/dy$ aiin/ain ain/aiin ^o/^qo ^qo/^o ^/^o ^ch/^ ^/^ch ^/^l ch/che "
    "che/ch k/ckh t/cth y$/$ $/y$ d/l l/r r/l edy$/ey$ ey$/edy$ in$/r$ ^d/^ ^/^d "
    "^s/^ ^y/^ p/t f/k").split()]
ENDS = [("y","am"), ("in","m"), ("r","m"), ("l","m"), ("","g")]
CUTS = "aiin ain ar or al ol am dy s y".split()


def edit(r, word):
    marked = "^" + word + "$"
    for _ in range(8):
        a, b = r.choice(EDITS)
        at = [i for i in range(len(marked)) if marked.startswith(a, i)]
        if at:
            i = r.choice(at)
            changed = (marked[:i] + b + marked[i+len(a):])[1:-1]
            if changed != word and 1 <= len(changed) <= 12:
                return changed
    return word


def stylize(r, w, row, width, force):
    if force or r.random() > .5366996019084022:
        w = edit(r, w)
        if r.random() < .21820374076429747:
            w = edit(r, w)
    if row and r.random() < .626016378321292:
        last = row[-1][-1]
        if last == "y" and w.startswith("o"):
            w = "q" + w
        elif ((last in "rlns" and w.startswith("qo")) or
              (last in "rl" and w.startswith("d") and len(w) > 2)):
            w = w[1:]
    if not row and r.random() < .98:
        w = r.choice("dsyptoqk") + w[int(r.random() < .5 and len(w) > 2):]
    if len(row) + 1 == width and row and r.random() < .3466925582439685:
        for a, b in r.sample(ENDS, len(ENDS)):
            if w.endswith(a) and len(w) > len(a):
                w = w[:len(w)-len(a)] + b
                break
    if len(row) + 1 < width and len(w) >= 4 and r.random() < .23628795930373034:
        for c in r.sample(CUTS, len(CUTS)):
            if w.endswith(c) and len(w)-len(c) >= 2:
                return [w[:-len(c)], c]
    return [w]


def stream(pattern, seed):
    sizes, bank, weights = pattern
    above = .013301853025000561
    near = above + .058541988311086486
    local = near + .32892691907481036
    while True:
        r = random.Random(seed)
        previous = []
        for lengths in sizes:
            written, prior, cursor = [], [], None
            for width in lengths:
                row = []
                while len(row) < width:
                    u, force = r.random(), False
                    if (cursor is not None and cursor + 2 < len(written)
                            and r.random() < .3169532607899566):
                        cursor += 1
                        word = written[cursor]
                    elif prior and u < above:
                        pos = len(row) + r.choice([-1, 0, 0, 1])
                        word = prior[max(0, min(len(prior)-1, pos))]
                    elif row and u < near:
                        word = row[-1 if len(row) < 3 else -r.choice([1, 1, 2, 3])]
                        force = True
                    elif written and u < local:
                        cursor = max(0, len(written)-1-int(r.expovariate(1/60)))
                        word = written[cursor]
                    elif previous and r.random() < .8:
                        word = r.choice(previous)
                    else:
                        word = r.choices(bank, cum_weights=weights)[0]
                    pieces = stylize(r, word, row, width, force)
                    written.extend(pieces)
                    row.extend(pieces)
                    yield from map(units, pieces)
                prior = row
            previous = written
        seed += 1000


def interval(values):
    rng = random.Random(3)
    means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(N))
    def margin(p):
        width = math.sqrt(p*(1-p)/N)
        return (means[int(N*(p+width))]-means[int(N*(p-width))])/2
    return dict(low=means[int(.025*N)], high=means[int(.975*N)-1], low_se=margin(.025), high_se=margin(.975))


def nearest(pool, gap):
    return min(pool, key=lambda g: (abs(g-gap), g))


def write(path, rows):
    with path.open("w", newline="") as file:
        w = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:format(v,".10f") if isinstance(v,float) else v for k,v in row.items()})


def design(h, pages, sheets, strict):
    member = {p:key for key, ps in sheets.items() for p in ps}
    pool = defaultdict(list)
    for p in pages:
        pool[h[p]["Q"],h[p]["L"]].append(p)

    def gap(a,b):
        return abs(ord(h[a]["P"])-ord(h[b]["P"]))

    bins = defaultdict(lambda: defaultdict(list))
    extras = []
    for ql, ps in pool.items():
        for a,b in combinations(ps,2):
            if a in member and member[a] == member.get(b):
                continue
            if h[a].get("B") and h[a]["B"] == h[b].get("B"):
                extras.append(dict(quire=ql[0],lang=ql[1],sheet=h[a]["B"],a=a,b=b,gap=gap(a,b)))
                if strict:
                    continue
            bins[ql][gap(a,b)].append((a,b))
    comparisons = []
    for (q,s,l), ps in sheets.items():
        pool = bins[q,l]
        for relation, pairs in [("cross",product(ps[:2],ps[2:])),("same",[ps[:2],ps[2:]])]:
            for a,b in pairs:
                requested = gap(a,b) if relation=="cross" else 1
                used = nearest(pool,requested) if pool else None
                comparisons.append(dict(quire=q,sheet=s,lang=l,relation=relation,a=a,b=b,
                                        gap=requested,used=used,pairs=len(pool[used]) if pool else 0))
    return bins, comparisons, extras


def score(name, h, pages, corpus, bins, comparisons):
    stats = {}
    for l in "AB":
        stats.update(vectors({p:corpus[p] for p in pages if h[p]["L"]==l}))
    def d(a,b):
        return metric(stats[a],stats[b])
    curve = {(q,l,g): fmean(d(a,b) for a,b in pairs)
             for (q,l), buckets in bins.items() for g,pairs in buckets.items()}
    group = defaultdict(lambda: defaultdict(list))
    for c in comparisons:
        if c["used"] is None:
            continue
        q,s,l = c["quire"], c["sheet"], c["lang"]
        value = d(c["a"],c["b"])
        base = curve[q,l,c["used"]]
        group[q,s,l][c["relation"]].append((value,base,c["gap"]))
    rows = []
    for (q,s,l), pairs in group.items():
        cross, pred, gap = map(fmean,zip(*pairs["cross"]))
        rows.append(dict(text=name,quire=q,sheet=s,lang=l,cross=cross,pred=pred,gap=gap,
                         excess=cross-pred,same=fmean(a-b for a,b,_ in pairs["same"])))
    summaries = []
    for subset in ("A+B","A","B"):
        sub = [r for r in rows if r["lang"] in subset]
        x = [r["excess"] for r in sub]
        means = {k:fmean(r[k] for r in sub) for k in ("cross","pred","gap","excess","same")}
        summaries.append(dict(text=name,subset=subset,n=len(sub),**means,**interval(x),
                              below=sum(v<0 for v in x),total=len(x)))
    return summaries, rows


def book(h, pages, sheets):
    qorder = list(dict.fromkeys(h[p]["Q"] for p in pages))
    placements = {p:(s,i) for (_,s,_), ps in sheets.items() for i,p in enumerate(ps)}
    def key(p):
        return qorder.index(h[p]["Q"]), *placements.get(p,(0,ord(h[p]["P"])))
    return {"loose":sorted(pages,key=key),"binding":list(pages)}


def controls(h,pages,sheets,pattern,timm):
    orders = book(h,pages,sheets)
    for name, order in orders.items():
        source = cycle(timm)
        yield "Timm."+name, {p:list(islice(source,len(pages[p]))) for p in order}
    for seed in SEEDS:
        for name, order in orders.items():
            sources = {"A":stream(pattern,seed),"B":stream(pattern,seed+100)}
            yield str(seed)+"."+name, {p:list(islice(sources[h[p]["L"]],len(pages[p]))) for p in order}


def run(data,out):
    raw = (data/ZL).read_bytes()
    pattern = template(raw.decode("latin-1").splitlines())
    timm = [units("".join(units(w))) for line in (data/TIMM).read_text().splitlines()
            if not line.startswith("#") for w in line.split()]
    for mode in ("keep","delete","strict"):
        h, words = read(raw.decode().splitlines(), mode!="delete")
        sheets = select(h,{p:words[p] for p in h if p in words})
        pages = {p:ws for p,ws in words.items() if len(ws)>=30 and h[p].get("L") in ("A","B")}
        bins, pairs, extras = design(h,pages,sheets,mode=="strict")
        if mode=="keep":
            write(out/"extra_pairs.csv",extras)
        write(out/(mode+"_pairs.csv"),pairs)
        summaries, details = [], []
        passed = True
        for name, corpus in controls(h,pages,sheets,pattern,timm):
            result, rows = score(name,h,pages,corpus,bins,pairs)
            summaries.extend(result)
            details.extend(rows)
            r = result[0]
            passed &= r["high"]<0 if name.endswith("loose") else r["low"]<=0<=r["high"]
        print(mode,len(pages),len(sheets),"extras",len(extras),"controls",passed,flush=True)
        result, rows = score("Voynich",h,pages,pages,bins,pairs)
        print(result[0],flush=True)
        write(out/(mode+"_scores.csv"),result+summaries)
        write(out/(mode+"_sheets.csv"),rows+details)


def toy(mutate):
    assert nearest({1:0,5:0},3) == (5 if mutate else 1)
    assert nearest({2:1},7) == 2
    assert interval([1,1,1]) == dict(low=1,high=1,low_se=0,high_se=0)
    rng = random.Random(3)
    draws = sorted(sum(rng.choices(range(101), k=101))/101 for _ in range(N))
    ci = interval(list(range(101)))
    assert ci["low"] == draws[50] and ci["high"] == draws[1949]
    ps = ["a","b","c","d","e","f"]
    h = {p:dict(Q="A",B="1" if p<"e" else "2",L="A",P=p) for p in ps}
    sheets = {("A",1,"A"):ps[:4]}
    for strict in (False,True):
        bins, pairs, extras = design(h,ps,sheets,strict)
        assert len(extras)==1 and len(pairs)==6
        assert sum(map(len,bins["A","A"].values()))==9-int(strict)
    pat = ([[3,3]],["o"],[1])
    assert len(list(islice(stream(pat,21),8)))==8


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        run(*map(Path,sys.argv[1:]))
