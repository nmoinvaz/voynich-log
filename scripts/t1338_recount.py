"""Recount of T327's manuscript screen from the report and task rows."""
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


def clean(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "")


def parse():
    paras, lang, current = {"A": [], "B": []}, None, None
    for raw in ZL.read_text(encoding="utf-8", errors="replace").splitlines():
        page = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if page:
            found = re.search(r"\$L=([AB])", page.group(1))
            lang, current = (found.group(1) if found else None), None
            continue
        locus = re.match(r"<f\w+\.\w+,(.)(.)\w*>\s+(.*)", raw)
        if not locus or not lang or locus.group(2) != "P":
            continue
        body = locus.group(3)
        if "<%>" in body or current is None:
            current = []
            paras[lang].append(current)
        words = [w for w in re.split(r"[.,]", clean(body).strip()) if re.fullmatch("[a-z]+", w)]
        if words:
            current.append(words)
        if "<$>" in body:
            current = None
    return {k: [p for p in v if p] for k, v in paras.items()}


def features(word):
    g = GLYPH.findall(word)
    return {"F": g[0], "L": g[-1], "len": min(len(g), 7), "word": word}


def relations(paras):
    """name -> (first ids, partner ids, group keys, item features)."""
    words, lines = [], []
    rel = defaultdict(lambda: ([], [], [], None))

    def add(name, a, b, key):
        first, second, keys, _ = rel[name]
        first.append(a)
        second.append(b)
        keys.append(key)

    start_items, end_items = [], []
    for p, para in enumerate(paras):
        para_lines = []
        for li, line in enumerate(para):
            ids = []
            for w in line:
                ids.append(len(words))
                words.append(features(w))
            para_lines.append((len(lines), ids))
            n = len(ids)
            lines.append(ids)
            start_items.append(dict(words[ids[0]], nw=n))
            end_items.append(dict(words[ids[-1]], nw=n))
            for k in (1, 2, 3):
                for i in range(n - k):
                    j = i + k
                    cls = "last" if j == n - 1 else "first" if j == 0 else "second" if j == 1 else "mid"
                    add(f"h{k}", ids[i], ids[j], (p, li, cls))
        for i, (a, ids) in enumerate(para_lines):
            for k, names in ((1, ("ss", "ee", "es")), (2, ("ss2",))):
                if i + k >= len(para_lines):
                    continue
                b, other = para_lines[i + k]
                last = i + k == len(para_lines) - 1
                for name in names:
                    add(name, a, b, (p, last))
                if k == 1:
                    for r in range(min(len(ids), len(other))):
                        add("ab", ids[r], other[r], (p, last, r, r == len(other) - 1))
    items = {"h1": (words, words), "h2": (words, words), "h3": (words, words), "ab": (words, words),
             "ss": (start_items, start_items), "ss2": (start_items, start_items),
             "ee": (end_items, end_items), "es": (end_items, start_items)}
    return {name: (v[0], v[1], v[2], items[name]) for name, v in rel.items()}


H = ["L-F", "F-F", "L-L", "F-L", "len-len", "word-word"]
PAIRINGS = {
    "h1": H, "h2": H, "h3": H,
    "ss": ["F-F", "L-L", "F-L", "L-F", "len-len", "word-word", "nw-nw"],
    "ss2": ["F-F", "word-word"],
    "ee": ["F-F", "L-L", "F-L", "L-F", "len-len", "word-word"],
    "es": ["L-F", "F-F", "L-L", "word-word"],
    "ab": ["F-F", "L-L", "L-F", "word-word"],
}


def shuffles(first, second, keys, rng):
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key].append(i)
    movable = [g for g in groups.values() if len(g) > 1]
    out = []
    for _ in range(DRAWS):
        perm = list(second)
        for g in movable:
            values = [second[i] for i in g]
            for _try in range(100):
                rng.shuffle(values)
                if all(first[i] != v for i, v in zip(g, values)):
                    for i, v in zip(g, values):
                        perm[i] = v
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
    s = math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))
    return m, s


def zscore(obs, values):
    m, s = moments(values)
    return (obs - m) / s if s else 0.0


def screen(lang, paras):
    out = {"relations": {}, "cells": [], "sizes": {}}
    for name, (first, second, keys, (ia, ib)) in relations(paras).items():
        perms = shuffles(first, second, keys, random.Random(f"{lang}-{name}"))
        n = len(first)
        out["sizes"][name] = n
        for pairing in PAIRINGS[name]:
            fa, fb = pairing.split("-")
            a = [ia[i][fa] for i in first]
            column = [item[fb] for item in ib]
            b = [column[j] for j in second]
            null_b = [[column[j] for j in perm] for perm in perms]
            obs_same = sum(map(eq, a, b))
            null_same = [sum(map(eq, a, x)) for x in null_b]
            m, s = moments(null_same)
            row = {"same_obs": obs_same, "same_E": m, "same_sd": s,
                   "same_oe": obs_same / m if m else 0.0, "same_z": zscore(obs_same, null_same)}
            if pairing not in ("word-word", "nw-nw"):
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
            junction = (first, second, perms, ia)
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


def main():
    result = {lang: screen(lang, paras) for lang, paras in parse().items()}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


main()
