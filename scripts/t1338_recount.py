"""Recount of T327's manuscript screen.

Usage: t1338_recount.py OUT.json [STEP ...]   each STEP named takes the blind first reading
instead of the reviewed code's convention."""
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from operator import eq
from pathlib import Path

DRAWS = 200
SUBSAMPLES = 10
ZL = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
STEPS = ("drawing", "paragraph", "rosettes", "rank", "sd", "selfpair", "selfline", "nwcap")
FIRST = set()


def clean(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".")
    if "drawing" in FIRST:
        text = text.replace("<~>", ".")
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "")


def parse():
    paras, lang, current = {"A": [], "B": []}, None, None
    for raw in ZL.read_text(encoding="utf-8", errors="replace").splitlines():
        name = r"f\w+" if "rosettes" in FIRST else r"f\d+[rv]\d?"
        page = re.match(rf"<{name}>\s+<!(.*)>", raw)
        if re.match(r"<f\w+>\s", raw) and not page:
            lang = None
        if page:
            found = re.search(r"\$L=([AB])", page.group(1))
            lang, current = (found.group(1) if found else None), None
            continue
        locus = re.match(rf"<{name}\.\w+,(.)(.)\w*>\s+(.*)", raw)
        if not locus or not lang or locus.group(2) != "P":
            continue
        body = locus.group(3)
        if "<%>" in body or current is None or (locus.group(1) == "@" and "paragraph" not in FIRST):
            current = []
            paras[lang].append(current)
        words = [w for w in re.split(r"[.,]", clean(body).strip()) if re.fullmatch("[a-z]+", w)]
        if words:
            current.append(words)
        if "<$>" in body and "paragraph" in FIRST:
            current = None
    return {k: [p for p in v if p] for k, v in paras.items()}


def features(word):
    g = GLYPH.findall(word)
    return {"F": g[0], "L": g[-1], "len": min(len(g), 7), "word": word}


def nw(n):
    return n if "nwcap" in FIRST else min(n, 14)


def relations(paras):
    """name -> (first word ids, partner word ids, group keys), with the words and their lines."""
    words, line_of = [], []
    rel = defaultdict(lambda: ([], [], []))

    def add(name, a, b, key):
        first, second, keys = rel[name]
        first.append(a)
        second.append(b)
        keys.append(key)

    count = 0
    for p, para in enumerate(paras):
        para_lines = []
        for li, line in enumerate(para):
            ids = []
            n = len(line)
            for w in line:
                ids.append(len(words))
                words.append(dict(features(w), nw=nw(n)))
                line_of.append(count)
            count += 1
            para_lines.append(ids)
            for k in (1, 2, 3):
                for i in range(n - k):
                    j = i + k
                    cls = "last" if j == n - 1 else "first" if j == 0 else "second" if j == 1 else "mid"
                    add(f"h{k}", ids[i], ids[j], (p, li, cls))
        for i, ids in enumerate(para_lines):
            for k in (1, 2):
                if i + k >= len(para_lines):
                    continue
                other = para_lines[i + k]
                last = i + k == len(para_lines) - 1
                if k == 2:
                    add("ss2", ids[0], other[0], (p, last))
                    continue
                add("ss", ids[0], other[0], (p, last))
                add("ee", ids[-1], other[-1], (p, last))
                add("es", ids[-1], other[0], (p, last))
                for r in range(0 if "rank" in FIRST else 1, min(len(ids), len(other))):
                    add("ab", ids[r], other[r], (p, last, r if "rank" in FIRST else min(r, 5), r == len(other) - 1))
    return rel, words, line_of


H = ["L-F", "F-F", "L-L", "F-L", "len-len", "word-word"]
PAIRINGS = {
    "h1": H, "h2": H, "h3": H,
    "ss": ["F-F", "L-L", "F-L", "L-F", "len-len", "word-word", "nw-nw"],
    "ss2": ["F-F", "word-word"],
    "ee": ["F-F", "L-L", "F-L", "L-F", "len-len", "word-word"],
    "es": ["L-F", "F-F", "L-L", "word-word"],
    "ab": ["F-F", "L-L", "L-F", "word-word"],
}


