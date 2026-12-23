"""Recount T659 directly from IVTFF, without importing the reviewed tools."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from math import floor
from pathlib import Path
from random import Random
import re
from statistics import stdev
import sys

EDITIONS = ("ZL", "IT", "GC")
GROUPS = ("A", "B", "AB")
GLYPH = re.compile("c[kptf]h|ch|sh|[a-z]")


def save(path, header, rows):
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(rows)


def words(text):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>|[{}\s]", "", text)
    return [w if re.fullmatch("[a-z]+", w) else "" for w in re.split("[.,]", text) if w]


def read(path):
    meta, data, inventory = {}, {}, {}
    for n, line in enumerate(path.read_text().splitlines(), 1):
        head = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", line)
        if head:
            meta[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2])).get("L")
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[^A-Z>]*([A-Z]\w?)>\s*(.*)", line)
        if not m:
            continue
        key = (m[1], int(m[2]))
        if key in data:
            raise ValueError((path.name, key))
        data[key] = words(m[4])
        if m[3].startswith("P") and meta.get(m[1]) in ("A", "B"):
            inventory[key] = (meta[m[1]], n)
    return data, inventory


def final(word):
    return GLYPH.findall(word)[-1]


def endpoints(lines):
    last = [line[-1] for line in lines]
    opts = [{line[-1]} | ({line[-2] + line[-1]} if len(line) > 1 and line[-2] else set())
            for line in lines]
    two = [line[-2] + line[-1] for line in lines if len(line) > 1 and line[-2]]
    flags = Counter(readable=1, unanimous=int(len(set(map(final, last))) == 1),
                    any_m=int(any(final(w) == "m" for w in last)),
                    m=int(all(final(w) == "m" for w in last)))
    if len(set(last)) > 1:
        flags.update(discrepant=1, joinable=int(len(two) == 3),
                     joined=int(len(two) == 3 and len(set(two)) == 1),
                     flexible=int(bool(set.intersection(*opts))))
    if all(line[0] for line in lines):
        flags.update(lines=1, single=int(any(len(line) == 1 for line in lines)),
                     last=flags["unanimous"], first=int(len({final(line[0]) for line in lines}) == 1))
    return flags


def fixtures():
    assert words("a.b?,<->c.[sh:dy]") == ["a", "", "c", "sh"]
    assert final("ockh") == "ckh"
    t = endpoints([["a", "bc"], ["abc"], ["", "abc"]])
    assert t["unanimous"] == t["flexible"] == 1 and not t["lines"] and not t["joined"]
    assert not endpoints([["a", "", "bc"], ["abc"], ["abc"]])["flexible"]
    assert endpoints([["bc"], ["d", "c"], ["abc"]])["single"]


def controls(zl, inv):
    keys = [k for k in inv if zl[k] and zl[k][0] and zl[k][-1]]
    stats = Counter()
    pool = defaultdict(list)
    positions, ends = [], []
    for k in keys:
        stats.update(endpoints([zl[k]]*3))
        pool[inv[k][0]].append(final(zl[k][-1]))
        positions.extend((k, i) for i, w in enumerate(zl[k]) if w)
        ends.append((k, len(zl[k])-1))
    assert stats["first"] == stats["last"] == len(keys)
    rng = Random(659)
    result = []
    for arm, population in (("Last", ends), ("All", positions)):
        for trial in range(1, 21):
            d = 0
            for k, i in rng.sample(population, round(.05*len(population))):
                while rng.choice(pool[inv[k][0]]) == final(zl[k][i]):
                    pass
                d += (i == 0) - (i == len(zl[k])-1)
            gap = d * 100 / len(keys)
            result.append((arm, trial, gap, int(gap <= -4 if arm == "Last" else abs(gap) < 2)))
    return len(keys), result


def limits(xs):
    def quantile(p):
        r = (len(xs)-1)*p
        i = floor(r)
        return xs[i] + (r-i)*(xs[i+1]-xs[i])
    return quantile(.025), quantile(.975)


def interval(pages, index):
    rng = Random(653)
    items = list(pages.values())
    sims = []
    for _ in range(2000):
        a = b = 0
        for _ in items:
            diff, n = rng.choice(items)
            a += diff
            b += n
        sims.append(100*a/b)
    rng = Random(130301+index)
    spread = [limits(sorted(rng.choices(sims, k=len(sims)))) for _ in range(2000)]
    lo, hi = limits(sorted(sims))
    return lo, hi, *(3*stdev(col) for col in zip(*spread))


FIELDS = ("inventory readable unanimous m any_m discrepant joinable joined flexible "
          "lines single last first").split()


def recount(data, inv, out):
    rows = []
    for key, (sec, n) in inv.items():
        lines = [edition.get(key, []) for edition in data]
        flags = endpoints(lines) if all(line and line[-1] for line in lines) else Counter()
        flags["inventory"] = 1
        rows.append((key, sec, n, flags))
    save(out/"loci.csv", "page line section source " + " ".join(FIELDS),
         [(*key, sec, n, *(r[k] for k in FIELDS)) for key, sec, n, r in rows])
    totals = []
    for index, group in enumerate(GROUPS):
        counts, pages = Counter(), defaultdict(lambda: [0, 0])
        for (p, _), sec, _, r in rows:
            if sec in group:
                counts.update(r)
                if r["lines"]:
                    pages[p][0] += r["last"] - r["first"]
                    pages[p][1] += 1
        totals.append((group, *(counts[k] for k in FIELDS), len(pages), *interval(pages, index)))
    save(out/"summary.csv", "group "+" ".join(FIELDS)+" pages low high tol_low tol_high", totals)


def run(dl, out):
    fixtures()
    out.mkdir(parents=True, exist_ok=False)
    files = [dl/"ivtff"/(s+"-n.txt") for s in ("ZL3b", "IT2a", "GC2a")]
    files.append(dl/"ivtff_eva/GC-eva.txt")
    save(out/"inputs.csv", "file sha256",
         [(p.relative_to(dl), sha256(p.read_bytes()).hexdigest()) for p in files])
    zl, inv = read(files[0])
    n, trials = controls(zl, inv)
    save(out/"plants.csv", "arm trial gap passed", trials)
    print("self", n, "passes", sum(t[-1] for t in trials[:20]), sum(t[-1] for t in trials[20:]))
    it, _ = read(files[1])
    gc, _ = read(files[3])
    recount([zl, it, gc], inv, out)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
