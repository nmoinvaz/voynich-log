"""Freeze label sizes and unordered opening counts, then test positional power."""
from collections import Counter
from itertools import permutations, product
from math import prod
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t840_gate import TARGETS, inventory, parse, require, table

OUT = HERE.parent / "results/t863"


def save(name, header, rows, verify=False):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, "changed " + name)
    else:
        path.write_bytes(data)


def select(labels, mutate=False):
    keep = {}
    losses = Counter()
    for key, group in sorted(labels.items()):
        if len(group) != 1:
            losses["duplicate"] += 1
            continue
        label = group[0]
        if len(label.pieces) < 2:
            losses["short"] += 1
            continue
        words = tuple(label.eligible())
        if len(words) != len(label.pieces) and not (mutate and len(words) >= 2):
            losses["ineligible"] += 1
            continue
        keep[key] = (tuple("".join(w) for w in words), label.comma)
    require(len(labels) == len(keep)+sum(losses.values()), "label accounting")
    return keep, losses


def sample(name):
    path = Path(sys.argv[1]) / "voynich_20261028/data" / (name+"-n.txt")
    labels, count, _ = inventory(path)
    require(count == TARGETS[name], "word count " + name)
    return select(labels)


def margins(keep):
    return [(len(words), sum(w.startswith("o") for w in words)) for words, _ in keep.values()]


def weights(rows, odds=1):
    w = [1]
    for n, k in rows:
        nxt = [0]*(len(w)+1)
        for i, v in enumerate(w):
            nxt[i] += (n-k)*v
            nxt[i+1] += odds*k*v
        w = nxt
    require(sum(w) == prod(n+(odds-1)*k for n, k in rows), "mass")
    return w


def cutoff(w):
    total, tail = sum(w), 0
    for i in reversed(range(len(w))):
        tail += w[i]
        if 20*tail > total:
            return i+1


def score(seqs):
    return sum(seq[0] for seq in seqs)


def fixture():
    labels, _ = parse(["<f1r.1,@L0> ok.ot", "<f1r.2,@L0> ch.aa,ob",
                       "<f1r.3,@L0> aa.ab", "<f1r.4,@L0> ok.aa,ob",
                       "<f1r.5,@L0> o?.ab.ac", "<f1r.6,@L0> aa"])
    keep, losses = select(labels, "--mutate=promote" in sys.argv)
    rows = margins(keep)
    require(rows == [(2, 2), (2, 0), (3, 2)] and losses == Counter(ineligible=2, short=1),
            "whole locus exclusion")
    require(keep["f1r", 4] == (("ok", "aa", "ob"), True), "order and comma")
    brute = Counter(score(items) for items in product(permutations([1, 1]),
                    permutations([0, 0]), permutations([1, 0, 1])))
    w = weights(rows)
    require(all(v*sum(brute.values()) == brute[i]*sum(w) for i, v in enumerate(w)), "toy null")
    require(cutoff([19, 1]) == 1 and cutoff([18, 2]) == 2, "inclusive tail")


def draw(n, k, odds, rng):
    flags = [1]*k + [0]*(n-k)
    if odds == 1:
        rng.shuffle(flags)
        return flags
    first = int(rng.randrange(n+3*k) < 4*k)
    flags.remove(first)
    rng.shuffle(flags)
    return [first]+flags


def gate(verify=False):
    fixture()
    rng = Random(863)
    frozen, results, trials = [], [], []
    ok = True
    for name in TARGETS:
        keep, _ = sample(name)
        rows = margins(keep)
        frozen.extend((name, pg, num, n, k) for (pg, num), (n, k) in zip(keep, rows))
        cut = cutoff(weights(rows))
        for odds in (1, 4):
            calls = 0
            for rep in range(200):
                x = score(draw(n, k, odds, rng) for n, k in rows)
                calls += x >= cut
                trials.append((name, odds, rep, x, int(x >= cut)))
            w = weights(rows, odds)
            ok &= calls <= 16 if odds == 1 else calls >= 160
            results.append((name, TARGETS[name], len(rows), odds, cut, calls,
                            f"{sum(w[cut:])/sum(w):.8f}"))
    save("margins", "reading page locus n k", frozen, verify)
    save("trials", "reading odds trial synthetic_X call", trials, verify)
    save("gate", "reading inventory labels odds cut calls exact_probability", results, verify)
    print("fixtures passed", results, "pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
