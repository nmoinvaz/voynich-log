"""Build separate page inventories and check the position statistic on a tiny sample."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import lcm
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t824_gate as prev
from t824_audit import check_committed, scan

OUT = HERE.parent/"results/t826"
READINGS = ("ZL3b","IT2a")
require, table = prev.require, prev.table


def seed(rd,cell,stream,i):
    r = READINGS.index(rd)+1
    c = ("B","A").index(cell)+1
    return 826000000 + 100000*r + 10000*c + 1000*stream + i


def midpoint(j,n):
    require(0 <= j <= n-3, "window outside the line")
    return Fraction(2*j+3,2*n)


def inventories(sample):
    remaining = prev.repeated(sample.windows)
    types, positions = defaultdict(list),defaultdict(list)
    for (pg,line),(_,words,_) in sample.lines.items():
        if pg not in sample.pages:
            continue
        for j in range(len(words)-2):
            triple = tuple(words[j:j+3])
            key = pg,line,triple
            if key in remaining:
                remaining[key] -= 1
                types[pg].append(triple)
                positions[pg].append(midpoint(j,len(words)))
    require(all(v==0 for v in remaining.values()), "occurrence inventory")
    return {p:sorted(types[p]) for p in sorted(types)}, {p:sorted(positions[p]) for p in sorted(positions)}


class Design:
    def __init__(self,types,positions):
        self.groups, self.pages, self.labels = [],[],[]
        self.grid = lcm(*(u.denominator for us in positions.values() for u in us))
        self.coords = []
        self.single = set()
        self.mobile = 0
        self.exchangeable = 0
        for pg in sorted(types):
            strings = sorted(types[pg])
            coords = sorted(int(u*self.grid) for u in positions[pg])
            require(len(strings)==len(coords)>0,"page counts")
            start = len(self.pages)
            self.groups.append((start,coords))
            self.coords.extend(coords)
            self.labels.extend(strings)
            self.pages.extend([pg]*len(coords))
            if len(coords)==1:
                self.single.add(start)
            if len(set(coords))>1:
                self.mobile += len(coords)
                if len(set(strings))>1:
                    self.exchangeable += len(coords)
        self.kinds = sorted(set(self.labels))
        pairs = []
        for s in self.kinds:
            ids = [i for i,k in enumerate(self.labels) if k==s]
            flat = [(i,j) for i,j in combinations(ids,2) if self.pages[i]!=self.pages[j]]
            require(flat,"a string did not recur across pages")
            pairs.append(flat)
        scale = lcm(*map(len,pairs))
        self.edges = [(i,j,scale//len(group)) for group in pairs for i,j in group]
        self.weight = scale*len(pairs)
        self.denom = self.weight*self.grid
        require(sum(w for i,j,w in self.edges)==self.weight,"weights")

    def value(self,u):
        return sum(w*abs(u[i]-u[j]) for i,j,w in self.edges)

    def draw(self,rng):
        result = self.coords[:]
        for start,coords in self.groups:
            if len(coords)>1:
                shuffled = coords[:]
                rng.shuffle(shuffled)
                result[start:start+len(coords)] = shuffled
        return result

    def plant(self,rng,rate=.75):
        kept = [s for s in self.kinds if rng.random()<rate]
        shared = {s:rng.random() for s in kept}
        result = [None]*len(self.labels)
        for start,coords in self.groups:
            keys = []
            for i in range(start,start+len(coords)):
                s = self.labels[i]
                key = shared[s] if s in shared else rng.random()
                keys.append((key,rng.random(),i))
            for (_,_,i),u in zip(sorted(keys),coords):
                result[i] = u
        return result,len(shared)

    def validate(self,assignment):
        for start,coords in self.groups:
            require(sorted(assignment[start:start+len(coords)])==coords,"assignment changed a page")

    def coverage(self):
        both = [(i,j,w) for i,j,w in self.edges if i in self.single and j in self.single]
        fixed = Fraction(sum(w for i,j,w in both),self.weight)
        return [len(self.groups),len(self.labels),len(self.kinds),len(self.single),self.mobile,
                self.exchangeable,len(self.edges),len(both),str(fixed),str(1-fixed)]


def lower_tail(values,limit,mutate=""):
    return sum(z<limit if mutate=="ties" else z<=limit for z in values)


def test(model,assignment,seed_value,n):
    model.validate(assignment)
    target = model.value(assignment)
    rng = Random(seed_value)
    shuffled = [model.value(model.draw(rng)) for _ in range(n)]
    rank = 1+lower_tail(shuffled,target)
    return target,shuffled,rank


def reference(pages,labels,positions):
    means = []
    for label in sorted(set(labels)):
        ds = []
        for i,left in enumerate(labels):
            for j in range(i):
                if label==labels[j]==left and pages[i]!=pages[j]:
                    ds.append(abs(positions[i]-positions[j]))
        means.append(sum(ds)/len(ds))
    return sum(means)/len(means)


def toy(mutate=""):
    # Two copies of x on the first page must never be paired with each other.
    a,b,c = Fraction(1,4),Fraction(3,4),Fraction(1,2)
    types = {"p":"xxy","q":"xy","r":"x"}
    coords = {"p":[a,a,b],"q":[a,b],"r":[c]}
    model = Design(types,coords)
    require(midpoint(0,6)==a and midpoint(3,6)==b and midpoint(0,3)==c,"midpoints")
    if mutate=="weights":
        model.edges = [(i,j,1) for i,j,w in model.edges]
    dist = Counter()
    trial = Fraction(3,40)
    for parts in product(*(permutations(coords[p]) for p in "pqr")):
        u = sum(parts,())
        expected = reference("pppqqr","xxyxyx",u)
        observed = Fraction(model.value([int(v*model.grid) for v in u]),model.denom)
        require(observed==expected,"exact pair weighting")
        dist[observed] += 1
    require(sum(dist.values())==12 and dist[trial]==2,"complete toy distribution")
    require(lower_tail(dist.elements(),trial,mutate)==2,"inclusive lower tail")
    for i in range(20):
        model.validate(model.draw(Random(i)))
        model.validate(model.plant(Random(i))[0])
    # Assign one shared key to each string. With no ties across strings their ranks agree.
    twin = Design({"p":"xy","q":"xy"},{"p":[a,b],"q":[a,b]})
    for i in range(20):
        planted,n = twin.plant(Random(i),1)
        require(n==2 and twin.value(planted)==0,"shared ranks")
    fixed = Design({"p":"xy","q":"x","r":"y","s":"y"},
                   {"p":[a,b],"q":[a],"r":[b],"s":[b]})
    require(fixed.coverage()[-2:]==["1/6","5/6"],"singleton bound")
    return table("D permutations at_or_below",[(d,f,lower_tail(dist.elements(),d)) for d,f in sorted(dist.items())])


def prepare(dl):
    samples = check_committed(dl)
    expected = prev.read_json(prev.ROOT/"t805/score.json")["readings"]
    anchors,coverage,models = [],[],{}
    for cell in ("B","A","pooled"):
        a,b = (samples[rd,cell] for rd in READINGS)
        shared = None
        if cell!="pooled":
            common = scan(prev.repeated(a.windows),prev.repeated(b.windows))
            shared = sum(common.values())
            require(shared=={"B":89,"A":34}[cell],"shared slots")
        for rd in READINGS:
            sample = samples[rd,cell]
            reps = prev.repeated(sample.windows)
            x,d = sum(reps.values()),len(prev.strings(reps))
            if cell=="B":
                require(d==expected[rd]["R"]["D"],"distinct count")
            anchors.append([rd,cell,len(sample.pages),sum(sample.windows.values()),x,d,shared])
            if cell!="pooled":
                model = Design(*inventories(sample))
                require(len(model.labels)==x and len(model.kinds)==d,"frozen sample")
                models[rd,cell] = model
                coverage.append([rd,cell,*model.coverage()])
    return models,{"anchors":table("reading cell pages windows X distinct T824_shared",anchors),
                   "coverage":table("reading cell occupied_pages slots strings singleton_pages mobile_slots "
                                    "mobile_across_types pairs singleton_pairs fixed_weight variable_upper",coverage)}


if __name__=="__main__":
    opt = sys.argv[2].split("=")[-1] if len(sys.argv)>2 else ""
    checks = toy(opt)
    if opt:
        raise RuntimeError("mutation survived")
    models,results = prepare(Path(sys.argv[1]))
    results["toy"] = checks
    for name,blob in results.items():
        (OUT/(name+".csv")).write_bytes(blob)
        print(blob.decode(),end="")
