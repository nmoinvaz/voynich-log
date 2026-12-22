"""Reproduce the ligature inventories and test page concentration on simulated marks."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t162_169 as prior
from t824_gate import require, table

OUT = HERE.parent / "results/t851"


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def rng(arm, t, purpose):
    return np.random.default_rng([851, arm, t, purpose])


def load(repo, observed=False):
    path = repo / "voynich_20261028/data/ZL3b-n.txt"
    headers = prior.headers(repo)
    strata, margins = defaultdict(list), Counter()
    counts, marks = Counter(), Counter()
    for page, tokens in prior.raw_lines(path).values():
        hand, section = (headers.get(page, {}).get(k, "?") for k in ("H", "I"))
        for _, word, marked in tokens:
            if word is None:
                continue
            for group in (("hand", hand), ("section", section)):
                counts[group] += 1
                marks[group] += int(marked)
            key = hand, section, word
            strata[key].append((page, marked) if observed else page)
            margins[key] += int(marked)
    published = (OUT.parent / "t162_169.md").read_text().split("## T167:")[1].split("## ")[0]
    expected = re.findall(r"^\| (hand|section) (\S+) \| ([\d,]+) \| ([\d.]+%) \|", published, re.M)
    rows = [(g, k, f"{n:,}", f"{marks[g,k]/n:.2%}") for (g,k),n in sorted(counts.items()) if n>=300]
    require(rows == expected and len(rows) == 12, "published T167 inventory")
    return strata, margins, rows, sha256(path.read_bytes()).hexdigest()


def prepare(repo):
    strata, margins, rows, digest = load(repo)
    cover, inventory = Counter(), []
    mobile = {}
    for key in sorted(strata):
        pages = strata[key]
        n, k = len(pages), margins[key]
        kind = ("single_page" if len(set(pages)) == 1 else
                "constant" if k in (0,n) else "mobile")
        for unit, value in (("strata", 1), ("tokens", n), ("marks", k)):
            cover[kind,unit] += value
        if kind == "mobile":
            mobile[key] = (tuple(pages), k)
            inventory.append([len(mobile), key[0], key[1], n, k, " ".join(pages)])
    coverage = [[kind, *(cover[kind,u] for u in ("strata", "tokens", "marks"))]
                for kind in ("single_page", "constant", "mobile")]
    return mobile, rows, coverage, inventory, digest


def design(mobile):
    pages = sorted({p for loc, _ in mobile.values() for p in loc})
    index = {p:i for i,p in enumerate(pages)}
    blocks = defaultdict(set)
    groups = []
    for (hand, section, _), (loc, k) in mobile.items():
        positions = np.array([index[p] for p in loc])
        blocks[hand, section].update(positions)
        groups.append((positions,k))
    return pages, groups, [sorted(blocks[key]) for key in sorted(blocks)]


def statistic(counts):
    return (counts*(counts-1)//2).sum(axis=-1)


def assign(npages, groups, blocks, random, plant):
    weights = np.ones(npages)
    if plant:
        for ids in blocks:
            winners = random.choice(ids, (len(ids)+4)//5, replace=False)
            weights[winners] = 8
    selected = []
    for loc,k in groups:
        waits = random.exponential(size=len(loc)) / weights[loc]
        ids = np.argpartition(waits, k-1)[:k]
        require(len(set(ids)) == k, "margin")
        selected.extend(loc[ids])
    return np.bincount(selected, minlength=npages)


def uniform(npages, groups, draws, random):
    # Repeated page IDs are distinct token positions in the permutation.
    selected = []
    for loc,k in groups:
        if k == 1:
            chosen = loc[random.integers(len(loc), size=(draws,1))]
        else:
            population = np.broadcast_to(loc, (draws,len(loc)))
            chosen = random.permuted(population, axis=1)[:,:k]
        selected.append(chosen)
    rows = np.concatenate(selected, axis=1)
    encoded = rows + np.arange(draws)[:,None]*npages
    counts = np.bincount(encoded.ravel(), minlength=draws*npages).reshape(draws,npages)
    require(np.all(counts.sum(axis=1) == sum(k for _,k in groups)), "draw total")
    return statistic(counts)


def upper(null, obs):
    return (1+int((null>=obs).sum()))/(1+len(null))


def toy():
    groups = [(np.array([0,0,1]),2), (np.array([0,1,2]),1)]
    freq = Counter()
    for a,b in product(combinations(range(3),2), range(3)):
        picks = list(groups[0][0][list(a)]) + [groups[1][0][b]]
        reference = sum(x == y for x,y in combinations(picks,2))
        counts = np.bincount(picks,minlength=3)
        if "--mutate=margin" in sys.argv:
            counts[0] += 1
        require(counts.sum()==3 and int(statistic(counts))==reference, "fixture margin or pairs")
        freq[reference] += 1
    require(sum(freq.values()) == 9 and upper(np.array([0,1,1,3]), 1)==.8, "toy tail")
    null = uniform(3, groups, 5000, rng(3,0,1))
    require(set(null)==set(freq) and abs(null.mean()-sum(k*n for k,n in freq.items())/9)<.05,
            "toy null")
    for plant in (False, True):
        result = assign(3, groups, [[0,1,2]], rng(3, int(plant), 0), plant)
        require(result.sum()==3 and statistic(result) in freq, "toy assignment")
    fixed = [(np.array([0,0]),1), (np.array([1,1]),1)]
    require(not uniform(2, fixed, 100, rng(3,2,0)).any(), "no self pairs")
    save("toy", "pairs assignments", sorted(freq.items()))


def gate(repo):
    mobile, rows, coverage, inventory, digest = prepare(repo)
    save("reproduction", "group value tokens rate", rows)
    save("coverage", "status strata tokens marks", coverage)
    save("strata", "index hand section tokens marks pages", inventory)
    print(coverage, flush=True)
    toy()
    pages, groups, blocks = design(mobile)
    trials, calls = [], [0,0]
    for arm in (0,1):
        for t in range(1,101):
            counts = assign(len(pages), groups, blocks, rng(arm,t,0), arm)
            obs = int(statistic(counts))
            null = uniform(len(pages), groups, 999, rng(arm,t,1))
            p = upper(null, obs)
            calls[arm] += int(p<=.05)
            trials.append([arm,t,obs,f"{null.mean():.6f}",f"{p:.3f}",int(p<=.05)])
    status = "pass" if calls[0]<=10 and calls[1]>=80 else "untestable"
    print(calls, status)
    save("trials", "arm trial pairs null_mean p hit", trials)
    save("gate", "negatives plants status sha256", [[*calls,status,digest]])
    require(status=="pass", "untestable")


if __name__ == "__main__":
    gate(Path(sys.argv[1]))
