"""Reproduce the original line selection and check possible number swaps."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from heapq import nsmallest
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t654_endpoints as prior
from t824_gate import require, table

gc = prior.gc
OUT = HERE.parent/"results/t832"
READINGS = ("ZL3b","IT2a","GC2a")


def glyphs(tokens, mapping):
    text = "".join(gc.iv.eva_word(t,mapping) if mapping else "".join(t) for t in tokens)
    result = []
    for piece in re.findall(r"@\d+;|[a-z]+|.",text):
        if re.fullmatch("[a-z]+",piece):
            result.extend(gc.shares.old.vx.glyphs(piece))
        else:
            result.append(piece)
    return tuple(result)


def inventory(repo,dl):
    gc.shares.old.vx.setup(repo,dl)
    pool = gc.mapping.tables()["GC"]
    gc.fixture(pool)
    data,openings,sources = {},{},[]
    for rd in READINGS:
        path = (dl/"ivtff" if rd=="GC2a" else repo/"voynich_20261028/data")/(rd+"-n.txt")
        conv = pool if rd=="GC2a" else None
        headers,loci = gc.iv.read(path)
        if rd=="ZL3b":
            language = {p:h["L"] for p,h in headers.items() if h.get("L") in ("A","B")}
        streams = defaultdict(list)
        words = {}
        for loc in loci:
            p = loc["page"]
            if p not in language or not loc["ltype"].startswith("P"):
                continue
            key = p,loc["num"]
            streams[key].append(glyphs(loc["toks"],conv))
            words[key] = tuple(prior.old.opening(gc.iv.eva_word(t,conv) if conv else "".join(t))
                               for t in loc["toks"])
        data[rd] = dict(streams)
        openings[rd] = {k:v for k,v in words.items() if len(streams[k])==1}
        sources.append([rd,len(streams),sum(len(v)>1 for v in streams.values()),sha256(path.read_bytes()).hexdigest()])
    groups = {}
    for k in openings["ZL3b"]:
        seq = [openings[rd].get(k) for rd in READINGS]
        if prior.included(seq):
            groups[k] = "kept"
        elif prior.readable(seq,0) and prior.readable(seq,-1):
            groups[k] = "excluded_readable"
        else:
            groups[k] = "excluded_other"
    selection = []
    for lg,expected in [("A",(1557,808,749,633)),("B",(2467,1068,1399,1272))]:
        c = Counter(v for k,v in groups.items() if language[k[0]]==lg)
        n = sum(c.values())
        got = n,c["kept"],n-c["kept"],c["excluded_readable"]
        require(got==expected,"selection "+lg+" "+str(got))
        selection.append([lg,*got])
    return data,language,groups,{
        "sources":table("reading unique_ids duplicate_ids sha256",sources),
        "selection":table("section total T653_kept T654_excluded T654_readable_ends",selection)}


def coverage(a,b):
    result = {}
    for key in sorted(a.keys() | b.keys()):
        x,y = a.get(key,[]),b.get(key,[])
        if len(x)>1 or len(y)>1:
            result[key] = "duplicate"
        elif not x or not y:
            result[key] = "missing"
        elif min(len(x[0]),len(y[0]))<15:
            result[key] = "short"
        else:
            result[key] = "eligible"
    return result


def pattern(a):
    # Each bit identifies one row of the edit table with a matching glyph.
    mask = defaultdict(int)
    for j,symbol in enumerate(a):
        mask[symbol] |= 1<<j
    return len(a),dict(mask)


def distance(compiled,b):
    # Bit-parallel unit-cost Levenshtein recurrence.
    n,mask = compiled
    if not n:
        return len(b)
    last = 1<<(n-1)
    up,down,score = -1,0,n
    for symbol in b:
        eq = mask.get(symbol,0)
        v = eq | down
        h = (((eq & up)+up)^up) | eq
        plus = down | ~(h | up)
        minus = up & h
        score += bool(plus & last)-bool(minus & last)
        plus = (plus<<1) | 1
        up = (minus<<1) | ~(v | plus)
        down = plus & v
    return score


def matrix(left,right):
    rows = []
    for a in left:
        compiled = pattern(a)
        rows.append([F(distance(compiled,b),max(len(a),len(b))) for b in right])
    return rows


def matches(keys,mat):
    if len(keys)<2:
        return {}
    def two(row):
        return nsmallest(2,((v,i) for i,v in enumerate(row)))
    cols = [two(col) for col in zip(*mat)]
    found = {}
    for i,row in enumerate(mat):
        (best,j),(nextrow,_) = two(row)
        (reverse,back),(nextcol,_) = cols[j]
        if (j!=i and back==i and best<=F(1,10) and row[i]>=F(3,10)
                and min(nextrow-best,nextcol-reverse)>=F(3,20)):
            found[keys[i]] = (keys[j],row[i],best,nextrow-best,nextcol-reverse)
    return found


def pages_of(source,eligible):
    pages = defaultdict(list)
    for k in source:
        if k in eligible:
            pages[k[0]].append(k)
    return dict(pages)


def toy(mutation):
    from t383_explore import lev
    rng = Random(832)
    for n in (0,1,7,15,31,32,63,64,65,93):
        for _ in range(10):
            x = rng.choices("abcd",k=n)
            y = rng.choices("abcd",k=rng.randrange(96))
            require(distance(pattern(x),y)==lev(x,y),"edit reference")
    require(glyphs([("c","h"),("@123;","?","y")],None)==("ch","@123;","?","y"),"unit codes")
    left = {0:["a"*20],1:["b"*20],2:["c"*20],3:["x"*14],4:["y"*20],5:["q"*20,"z"*20]}
    right = {0:["b"*20],1:["a"*20],2:["c"*20],3:["x"*14],5:["z"*20]}
    require(list(coverage(left,right).values())==["eligible"]*3+["short","missing","duplicate"],"coverage")
    test = matrix([left[i][0] for i in range(3)],[right[i][0] for i in range(3)])
    found = matches([0,1,2],test)
    require({k:r[0] for k,r in found.items()}==({} if mutation=="swap" else {0:1,1:0}),"known swap")
    require(not matches([0,1],[[0,0],[0,0]]) and not matches([0],[[0]]),"tied and single")
    edge = [[F(3,10),F(1,10),F(1,4)],[1,F(1,4),0],[0,1,1]]
    require(0 in matches([0,1,2],edge),"inclusive bars")
    edge[1][1] = F(24,100)
    require(0 not in matches([0,1,2],edge),"reverse margin")
    return table("fixture result",[(case,"pass") for case in
                 ("100_edit_tables","atomic_units","coverage","swap","ties_and_single","inclusive_limits","reverse_margin")])


def controls(source,index):
    keys = [k for k,v in source.items() if len(v)==1 and len(v[0])>=15]
    pages = pages_of(source,set(keys))
    original = {k:source[k][0] for k in keys}
    edges = [(a,b) for group in pages.values() for a,b in zip(group,group[1:])]
    alphabet = sorted({g for line in original.values() for g in line})
    choices = {g:[x for x in alphabet if x!=g] for g in alphabet}
    slots = [(k,j) for k,line in original.items() for j in range(len(line))]
    target = round(.05*len(keys)/2)
    rows = []
    for trial in range(21):
        seed = 8320000+100*index+trial
        rng = Random(seed)
        noisy = {k:list(seq) for k,seq in original.items()}
        swapped = {}
        changes = round(.03*len(slots)) if trial else 0
        if trial:
            for k,j in rng.sample(slots,changes):
                noisy[k][j] = rng.choice(choices[noisy[k][j]])
            shuffled = edges[:]
            rng.shuffle(shuffled)
            for a,b in shuffled:
                if a not in swapped and b not in swapped:
                    swapped[a],swapped[b] = b,a
                if len(swapped)==2*target:
                    break
            require(len(swapped)==2*target,"plant size")
        neg,hits = {},{}
        for ids in pages.values():
            m = matrix([original[k] for k in ids],[noisy[k] for k in ids])
            if not trial:
                require(all(row[i]==0 for i,row in enumerate(m)),"self distance")
            neg.update(matches(ids,m))
            if any(k in swapped for k in ids):
                order = [ids.index(swapped.get(k,k)) for k in ids]
                hits.update(matches(ids,[[row[j] for j in order] for row in m]))
            else:
                hits.update({k:neg[k] for k in ids if k in neg})
        if not trial:
            require(not neg,"self identity")
        recovered = sum(k in hits and hits[k][0]==v for k,v in swapped.items())
        false = len(hits.keys()-swapped.keys())
        joint = 10*recovered>=9*len(swapped) and 100*false<=len(keys)-len(swapped)
        rows.append([trial,seed,len(keys),changes,len(swapped),recovered,false,len(neg),
                     int(joint),int(100*len(neg)<=len(keys))])
    return rows


def gate(repo,dl):
    results = {"toy":toy("")}
    inputs,_,_,anchors = inventory(repo,dl)
    results.update(anchors)
    rows,summary = [],[]
    for i,rd in enumerate(READINGS,1):
        trials = controls(inputs[rd],i)
        rows.extend([[rd,*r] for r in trials])
        plant,noise = (sum(r[col] for r in trials[1:]) for col in (-2,-1))
        summary.append([rd,plant,noise,"pass" if min(plant,noise)>=18 else "fail"])
        print(summary[-1],flush=True)
    results["trials"] = table("reading trial seed eligible substitutions planted exact false noise_flags plant_pass noise_pass",rows)
    results["gate"] = table("reading plant_passes noise_passes gate",summary)
    return results


if __name__=="__main__":
    if "--mutate=swap" in sys.argv:
        toy("swap")
        raise RuntimeError("broken fixture accepted")
    output = gate(Path(sys.argv[1]),Path(sys.argv[4]))
    for name,blob in output.items():
        path = OUT/(name+".csv")
        if "--verify" in sys.argv:
            require(path.read_bytes()==blob,"replay "+name)
        else:
            path.write_bytes(blob)
