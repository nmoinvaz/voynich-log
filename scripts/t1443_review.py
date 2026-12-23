"""Reconstruct the T208 sample and audit the two-unit control."""
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1443_blind as first

DRAWS = 1000
PERCENT = 30
SEED = 208


def load(rows, keep):
    pages = set()
    last = None
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=B", row)
        if header:
            pages.add(header[1])
        line = re.match(r"<((f\d+[rv]\d?)\.\d+),([@+*=~&]?)P\w?>\s*(.*)", row)
        if not line or line[2] not in pages:
            continue
        raw = re.sub(r"\[([^\]]*)\]", lambda m:m[1].partition(":")[0], line[4])
        mark = line[3] == "@" or "<%>" in raw
        raw = re.sub(r"<[^>]*>", "", raw.replace("<->", "."))
        raw = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", raw)
        words = [tuple(first.GLYPH.findall(w)) for w in re.split("[.,]", raw)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            yield line[1], mark or last != line[2], words
            last = line[2]


def select(lines):
    freq = Counter(w for _, _, line in lines for w in line)
    audit = Counter()
    target, reference = [], []
    for locus, opening, line in lines:
        if not opening:
            continue
        for i, word in enumerate(line[1:], 2):
            slot = "second" if i == 2 else "later"
            if freq[word] != 1:
                continue
            audit[slot+"_unique"] += 1
            if i == len(line):
                audit[slot+"_last"] += 1
                continue
            if {"p","f"}.intersection(word):
                audit[slot+"_simple_pf"] += 1
                continue
            if any(c in glyph for glyph in word for c in "pf"):
                audit[slot+"_compound_pf"] += 1
                continue
            (target if i == 2 else reference).append((locus, i, word))
    return target, reference, audit


def draw_counts(words, refs, rng, n):
    groups = defaultdict(list)
    for w in refs:
        groups[len(w)].append(w[-2:])
    choices = [groups[len(w)] for w in words if len(w) in groups]
    samples = []
    for _ in range(n):
        count = Counter()
        hits = 0
        for options in choices:
            end = options[rng.randrange(len(options))]
            hits += count[end]
            count[end] += 1
        samples.append(hits)
    return samples, len(choices)


def plant(words, selected, literal=False):
    suffix = tuple(first.GLYPH.findall("edy")) if literal else ("e","dy")
    return [w[:-len(suffix)]+suffix if i in selected and len(w)>2 else w
            for i, w in enumerate(words)]


def score(words, counts, nref):
    denom = math.comb(nref, 2)
    pairs = math.comb(len(words), 2)
    same = first.equal_pairs(words)
    ge = sum(k*pairs >= same*denom for k in counts)
    ties = sum(k*pairs == same*denom for k in counts)
    return dict(n=len(words), pairs=pairs, same=same, rate=same/pairs,
                reference_n=nref, reference_pairs=denom, draws=len(counts),
                reference=sum(counts)/len(counts)/denom,
                se_reference=stdev(counts)/math.sqrt(len(counts))/denom,
                hits=ge, ties=ties, p=(ge+1)/(len(counts)+1))


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    pools, results, draws, lengths, slots, exclusions = [], [], [], [], [], []
    for mode in ("keep", "delete"):
        lines = list(load(raw, mode == "keep"))
        if mode == "keep":
            first.require(lines == list(first.parse(raw)), "parser agreement")
        targets, reference, audit = select(lines)
        words = [w for _,_,w in targets]
        refs = [w for _,_,w in reference]
        rng = random.Random(SEED)
        counts, nref = draw_counts(words, refs, rng, DRAWS)
        chosen = set(rng.sample(range(len(words)), len(words)*PERCENT//100))
        planted = plant(words, chosen)
        literal = plant(words, chosen, True)
        for name, values in (("planted",planted), ("real",words), ("literal_diagnostic",literal)):
            results.append(dict(braces=mode, arm=name, **score(values, counts, nref)))
        draws.extend(dict(braces=mode, draw=i, same=k) for i,k in enumerate(counts, 1))
        present = Counter(map(len, words))
        available = Counter(map(len, refs))
        for length in sorted(present.keys() | available.keys()):
            lengths.append(dict(braces=mode, length=length, target=present[length],
                                pool=available[length], drawn=present[length] if available[length] else 0))
        for i,(loc, pos, w) in enumerate(targets):
            slots.append(dict(braces=mode, locus=loc, slot=pos, length=len(w),
                              matched=int(bool(available[len(w)])), sampled=int(i in chosen),
                              changed=int(w!=planted[i]), original_d_y=int(w[-2:]==("d","y"))))
        for pool, before, after in zip(("second","later"), first.choose(lines),
                                       (targets, reference)):
            kept = set(after)
            for loc, pos, word in before:
                if (loc,pos,word) not in kept:
                    exclusions.append(dict(braces=mode, pool=pool, locus=loc, slot=pos,
                                           reason="compound" if re.search("[pf]", "".join(word))
                                           else "line_end"))
        pools.append(dict(braces=mode, lines=len(lines), paragraphs=sum(s for _,s,_ in lines),
                          words=sum(len(ln) for _,_,ln in lines),
                          **{f"{p}_{k}":audit[f"{p}_{k}"] for p in ("second","later")
                             for k in ("unique","last","simple_pf","compound_pf")},
                          target=len(targets), pool=len(refs), matched=nref,
                          chosen=len(chosen), changed=sum(a!=b for a,b in zip(words,planted)),
                          original_d_y=sum(w[-2:]==("d","y") for w in words),
                          literal_d_y=sum(w[-2:]==("d","y") for w in literal)))
    first.write(out/"summary.csv", results)
    first.write(out/"draws.csv", draws)
    first.write(out/"pools.csv", pools)
    first.write(out/"lengths.csv", lengths)
    first.write(out/"targets.csv", slots)
    first.write(out/"excluded.csv", exclusions)


def test(mutate):
    raw = ["<f2v> $L=B", "<f2v.1,@P0> a.bch.cph.sh.ed",
           "<f2v.2,@P0> a.bk", "<f2v.3,+P0> b.zz", "<f2v.4,@P0> a.{cfh}k.b.kk"]
    lines = list(load(raw, True))
    target, refs, _ = select(lines)
    first.require(len(target)==1 and refs==[("f2v.1",4,("sh",))], "slots")
    first.require(list(load(raw, False))[-1][2][1] == ("k",), "braces")
    words = [tuple(s) for s in ("abc","edy","zz")]
    sims, n = draw_counts(words, [tuple("abc")], random.Random(0), 3)
    first.require(n == 2 and sims == [1]*3, "unmatched and repeated draws")
    changed = plant(words, {0,2})
    first.require(changed[2] == words[2] and changed[0][-2:] == ("e","dy"), "plant")
    first.require(first.equal_pairs(changed) == int(mutate), "synthetic unit")
    first.require(first.equal_pairs(plant(words, {0}, True)) == 1, "literal suffix")
    first.require(score(words, [0,1,1], 2)["p"] == 1, "inclusive tail")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
