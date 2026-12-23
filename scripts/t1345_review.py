"""Reviewed junction permutation and word-part association ratios."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import math
import re
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1345_count as b

RANGES = {"1": ((.09,.24), (.08,.23), (.10,.34)),
          "B": ((.08,.19), (.07,.17), (.08,.27))}
NAMES = ("es", "ee", "ss")


def read(raw, selected):
    by_hand = defaultdict(list)
    prev = None
    par = 0
    for number, line in enumerate(raw, 1):
        match = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", line)
        if not match or match[1] not in selected:
            continue
        page, mark, body = match.groups()
        body = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body).replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", body)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        words = [w for w in re.split("[.,]", text) if re.fullmatch("[a-z]+", w)]
        if words:
            if page != prev or mark == "@" or "<%>" in body:
                par += 1
            by_hand[selected[page]].append((page, par, number, words))
            prev = page
    return by_hand


def permutation(slots, rng, repair):
    order = list(slots)
    rng.shuffle(order)
    if repair:
        # A destination numbered i is paired to the fixed word at i-1.
        for i, target in enumerate(order):
            if target == slots[i]-1:
                for _ in range(20):
                    j = rng.randrange(len(order))
                    if i != j and order[i] != slots[j]-1:
                        order[i], order[j] = order[j], order[i]
                        break
    return order


def simulate(lines, seed, second_fixed=True, repair=True):
    rng = Random(seed)
    current = []
    starts = []
    ends = []
    for row in lines:
        base = len(starts)
        starts.extend(w[0] for w in row)
        ends.extend(w[-1] for w in row[:-1])
        current.extend(range(base+1, base+len(row)))
    blocks = []
    offset = 0
    for row in lines:
        lo = offset + int(second_fixed)
        offset += len(row)-1
        if offset-1-lo > 1:
            blocks.append((lo, offset-1, current[lo:offset-1]))
    for _ in range(200):
        order = current[:]
        for lo, hi, slots in blocks:
            order[lo:hi] = permutation(slots, rng, repair)
        yield b.metrics(Counter(zip(ends, (starts[i] for i in order)))), sum(
            j == i-1 for i,j in zip(current, order))


def parts(lines):
    freq = Counter(w for row in lines for w in row)
    choices = {}
    for w in freq:
        choices[w] = [(w[:i], w[i:]) for i in range(1, len(w))] or [(w, ())]

    def margins(options):
        left, right = Counter(), Counter()
        for w, v in freq.items():
            pairs = options[w]
            mass = v / len(pairs) if len(pairs) > 1 else v
            for x,y in pairs:
                left[x] += mass
                right[y] += mass
        return left, right

    x, y = margins(choices)
    splits = {}
    for step in range(1,31):
        # Candidate order favors the shorter prefix on a tie.
        def weight(pair):
            return math.log(x[pair[0]] + .1) + math.log(y[pair[1]] + .1)
        new = {w:max(options, key=weight) for w, options in choices.items()}
        if new == splits:
            break
        splits = new
        x, y = margins({w:[v] for w,v in splits.items()})
    left = {a for a,_ in x.most_common(40)}
    right = set([a for a,_ in y.most_common() if a][:40])
    codes = {w:(a if a in left else None, c if not c or c in right else None)
             for w,(a,c) in splits.items()}
    covered = sum(n for w,n in freq.items() if None not in codes[w])
    return [[codes[w] for w in row] for row in lines], covered, step


def ratio_call(hand, ratios):
    limits = RANGES.get(hand, RANGES["B"])
    flags = []
    for v,(lo,hi) in zip(ratios, limits):
        if v < lo/2 or v > hi*2:
            flags.append("out")
        elif lo/1.5 <= v <= hi*1.5:
            flags.append("in")
        else:
            flags.append("edge")
    verdict = ("not word-like" if "out" in flags else
               "undecided" if "edge" in flags else "word-like")
    return flags + [verdict]


def profile(lines):
    codes, covered, steps = parts(lines)
    rng = Random(367)
    groups = [[w for row in codes for w in row]]
    for i,j in ((1,0), (1,1), (0,0)):
        groups.append([(a[i], c[j]) for row in codes for a,c in zip(row,row[1:])])
    null, excess = [], []
    for pairs in groups:
        left, right = zip(*pairs)
        def nats(seq):
            return b.metrics(Counter(zip(left,seq)))[0]*math.log(2)
        draws = []
        for _ in range(20):
            shuffled = list(right)
            rng.shuffle(shuffled)
            draws.append(nats(shuffled))
        null.append(draws)
        excess.append(nats(right) - st.mean(draws))
    within = excess[0]
    b.check(within > 0, "nonpositive within-word excess")
    return covered, steps, excess, [v/within for v in excess[1:]], list(zip(*null))


def verify(mutate):
    b.verify(False)
    raw = ["<f1r.1,@P0> ab.bc<$>", "<f1r.2,+P0> a.a"]
    b.check(read(raw, {"f1r":"1"})["1"][-1][1] == 1, "paragraph break")
    for seed in range(8):
        p = permutation([2,3], Random(seed), True)
        b.check(p == [2,3], "self pairing")
    toy = [[tuple("a"), tuple("xy")]]
    b.check(parts(toy)[:2] == ([[ (("a",),()), (("x",),("y",)) ]],2), "parts")
    b.check(ratio_call("1", [.15,.14,.13])[-1] ==
            ("undecided" if mutate else "word-like"), "profile call")


def run(dl, out):
    raw = b.sources(dl, out)
    scores, pages, draws, part_null, sensitivity = [], [], [], [], []
    for ed, text in raw.items():
        hdr = b.headers(text)
        hand = b.cells(hdr,hdr)
        blind = b.read(text, b.cells(b.headers(raw["ZL3b"]),hdr))
        for h, rows in sorted(read(text,hand).items()):
            pages.extend(b.page_counts(ed,h,rows))
            changed = sum(a != z for a,z in zip(rows,blind[h])) + abs(len(rows)-len(blind[h]))
            lines = [[tuple(b.glyphs(w)) for w in words] for _,_,_,words in rows]
            n = sum(map(len,lines))
            links = [[(w[0],w[-1]) for w in row] for row in lines]
            observed = b.metrics(b.table(links))
            seed = 20 if h == "1" else 1020
            for fixed, repair in [(False,False), (True,False), (True,True)]:
                samples, collisions = zip(*simulate(links, seed, fixed, repair))
                stats = b.stats(observed, samples)
                sensitivity.append((ed,h,int(fixed),int(repair),sum(collisions),
                                    stats[3],stats[-1],stats[-2]))
            draws.extend((ed,h,i,*s) for i,s in enumerate(samples,1))
            covered, iterations, excess, ratios, trials = profile(lines)
            part_null.extend((ed,h,i,*s) for i,s in enumerate(trials,1))
            row = [ed,h,len(set(r[0] for r in rows)),changed,len(set(r[1] for r in rows)),
                   len(rows),n,n-len(rows),*stats,covered,covered/n,iterations,*excess,
                   *ratios,*ratio_call(h,ratios)]
            scores.append(row)
            print(ed,h,changed,stats[3],stats[-1],stats[-2],ratios,flush=True)
    b.save(out,"pages","edition hand page paragraphs lines words",pages)
    b.save(out,"summary","edition hand pages changed_rows paragraphs lines words pairs "
           "mi mi_mean mi_sd mi_z mi_ratio same same_mean same_sd same_z oe covered cov "
           "iterations within excess_es excess_ee excess_ss es ee ss call_es call_ee call_ss verdict",scores)
    b.save(out,"null","edition hand draw mi same",draws)
    b.save(out,"profile_null","edition hand draw within es ee ss",part_null)
    b.save(out,"sensitivity","edition hand second_fixed repair self_pairs_200 mi_z oe same_z",sensitivity)


if __name__ == "__main__":
    b.cli(run,verify)
