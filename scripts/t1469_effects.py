#!/usr/bin/env python3
"""Effect of each step the report leaves unstated: the reviewed convention against the plan's.
Usage: t1469_effects.py DL RESEARCH (from the repo root; writes results/t1469/unstated.csv)"""
import csv
import random
import sys
from collections import Counter
from pathlib import Path


def load(name, drop):
    source = (Path(__file__).parent / name).read_text(encoding="utf-8").replace(drop, "\n")
    space = {"__file__": str(Path(__file__).parent / name), "__name__": name}
    exec(compile(source, name, "exec"), space)
    return space


R = load("t1469_reviewed.py", "\nmain()\n")
P = load("t1469_recount.py", "\nmain()\n")
dl, research = sys.argv[1], sys.argv[2]
zl = R["zl_lines"](f"{dl}/ivtff/ZL3b-n.txt")
zl_a = [x for x in zl if x[0] == "A"]
plan_a = [x for x in P["ivtff"](f"{dl}/ivtff/ZL3b-n.txt") if x[1] == "A"]
latin = list(R["bible"]("Latin"))
latin_a = R["pour"](zl_a, iter(latin))


def stats(toks, seed=1):
    rng = random.Random(seed)
    pages, bodies, closers = ([t[i] for t in toks] for i in range(3))
    h = R["entropy"](Counter(closers).values(), len(toks))
    null = [R["mi"](R["shuffled"](closers, pages, rng), bodies) for _ in range(200)]
    r = (R["mi"](closers, bodies) - sum(null) / len(null)) / h
    return (f"tokens {len(toks)}, bodies {len(set(bodies))}, closers {len(set(closers))}, "
            f"H {h:.2f}, R {r:.3f}")


def keep(out):
    count = Counter(t[1] for t in out)
    return [t for t in out if count[t[1]] >= 20]


def variant(lines, split, drop=lambda body, closer: False):
    out = []
    for _, page, words in lines:
        for word in words:
            body, closer = split(word)
            if not drop(body, closer):
                out.append((page, body, closer))
    return keep(out)


def plan_split(vowels):
    def split(word):
        j = len(word) - 1
        while j and word[j - 1][0] in vowels:
            j -= 1
        return "".join(word[:j]), "".join(word[j:])
    return split


voy = R["split_voynich"]
nat = R["split_natural"]
base = R["tokens"](zl_a, voy)
base_nat = R["tokens"](latin_a, nat)
rows = [["step", "plan", "reviewed code", "effect (ZL A or Latin A: reviewed -> plan)"]]


def add(step, plan, code, effect):
    rows.append([step, plan, code, effect])


add("closing unit", "last unit plus the a/o/e/i run before it", "[ao]?i*[nrlmsg] or y",
    f"{stats(base)} -> {stats(variant(zl_a, plan_split('aoei'), lambda b, c: not b))}")
add("word with no closing unit", "not foreseen: every word had one", "closer '-', body the whole word",
    f"{stats(base)} -> dropped: {stats(variant(zl_a, voy, lambda b, c: c == '-'))}")
add("empty body", "left out", "kept as a body",
    f"{stats(base)} -> {stats(variant(zl_a, voy, lambda b, c: not b))}")
add("natural split", "final vowel run plus last letter", "last vowel group and what follows; '-' if none",
    f"{stats(base_nat)} -> {stats(variant(latin_a, plan_split('aeiouy'), lambda b, c: not b))}")
plan_latin = P["pour"](P["bible"]("Latin"), plan_a)
plan_latin = [("A", page, [list(w) for w in words]) for page, _, words in plan_latin]
add("natural letters", "NFC letters of every <seg>", "verses with b.X.n.n ids, diacritics stripped",
    f"{stats(base_nat)} -> {stats(variant(plan_latin, nat))}")
