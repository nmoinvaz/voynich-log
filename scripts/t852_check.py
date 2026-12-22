"""Check held-out token states directly from the archived unit changes."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from random import Random
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t442b_map as prior
from t442_load import tables
from t824_gate import require

OUT = Path(__file__).resolve().parents[1]/"results/t852"


def read(name):
    with (OUT/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def state(word, mapping):
    value = "".join(mapping.get(c,"?") for c in word).lower()
    return value if re.fullmatch("[a-z]+",value) else None


def verify(dl):
    pages = {r["panel"]:r["quire"] for r in read("panels")}
    pooled = tables()["GC"]
    alt = {q:pooled.copy() for q in set(pages.values())}
    for r in read("units"):
        require(pooled.get(r["native"],"?")==r["pooled"], "unit delta")
        alt[r["quire"]][r["native"]] = r["omitted"]
    native = prior.load(dl,prior.NATIVE["GC"],"GC")[1]
    totals = defaultdict(Counter)
    records, changes = defaultdict(list), []
    for (p,i),row in sorted(native.items()):
        q = pages.get(p)
        if not q:
            continue
        for j,word in enumerate(row["toks"],1):
            a,b = state(word,pooled),state(word,alt[q])
            kind = ("same" if a==b else "loss" if not b else "gain" if not a else "spelling")
            records[q].append([p,i,j,int(bool(a)),int(bool(b)),kind])
            if kind!="same":
                changes.append([q,p,i,j,kind])
            for label in (q,"all"):
                totals[label].update(["words",kind])
                if not a:
                    totals[label]["pooled_unreadable"] += 1
                if kind!="same":
                    totals[label]["changed"] += 1
    for r in read("score"):
        q = r["quire"]
        for k in ("words","pooled_unreadable","loss","gain","spelling","changed"):
            require(int(r[k])==totals[q][k],"summary " + q)
        if q!="all":
            require([list(x.values()) for x in read("folds/"+q)]==
                    [list(map(str,x)) for x in records[q]],"held-out tokens " + q)
    require([list(x.values()) for x in read("changes")]==
            [list(map(str,x)) for x in sorted(changes)],"change list")
    # Reconstruct the priority order using row identifiers carried on each pair.
    pairs = []
    for ref in prior.REFS.values():
        lines = prior.load(dl,ref)[1]
        for key in sorted(native.keys() & lines.keys()):
            for _ in prior.pairs({key:native[key]},{key:lines[key]}):
                pairs.append((len(pairs),pages.get(key[0])))
    rnd = Random(prior.SEED)
    selected = rnd.sample(pairs,prior.NPAIR)
    left = sorted(set(pairs)-set(selected))
    rnd.shuffle(left)
    from hashlib import sha256
    for row in read("folds"):
        order = [str(i) for i,q in selected+left if q!=row["quire"]][:prior.NPAIR]
        require(sha256(",".join(order).encode()).hexdigest()==row["index_sha256"],"fold order")
    print(totals["all"],"verified")


if __name__=="__main__":
    verify(Path(sys.argv[4]))
