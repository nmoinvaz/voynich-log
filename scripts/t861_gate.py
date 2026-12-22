"""Freeze the clock layout and test the terminal-glyph statistic on permutations."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t542_ring_angle as prior
from t824_gate import require, table

ROOT = HERE.parent / "results"
OUT = ROOT / "t861"


def save(name, header, rows, check=False):
    data = table(header, rows)
    path = OUT / (name+".csv")
    if check or "--verify" in sys.argv:
        require(path.read_bytes()==data, "replay " + name)
    else:
        path.write_bytes(data)


def rng(arm, trial, purpose):
    return np.random.default_rng([861,arm,trial,purpose])


def order(ids, angles):
    return sorted(range(len(ids)), key=lambda i:(angles[i],int(ids[i].split(".")[1])))


def geometry(mask):
    rank = {i:j for j,i in enumerate(i for i,yes in enumerate(mask) if yes)}
    links = []
    for i in range(len(mask)):
        j = (i+1)%len(mask)
        if "--mutate=wrap" in sys.argv and j==0:
            continue
        if i in rank and j in rank:
            links.append((rank[i],rank[j]))
    return links


def expected(values, links):
    n = len(values)
    if n<2:
        return Fraction()
    pairs = sum(v*(v-1) for v in Counter(values).values())
    return Fraction(pairs*len(links), n*(n-1))


def inventory(dl, check=False):
    path = dl / "ivtff/ZL3b-n.txt"
    rings,_,_,info = prior.read_file(path)
    archive = (ROOT/"t527/controls.md").read_text()
    reference = re.findall(r"^\| (f\w+) \| (\w+) \| (\d+) \| (\d+) \|",archive,re.M)
    actual = [(r["pg"],r["type"],str(r["n"]),str(r["W"].count(None))) for r in rings]
    require(actual==reference and len(actual)==32, "T527 structure")
    original = prior.t527.get_rings(path,set(info))
    require([(p,t,[i for i,_ in records]) for p,t,records in original]==
            [(r["pg"],r["type"],r["ids"]) for r in rings], "ring IDs")
    rows, slots, margins, result = [], [], [], []
    for k,r in enumerate(rings,1):
        ix = order(r["ids"],r["ang"])
        mask = [r["W"][i] is not None for i in ix]
        links = geometry(mask)
        counts = Counter(w[-1][-1] for w in r["W"] if w is not None)
        alphabet = sorted(counts)
        values = np.repeat(np.arange(len(alphabet)),[counts[c] for c in alphabet])
        require(len(values)==sum(mask), "mask")
        rows.append([k,r["pg"],r["type"],len(mask),sum(mask),len(links)])
        for j,i in enumerate(ix):
            slots.append([k,j+1,r["ids"][i],r["ang"][i],int(mask[j])])
        margins.extend([k,c,counts[c]] for c in alphabet)
        # The controls receive only grouped values and the fixed geometry.
        observed = None
        if check:
            observed = np.array([alphabet.index(r["W"][i][-1][-1]) for i in ix if r["W"][i]])
        result.append((values,links,observed))
    require(len(slots)==363 and sum(r[-1] for r in slots)==355, "label count")
    save("source","file sha256",[[path.name,sha256(path.read_bytes()).hexdigest()]],check)
    save("inventory","ring page type labels readable edges",rows,check)
    save("slots","ring order locus angle readable",slots,check)
    save("margins","ring final count",margins,check)
    return result


def hits(values, links):
    return sum(int(values[a]==values[b]) for a,b in links)


def shuffled(data, n, random):
    scores = np.zeros(n,dtype=int)
    for values,links,_ in data:
        if links:
            a,b = np.array(links).T
            perm = random.permuted(np.broadcast_to(values,(n,len(values))),axis=1)
            scores += (perm[:,a]==perm[:,b]).sum(axis=1)
    return scores


def upper(scores, value):
    return (1+int((scores>=value).sum()))/(len(scores)+1)


def generate(data, random, plant):
    selected = set(random.choice(len(data),16,replace=False)) if plant else set()
    total = 0
    for j,(values,links,actual) in enumerate(data):
        require(actual is None,"gate saw ordered data")
        if j in selected and len(values):
            blocks = random.permutation(np.unique(values))
            seq = np.repeat(blocks,np.bincount(values)[blocks])
            seq = np.roll(seq,int(random.integers(len(values))))
        else:
            seq = random.permutation(values)
        require(np.array_equal(np.sort(seq),values),"glyph margin")
        total += hits(seq,links)
    return total


def toy():
    require(order(["p.10","p.9","p.4"],[10,10,100])==[1,0,2],"numeric ties")
    full = [0,1,None,1,0]
    def count(seq):
        return hits([x for x in seq if x is not None],geometry([x is not None for x in seq]))
    require(count(full)==1 and geometry([True,True,False,True,True])==[(0,1),(2,3),(3,0)],
            "closing edge or missing slot")
    for i in range(len(full)):
        seq = full[i:]+full[:i]
        require(count(seq)==count(seq[::-1])==1, "rotation or reflection")
    links = geometry([True,True,False,True,True])
    values = np.array([0,0,1,1])
    freq = Counter(hits(v,links) for v in permutations(values))
    mean = Fraction(sum(v*n for v,n in freq.items()),sum(freq.values()))
    require(mean==expected(values,links), "toy expectation")
    null = shuffled([(values,links,None)],5000,rng(3,0,1))
    require(set(null)==set(freq) and abs(null.mean()-float(mean))<.05, "exchange")
    require(upper(np.array([0,1,1,2]),1)==.8,"ties")
    save("toy","hits orders expected",[[k,v,str(mean)] for k,v in sorted(freq.items())])


def gate(dl):
    toy()
    data = inventory(dl)
    calls = [0,0]
    records = []
    for arm in (0,1):
        for t in range(1,101):
            obs = generate(data,rng(arm,t,0),arm)
            null = shuffled(data,999,rng(arm,t,1))
            p = upper(null,obs)
            calls[arm] += int(p<=.05)
            records.append([arm,t,obs,f"{null.mean():.6f}",f"{p:.3f}",int(p<=.05)])
    status = "pass" if calls[0]<=10 and calls[1]>=80 else "untestable"
    print(calls,status)
    save("trials","arm trial hits null_mean p call",records)
    save("gate","negatives plants status",[[*calls,status]])
    require(status=="pass","untestable")


if __name__=="__main__":
    gate(Path(sys.argv[4]))