def shuffles(first, second, keys, rng, unit):
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key].append(i)
    movable = [g for g in groups.values() if len(g) > 1]
    out = []
    for _ in range(DRAWS):
        perm = list(second)
        for g in movable:
            values = [second[i] for i in g]
            if "selfpair" in FIRST:
                for _try in range(100):
                    rng.shuffle(values)
                    if all(unit[first[i]] != unit[v] for i, v in zip(g, values)):
                        for i, v in zip(g, values):
                            perm[i] = v
                        break
                continue
            rng.shuffle(values)
            for i, v in zip(g, values):
                perm[i] = v
            for i in g:
                if unit[perm[i]] == unit[first[i]]:
                    for _try in range(20):
                        j = rng.choice(g)
                        if unit[perm[j]] != unit[first[i]] and unit[perm[i]] != unit[first[j]]:
                            perm[i], perm[j] = perm[j], perm[i]
                            break
        out.append(perm)
    return out


def mi(table, n):
    rows, cols = Counter(), Counter()
    for (a, b), c in table.items():
        rows[a] += c
        cols[b] += c
    return sum(c / n * math.log2(c * n / (rows[a] * cols[b])) for (a, b), c in table.items())


def moments(values):
    m = sum(values) / len(values)
    s = math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - ("sd" in FIRST)))
    return m, s


def zscore(obs, values):
    m, s = moments(values)
    return (obs - m) / s if s else 0.0


def screen(lang, paras):
    out = {"relations": {}, "cells": [], "sizes": {}}
    rel, words, line_of = relations(paras)
    unit = line_of if "selfline" in FIRST else range(len(words))
    for name, (first, second, keys) in rel.items():
        perms = shuffles(first, second, keys, random.Random(f"{lang}-{name}"),
                         range(len(words)) if name.startswith("h") else unit)
        n = len(first)
        out["sizes"][name] = n
        for pairing in PAIRINGS[name]:
            fa, fb = pairing.split("-")
            a = [words[i][fa] for i in first]
            column = [w[fb] for w in words]
            b = [column[j] for j in second]
            null_b = [[column[j] for j in perm] for perm in perms]
            obs_same = sum(map(eq, a, b))
            null_same = [sum(map(eq, a, x)) for x in null_b]
            m, s = moments(null_same)
            row = {"same_obs": obs_same, "same_E": m, "same_sd": s,
                   "same_oe": obs_same / m if m else 0.0, "same_z": zscore(obs_same, null_same)}
            if pairing != "word-word":
                obs = Counter(zip(a, b))
                tables = [Counter(zip(a, x)) for x in null_b]
                null_mi = [mi(t, n) for t in tables]
                row["mi_z"] = zscore(mi(obs, n), null_mi)
                cells = dict.fromkeys(obs)
                for t in tables:
                    cells.update(dict.fromkeys(t))
                for cell in cells:
                    values = [t[cell] for t in tables]
                    e, sd = moments(values)
                    o = obs[cell]
                    z = (o - e) / sd if sd else 0.0
                    odd = e >= 5 and abs(z) >= 4 and (o > max(values) or o < min(values))
                    if e >= 2 or odd:
                        out["cells"].append({"rel": name, "pairing": pairing, "a": str(cell[0]),
                                             "b": str(cell[1]), "obs": o, "E": e, "sd": sd,
                                             "z": z, "odd": odd})
            out["relations"][f"{name} {pairing}"] = row
        if name == "h1":
            junction = (first, second, perms, words)
            out["conditional"] = conditional(first, second, perms, words)
    out["subsample"] = subsample(lang, junction, out["sizes"]["es"])
    return out


def subsample(lang, junction, size):
    first, second, perms, items = junction
    rng = random.Random(f"{lang}-subsample")
    zs = []
    for _ in range(SUBSAMPLES):
        take = rng.sample(range(len(first)), size)
        a = [items[first[i]]["L"] for i in take]
        obs = mi(Counter(zip(a, [items[second[i]]["F"] for i in take])), size)
        null = [mi(Counter(zip(a, [items[perm[i]]["F"] for i in take])), size) for perm in perms]
        zs.append(zscore(obs, null))
    return zs


def conditional(first, second, perms, items):
    def cmi(a, b, c):
        strata = defaultdict(Counter)
        for x, y, z in zip(a, b, c):
            strata[z][x, y] += 1
        return sum(sum(t.values()) * mi(t, sum(t.values())) for t in strata.values()) / len(a)

    def column(ids, f):
        return [items[i][f] for i in ids]

    last, start = column(first, "L"), column(first, "F")
    cases = {"L-L given next F": lambda s: cmi(last, column(s, "L"), column(s, "F")),
             "F-F given L": lambda s: cmi(start, column(s, "F"), last)}
    return {name: zscore(f(second), [f(p) for p in perms]) for name, f in cases.items()}


def main():
    FIRST.update(sys.argv[2:])
    assert FIRST <= set(STEPS), FIRST
    result = {lang: screen(lang, paras) for lang, paras in parse().items()}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
