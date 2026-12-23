"""Reconstruct the one-off comparison and its two sets of controls."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
from statistics import mean, median, stdev

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1503_blind import Pool, KEYS, parse, profiles, singles

SOURCE = "ivtff/ZL3b-n.txt"


def read(lines,retain=True):
    headers,seen = {},set()
    label, running, loci = [],[],[]
    for line in lines:
        h = re.match(r"<(f\w+)>\s+<!(.*)>",line)
        if h:
            headers[h[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)",h[2])).get("I","?")
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&-]?([LP]\w?)>\s*(.*)",line)
        if not m:
            continue
        page,num,kind,s = m.groups()
        sec = headers.get(page,"?")
        s = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]",r"\1",s.replace("<->","."))
        s = re.sub(r"\{([^}]*)\}",r"\1" if retain else "",re.sub(r"<[^>]*>","",s))
        words = [tuple(re.findall("c[ktpf]h|[cs]h|[a-z]",w)) if re.fullmatch("[a-z]+",w) else None
                 for w in s.strip().replace(",","").split(".") if w]
        if kind.startswith("L"):
            if words and all(words):
                label.extend((sec,w) for w in words)
                loci.append((page+"."+num,sec,kind,len(words)))
        elif sec=="H" and page not in seen:
            seen.add(page)
            running.extend((sec,w) for w in words[1:] if w)
            if words and words[0]:
                running.append(("first",words[0]))
        else:
            running.extend((sec,w) for w in words if w)
    return label,running,loci


def entropy(ws):
    seq = list(chain.from_iterable(w+(None,) for w in ws))
    def h(counts):
        n = len(seq)-1
        return -sum((v/n)*math.log2(v/n) for v in counts.values())
    return h(Counter(zip(seq,seq[1:])))-h(Counter(seq[:-1]))


def tv(counts,ref):
    a,b = sum(counts.values()),sum(ref.values())
    return sum(abs(counts[k]/a-ref[k]/b) for k in set(counts)|set(ref))/2


def qse(xs,p):
    n = len(xs)
    width = math.sqrt(p*(1-p)/n)
    return (xs[min(n-1,int(n*(p+width)))]-xs[max(0,int(n*(p-width)))])/2


def tail(key,x,xs):
    high = (1+sum(v>=x-1e-12 for v in xs))/(1+len(xs))
    low = (1+sum(v<=x+1e-12 for v in xs))/(1+len(xs))
    return high if key=="edge_tv" else min(1.,2*min(high,low))


def save(path,table):
    with path.open("w",newline="") as file:
        csv.writer(file,lineterminator="\n").writerows(table)


class Results:
    def __init__(self):
        self.rows = {}

    def put(self,key,value,se=0,draws=0):
        assert key not in self.rows,key
        if isinstance(value,bool):
            value = str(value).lower()
        self.rows[key] = (value,se,draws)

    def save(self,path):
        save(path,[("name","value","se","draws")]+[(k,*v) for k,v in sorted(self.rows.items())])


class Comparison:
    def __init__(self,pool,sampling,seed,cutseed):
        self.pool = pool
        self.sampling = sampling
        r = random.Random(seed)
        self.haps = []
        stats = []
        for _ in range(1000):
            held = Counter(sampling(r))
            ws = singles(held)
            self.haps.append(ws)
            stats.append(pool.full(ws,held))
        self.sizes = sorted(map(len,self.haps))
        self.m = self.sizes[0]
        self.refs = profiles(list(chain.from_iterable(self.haps)))
        rng = random.Random(cutseed)
        for row,ws in zip(stats,self.haps):
            row.update(self.trim(ws,rng))
        self.dist = {key:sorted(row[key] for row in stats) for key in KEYS}

    def trim(self,ws,r):
        part = r.sample(ws,min(self.m,len(ws)))
        a,b = profiles(part)
        return dict(edge_tv=tv(a,self.refs[0])+tv(b,self.refs[1]),h2=entropy(part))

    def score(self,ws,held,seed):
        rng = random.Random(seed)
        row = self.pool.full(ws,held)
        cuts = [self.trim(ws,rng) for _ in range(30)]
        errors = {}
        for k in cuts[0]:
            values = [s[k] for s in cuts]
            row[k] = mean(values)
            errors[k] = stdev(values)/math.sqrt(len(values))
        return row,errors

    def report(self,res,prefix,ws,seed,plant=False,power=False):
        row,errors = self.score(ws,Counter(ws) if plant else {},seed)
        different = []
        for k in KEYS:
            name = prefix+"."+k+"."
            xs = self.dist[k]
            p = tail(k,row[k],xs)
            se = errors.get(k,0)
            if plant or power:
                se = math.hypot(se,stdev(xs))
            res.put(name+"value",row[k],se,1 if plant or power else 30 if se else 0)
            res.put(name+"p",p,0,len(xs))
            if p < (.05 if plant else .01):
                different.append(k)
            if not power:
                for f,q,y in [("median",.5,median(xs)),("lo",.025,xs[25]),("hi",.975,xs[975])]:
                    res.put(name+f,y,qse(xs,q),len(xs))
        return different

    def calibrate(self,n,seed):
        rng = random.Random(seed)
        hits = Counter()
        for _ in range(n):
            held = Counter(self.sampling(rng))
            row,_ = self.score(singles(held),held,rng.random())
            for k in KEYS:
                hits[k] += tail(k,row[k],self.dist[k])<.05
        return hits


def controls(test,labels,res):
    pool = test.pool
    ws = singles(labels)
    n,N = sum(labels.values()),len(pool.words)
    rng = random.Random(6042)
    power = {"glyphs_shuffled_in_word":[tuple(rng.sample(w,len(w))) for w in ws],
             "last_glyph_dropped":[w[:-1] for w in ws if len(w)>1]}
    for v,reps,base in [(1,200,"controls_v1"),(2,1000,"controls")]:
        if v==2:
            res.put(base+".version","v2")
        hits = test.calibrate(reps,6041 if v==1 else 6141)
        ok = True
        for k in KEYS:
            stem = base+".calibration."+k+"."
            passed = .02<=hits[k]/reps<=.08
            res.put(stem+"hits",hits[k],0,reps)
            res.put(stem+"of",reps)
            res.put(stem+"passed",passed)
            ok &= passed
        plant = pool.plant(v,labels)
        se = 0
        if v==2:
            probs = [c*(n/N)*(1-(n-1)/(N-1))**(c-1) for w,c in pool.freq.items() if labels[w]<2]
            se = math.sqrt(sum(p*(1-p) for p in probs))
        res.put(base+".planted.replaced",len(plant),se,int(v==2))
        diff = test.report(res,base+".planted.measures",plant,6040,plant=True)
        for i,k in enumerate(diff):
            res.put(base+".planted.differ_at_05."+str(i),k)
        res.put(base+".planted.differences",len(diff))
        res.put(base+".planted.passed",len(diff)<=1)
        for name,types in power.items():
            test.report(res,base+".power_not_a_gate."+name,list(dict.fromkeys(types)),6043,power=True)
        res.put(base+".cut_size",test.m)
        ok &= len(diff)<=1
        res.put(base+".gate",ok)
        print(base,hits,len(plant),diff,ok,flush=True)
    return ok


def labels_result(test,words,res,section=False):
    name = "t604_explore" if section else "t604"
    ws = singles(Counter(words))
    res.put(name+".tokens",len(words))
    res.put(name+".label_oneoffs",len(ws))
    res.put(name+".null_oneoff_median",median(test.sizes),qse(test.sizes,.5),1000)
    res.put(name+(".cut" if section else ".cut_size"),test.m)
    diff = test.report(res,name+".labels",ws,6053 if section else 6044)
    if section:
        return
    for i,k in enumerate(diff):
        res.put("t604.differ_at_01."+str(i),k)
    res.put("t604.verdict","refuted" if len(diff)>1 else "undecided" if diff else "favored")
    cards = [profiles(h) for h in test.haps]
    for j,(side,c) in enumerate(zip(("first","last"),profiles(ws))):
        ref = test.refs[j]
        values = sorted(tv(pair[j],ref) for pair in cards)
        res.put("t604.components."+side+"_tv",tv(c,ref),stdev(values)/math.sqrt(1000),1000)
        res.put("t604.components.null_"+side+"_tv",median(values),qse(values,.5),1000)
        for i,(g,_) in enumerate((ref+c).most_common(12)):
            stem = f"t604.glyph_shares.{side}.{i}."
            res.put(stem+"0",g)
            res.put(stem+"1",c[g]/len(ws))
            p = ref[g]/sum(ref.values())
            spread = stdev((a[j][g]-p*len(h)) for a,h in zip(cards,test.haps))
            res.put(stem+"2",p,spread*math.sqrt(1000)/sum(ref.values()),1000)
    for i,(k,v) in enumerate(sorted(Counter(map(len,ws)).items())):
        res.put(f"t604.length_dist.labels.{i}.0",k)
        res.put(f"t604.length_dist.labels.{i}.1",v)
    freq = Counter(map(len,chain.from_iterable(test.haps)))
    per = [Counter(map(len,row)) for row in test.haps]
    for i,k in enumerate(sorted(freq)):
        p = freq[k]/sum(freq.values())
        spread = stdev(a[k]-p*len(h) for a,h in zip(per,test.haps))
        res.put(f"t604.length_dist.null_mean_share.{i}.0",k)
        res.put(f"t604.length_dist.null_mean_share.{i}.1",p,spread*math.sqrt(1000)/sum(freq.values()),1000)


def sections(labels,running,pool,res):
    book = defaultdict(list)
    lab = defaultdict(list)
    for s,w in running:
        book[s].append(w)
    for s,w in labels:
        lab[s].append(w)
    secs = [s for s in sorted(lab,key=lambda s:-len(lab[s])) if len(book[s])>=5*len(lab[s])]
    def sampler(r):
        return [w for s in secs for w in r.sample(book[s],len(lab[s]))]
    test = Comparison(pool,sampler,6051,6052)
    for s in secs:
        res.put("t604_explore.sections."+s,len(lab[s]))
    for s in ("Z","A"):
        res.put("diagnosis.excluded."+s,len(lab[s]))
    hits = test.calibrate(300,6054)
    for k in KEYS:
        res.put("t604_explore.calibration_p05_of_300."+k,hits[k],0,300)
    labels_result(test,[w for s in secs for w in lab[s]],res,True)
    for s in secs:
        if len(lab[s])<150:
            continue
        prefix = "t604_explore.per_section."+s+"."
        refs,sizes = [],[]
        r = random.Random(6055)
        for _ in range(500):
            c = Counter(r.sample(book[s],len(lab[s])))
            ws = singles(c)
            sizes.append(len(ws))
            refs.append(pool.full(ws,c))
        ws = singles(Counter(lab[s]))
        res.put(prefix+"label_tokens",len(lab[s]))
        res.put(prefix+"label_oneoffs",len(ws))
        res.put(prefix+"null_oneoff_median",median(sizes),qse(sorted(sizes),.5),500)
        for k,x in pool.full(ws,{}).items():
            vs = sorted(a[k] for a in refs)
            res.put(prefix+k+".value",x)
            res.put(prefix+k+".null_median",median(vs),qse(vs,.5),500)
            res.put(prefix+k+".p",tail(k,x,vs),0,500)


def diagnosis(test,n,res):
    pool = test.pool
    N = len(pool.words)
    res.put("diagnosis.null_mean",mean(test.sizes),stdev(test.sizes)/math.sqrt(1000),1000)
    r = random.Random(599)
    sizes = sorted(len(pool.draw(r,n)[0]) for _ in range(1000))
    res.put("diagnosis.T599",median(sizes)/n,qse(sizes,.5)/n,1000)
    r = random.Random(8000)
    hits = 0
    for _ in range(2000):
        ws,_ = pool.draw(r,n)
        x = sum(pool.freq[w]>1 for w in ws)/len(ws)
        hits += tail("found",x,test.dist["found"])<.05
    res.put("diagnosis.calibration",hits/2000,0,2000)
    r = random.Random(1)
    found = []
    for _ in range(30):
        chosen = set()
        while len(chosen)<462:
            w = r.choice(pool.words)
            if w not in chosen and r.random()<(1-(n-1)/N)**(pool.freq[w]-1):
                chosen.add(w)
        found.append(sum(pool.freq[w]>1 for w in chosen)/462)
    res.put("diagnosis.forced",mean(found),stdev(found)/math.sqrt(30),30)
    for exact in (False,True):
        def weight(c):
            factor = (math.prod((N-n-i)/(N-1-i) for i in range(c-1)) if exact
                      else (1-(n-1)/(N-1))**(c-1))
            return c*n/N*factor
        counts = Counter(pool.freq.values())
        total = sum(weight(c)*f for c,f in counts.items())
        name = "hypergeometric" if exact else "approx"
        res.put("diagnosis."+name+"_size",total)
        res.put("diagnosis."+name+"_found",1-counts[1]*n/N/total)
    res.put("diagnosis.outside",sum(math.comb(200,i)*.05**i*.95**(200-i)
                                    for i in range(201) if i<4 or i>16))


def main(data,out,tag):
    lines = (data/SOURCE).read_text().splitlines()
    labels,running,loci = read(lines)
    words = [w for _,w in labels]
    n = len(labels)
    pool = Pool([w for _,w in running])
    if tag=="0":
        save(out/"loci.csv",[("locus","section","kind","tokens"),*loci])
        delta = [("rule","label_tokens","singletons","running")]
        for rule,lab,run in [("keep",labels,running),("delete",*read(lines,False)[:2])]:
            delta.append((rule,len(lab),len(singles(Counter(labword for _,labword in lab))),len(run)))
        save(out/"loaders.csv",delta)
        adjusted = {(i,t):len(ws) for i,_,t,ws in parse(lines)
                    if re.fullmatch(r"f\d+[rv]\d?\.\d+",i)}
        print("parse counts",delta,"blind restricted",
              [sum(v for (i,t),v in adjusted.items() if t==kind) for kind in "LP"],flush=True)
    res = Results()
    res.put("corpus.pool",len(running))
    res.put("corpus.share",len(singles(Counter(words)))/n)
    test = Comparison(pool,lambda r:r.sample(pool.words,n),605,6050)
    print("null",n,len(running),test.m,median(test.sizes),flush=True)
    ok = controls(test,Counter(words),res)
    if ok:
        labels_result(test,words,res)
        sections(labels,running,pool,res)
    if tag=="0":
        diagnosis(test,n,res)
    res.save(out/("draws_"+tag+".csv"))


def toy(mutate):
    rows = ["<f1r> <! $I=H>","<f1r.1,+P0> a.b.c","<f1r.2,+L0> ch,or",
            "<f1r.3b,+L0> ax","<f1r.4,+L0> a.?"]
    lab,run,loci = read(rows)
    assert len(loci)==1 and lab==[("H",("ch","o","r"))]
    assert run[-1]==("first",("a",))
    assert entropy([("a",),("a",)])==0
    assert tv(Counter("ab"),Counter("aa"))==.5
    assert tail("found",1,[2,3,4])==(.25 if mutate else .5)
    assert tail("edge_tv",1,[1-1e-13,0,0])==.5


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        toy(sys.argv[1]=="--mutate")
    else:
        main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
