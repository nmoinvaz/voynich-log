"""Check reference inventories and conditional power before measuring overlap."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442b_map as source
import t442_load as loader
from t409_label_closers import G
from t824_gate import require, table
from t862_gate import cutoff, distribution

RESULTS = HERE.parent/"results"
OUT = RESULTS/"t880"
FROZEN = {"FG":"011ce830b2e194553ca580dc3b12b011678ad452843100e6f8962e2f79b6b0b8",
          "CD":"fa22e69bb905e078fe9b2bf293698e27c7a25d7b784f2a580ff06ef3e3bdb2ac"}


def save(name, header, rows, verify):
    data = table(header, rows)
    path = OUT/(name+".csv")
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def inputs():
    dl = Path(sys.argv[4])
    archived = (RESULTS/"t442/t442b_map.md").read_text()
    data, checks = {}, []
    for key, fname in source.REFS.items():
        rows = source.load(dl, fname)[1]
        data[key] = {k:dict(r, eva=["".join(t).lower() for t in r["toks"]]) for k,r in rows.items()}
    for key in FROZEN:
        raw = source.load(dl, loader.NATIVE[key], key)[1]
        data[key] = source.rendered(raw, loader.tables()[key])
        c = source.sides(data["ZL"], data["IT2a"], data[key])
        n = sum(c.values())
        values = [c[k] for k in ("ZL","IT2a","neither")]
        text = f"| {key} | pooled | {n:,} | "+" | ".join(f"{v/n:.3f}" for v in values)+" |"
        require(text in archived.splitlines(), "T442b pooled row "+key)
        checks.append((key, n, *values))
    return {k:{loc:r["eva"] for loc,r in rows.items()} for k,rows in data.items()}, checks


def reference(z, i, mutate=False):
    total, local, pairs, coverage = Counter(), defaultdict(Counter), {}, Counter()
    for key in sorted(z.keys() | i.keys()):
        if key not in z or key not in i:
            coverage["unpaired"] += 1
            continue
        if len(z[key]) != len(i[key]):
            coverage["unequal"] += 1
            continue
        coverage["aligned"] += 1
        for j, (a,b) in enumerate(zip(z[key], i[key])):
            if not all(re.fullmatch("[a-z]+", w) for w in (a,b)):
                coverage["unreadable"] += 1
            elif a == b:
                total[a] += 1
                local[key[0]][a] += 1
            else:
                pairs[key,j] = a,b
    rank = {}
    for site, (a,b) in pairs.items():
        own = Counter() if mutate else local[site[0][0]]
        diff = (total[a]-own[a]) - (total[b]-own[b])
        if diff:
            rank[site] = int(diff > 0)
    coverage.update(identical=sum(total.values()), disputed=len(pairs), ties=len(pairs)-len(rank))
    return pairs, rank, coverage


def align(z, old, pairs, rank, equal=False):
    pages, choice, lost = defaultdict(list), {}, Counter()
    for site in sorted(rank):
        k, j = site
        a,b = pairs[site]
        if k not in old:
            lost["missing"] += 1
        elif len(old[k]) != len(z[k]):
            lost["size"] += 1
        elif old[k][j] not in (a,b):
            lost["neither"] += 1
        elif equal and len(G.findall(a)) != len(G.findall(b)):
            lost["length"] += 1
        else:
            pages[k[0]].append(site)
            choice[site] = int(old[k][j] == a)
    require(len(rank) == sum(lost.values())+len(choice), "site accounting")
    return pages, choice, lost


def margins(pages, rank, choice):
    rows = []
    for page, sites in sorted(pages.items()):
        r = sum(map(rank.get, sites))
        rows.append((page, r, len(sites)-r, sum(map(choice.get, sites))))
    return rows


def joint(pages, rank, choice):
    return sum(rank[s]*choice[s] for sites in pages.values() for s in sites)


def fixture():
    def words(text):
        return ["".join(t) for t in source.V.tokens(text)[0]]
    z = {("p",1):words("aa.?.cc<->bb<~>xx,aa.aa"), ("q",1):words("bb.bb.cc")}
    i = {("p",1):words("bb.aa.aa.cc.yy.aa.aa"), ("q",1):words("bb.bb.cc")}
    # Local aa twice ties bb globally. One more local aa reverses the off-page order.
    z["p",2] = i["p",2] = ["aa"]
    old = {("p",1):["bb","bb","cc","bb","xx","aa","aa"]}
    pairs, rank, counts = reference(z,i,"--mutate=page" in sys.argv)
    require(rank == {(("p",1),0):0, (("p",1),2):1, (("p",1),3):1} and
            counts["unreadable"] == counts["ties"] == 1, "whole page subtraction")
    pages, choice, _ = align(z,old,pairs,rank)
    require(margins(pages,rank,choice) == [("p",2,1,2)] and joint(pages,rank,choice) == 2, "slots")
    rev, swapped, _ = reference(i,z)
    pages, other, _ = align(i,old,rev,swapped)
    require(sum(swapped[s] == other[s] for s in other) == 3, "reference reversal")
    w = distribution([("a",2,2,2),("b",1,2,1)])
    brute = Counter(sum(j < 2 for j in a)+int(b[0]==0)
                    for a,b in product(combinations(range(4),2), combinations(range(3),1)))
    require(w == [brute[j] for j in range(4)], "enumeration")


def gate(verify=False):
    fixture()
    data, checks = inputs()
    z, i = data["ZL"], data["IT2a"]
    pairs, rank, cover = reference(z,i)
    rng = Random(880)
    frozen, coverage, summary, trials = [], [], [], []
    ok = True
    for name, digest in FROZEN.items():
        pages, choice, lost = align(z,data[name],pairs,rank)
        rows = margins(pages,rank,choice)
        require(sha256(repr(rows).encode()).hexdigest() == digest, "pilot "+name)
        frozen.extend((name,*r) for r in rows)
        coverage.append((name, lost["missing"], lost["size"], lost["neither"], len(choice),
                         len(rows), sum(0 < c < p+q and min(p,q)>0 for _,p,q,c in rows)))
        w = distribution(rows)
        cut = cutoff(w)
        for odds in (1,4):
            cdf = list(accumulate(v*odds**j for j,v in enumerate(w)))
            den = cdf[-1]
            num = den-cdf[cut-1]
            calls = 0
            for rep in range(200):
                x = bisect_right(cdf,rng.randrange(den))
                calls += x >= cut
                trials.append((name,odds,rep,x,int(x>=cut)))
            passed = (20*num<=den and calls<=16) if odds==1 else (5*num>=4*den and calls>=160)
            ok &= passed
            summary.append((name,odds,cut,calls,f"{num/den:.10f}",int(passed)))
    save("baseline","reader disputes ZL IT neither",checks,verify)
    save("reference","metric count",sorted(cover.items()),verify)
    save("coverage","reader missing unequal neither sites pages variable",coverage,verify)
    save("margins","reader page ZL_common IT_common older_ZL",frozen,verify)
    save("gate","reader odds cutoff calls exact_probability passed",summary,verify)
    save("trials","reader odds trial synthetic_X call",trials,verify)
    print(checks,cover,coverage,summary,"pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