plan_units = [("A", page, [R["UNIT"].findall(w) for w in words]) for page, _, words in plan_a]
add("ZL word cleaning", "apostrophes removed, word kept; uncertain alternatives first reading",
    "t328 lines: a word with an apostrophe is dropped",
    f"{stats(base)} -> {stats(variant(plan_units, voy))}")

timm = [w.split() for w in open(f"{research}/voynich_phase6/data/timm_generated_text.txt",
                                 encoding="utf-8") if not w.startswith("#")]
pseudo = R["pseudo"]([R["UNIT"].findall(w) for line in timm for w in line if w.isalpha()])
paged = [("B", i // 29, [R["UNIT"].findall(w) for w in line if w.isalpha()])
         for i, line in enumerate(x for x in timm if x)]
a, b = (R["measure"](R["tokens"](x, voy), random.Random(2), cond=True) for x in (pseudo, paged))
add("Timm and Naibbe pages", "29 file lines", "300-word pages of 10-word lines",
    f"Timm page z {a['page_z']:.1f} -> {b['page_z']:.1f}, R {a['R']:.3f} -> {b['R']:.3f}")

toks4 = [t[:3] for t in base]
code = R["measure"](base, random.Random(3))
full = P["paradigm"]([t + (None, None, "") for t in toks4], ks=(3,), full=False)
add("classes for Q3", "greedy merging on I, re-run on 200 draws",
    "3-class KL k-means, 20 restarts; 10 draws of 5 restarts",
    f"Q3 {code['Q3']:.2f} -> {full['Q3'][0]:.2f}")
add("breadth", "distinct closers summed over bodies, over the draws' mean",
    "expected distinct in 20 tokens (rarefaction), mean over bodies, one shuffle",
    f"breadth {code['breadth']:.2f} -> {full['breadth'][0]:.2f}")
add("null draws", "200", "50 for R, 10 for Q3, 40 for the conditional columns", "sampling noise only")

with_edges = R["measure"](base, random.Random(4), cond=True)
rng = random.Random(4)
for name, col in (("next", 3), ("prev", 4)):
    kept = [t for t in base if t[col] != "|"]
    bodies, closers, xs = [t[1] for t in kept], [t[2] for t in kept], [t[col] for t in kept]
    seen = R["cmi"](closers, xs, bodies)
    strata = [(t[1], t[0]) for t in kept]
    null = [R["cmi"](R["shuffled"](closers, strata, rng), xs, bodies) for _ in range(40)]
    add(f"{name}-word column at line edges", "tokens with no neighbor left out",
        "kept with a '|' symbol",
        f"{name} bits {with_edges[name + '_bits']:+.3f} -> {seen - sum(null) / len(null):+.3f}")

rng = random.Random(5)
toks = [t + ("",) for t in base_nat]
for kind, ours, theirs in (("free", "i.i.d. from all closers", "shuffled within the page"),
                           ("half", "each token redrawn with p .5", "each shuffled closer taken with p .5"),
                           ("class", "3 k-means classes, each its own pooled closers",
                            "3 random body groups, closer types split into 3 equal masses"),
                           ("noclass", "per body relabeling of its own closers",
                            "per body relabeling of a draw from all closers")):
    stat = "R" if kind in ("free", "half") else "Q3"
    mine = [t[:5] for t in P["plant"](toks, kind, 0)]
    if kind in ("free", "half"):
        other = R["plant_free"](base_nat, rng, 1.0 if kind == "free" else .5)
    else:
        other = R["plant_" + ("class" if kind == "class" else "none")](base_nat, rng)
    a = R["measure"](other, random.Random(6))[stat]
    b = R["measure"](mine, random.Random(6))[stat]
    add(f"{kind} plant", ours, theirs, f"{stat} {a:.3f} -> {b:.3f}")

add("control pass and reading", "free R < .02; 'above the draws and below the lowest natural R'",
    "free R <= .05; 'free of the body' if R <= the half plant's R", "same calls here")

with open("results/t1469/unstated.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows(rows)
for row in rows:
    print(" | ".join(row))
