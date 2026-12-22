"""T858. Independent recount of T842's once-only counts. Plan: results/t858/plan.md.

Usage: t858_recount.py IVTFF_DIR OUTDIR [variant]
Nothing is imported from T842. Variants: base; gapjoin (exploratory, `<~>` joins its neighbors).
"""
import collections
import csv
import hashlib
import json
import re
import sys
from math import sqrt
from pathlib import Path

import numpy as np

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
HEADER = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LOCUS = re.compile(r"^<(f\w+)\.[^,>]+,.P.?>\s*(.*)")
UNIT = re.compile(r"@\d+;|c[tkpf]h|ch|sh|.")


def words_of(text, variant):
    """Glyph-unit tuples of one locus text, in written order."""
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", " ").replace("<~>", "" if variant == "gapjoin" else " ")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    out = []
    for w in re.split(r"[.,\s]+", text):
        if w:
            out.append(tuple(UNIT.findall(w)))
    return out


def read(path, variant):
    """Per language: list of pages; page = list of (words, first, last). Plus type counts over all."""
    types = collections.Counter()
    pages = collections.defaultdict(dict)
    lang, where = None, {}
    for no, line in enumerate(path.read_bytes().decode("latin-1").splitlines(), 1):
        if m := HEADER.match(line):
            lang = dict(re.findall(r"\$(\w)=(\S+)", m[2])).get("L")
        elif m := LOCUS.match(line):
            raw = m[2]
            ws = words_of(raw, variant)
            if not ws:
                continue
            types.update(ws)
            pages[lang].setdefault(m[1], []).append((ws, "<%>" in raw, "<$>" in raw, no))
    return types, {k: list(v.values()) for k, v in pages.items()}


def lev(a, b):
    row = list(range(len(b) + 1))
    for i, u in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, v in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (u != v))
    return row[-1]


def splits(w, common):
    return any(w[:i] in common and w[i:] in common for i in range(1, len(w)))


def near_by_hash(words):
    """Pairs at distance 1 by wildcard keys, an independent method from lev."""
    keys = collections.defaultdict(set)
    for n, w in enumerate(words):
        for i in range(len(w)):
            keys[("s", w[:i], w[i + 1:])].add(n)       # substitution or equal (wildcard at i)
        for i in range(len(w) + 1):
            keys[("i", w[:i], w[i:])].add(n)           # a word one longer deletes to this stem
    edges = set()
    # same length: share a wildcard key and differ
    for k, ids in keys.items():
        if k[0] == "s":
            ids = sorted(ids)
            for x in range(len(ids)):
                for y in range(x + 1, len(ids)):
                    if words[ids[x]] != words[ids[y]]:
                        edges.add((ids[x], ids[y]))
    # length differs by one: deleting one unit of the longer gives the shorter
    short = {w: n for n, w in enumerate(words)}
    for n, w in enumerate(words):
        for i in range(len(w)):
            s = w[:i] + w[i + 1:]
            if s in short and short[s] != n:
                edges.add(tuple(sorted((n, short[s]))))
    return edges


def analyse(name, path, variant, log):
    types, pages = read(path, variant)
    common = {w for w, n in types.items() if n >= 5}
    B = pages["B"]
    # slots
    rows = []   # per slot: dict
    lines = []  # per line: list of (k, slotindex or None, word)
    for p, page in enumerate(B):
        N = len(page)
        for n, (ws, first, last, no) in enumerate(page):
            L = []
            for k, w in enumerate(ws):
                if any("?" in u for u in w):
                    continue
                slot = 0 if k == 0 else 2 if k == len(ws) - 1 else 1
                cell = (p, 3 * n // N, first, last, slot, min(max(len(w), 2), 8))
                L.append((k, len(rows)))
                rows.append((w, cell, no, k))
            lines.append(L)
    words = [r[0] for r in rows]
    once = [i for i, w in enumerate(words) if types[w] == 1]
    onceset = set(once)
    unsplit = {i for i in once if not splits(words[i], common)}
    cellsize = collections.Counter(r[1] for r in rows)
    onecell = collections.Counter(rows[i][1] for i in once)
    movable = [i for i in once if cellsize[rows[i][1]] > onecell[rows[i][1]]]
    # direct count
    X = Xu = X1 = 0
    cases = []
    for L in lines:
        for a in range(len(L)):
            for b in range(a + 1, len(L)):
                (ka, ia), (kb, ib) = L[a], L[b]
                if kb - ka < 2 or ia not in onceset or ib not in onceset:
                    continue
                d = lev(words[ia], words[ib])
                if d == 1:
                    X1 += 1
                else:
                    X += 1
                    Xu += (ia in unsplit and ib in unsplit)
                    cases.append((rows[ia][2], "".join(words[ia]), "".join(words[ib])))
    # near graph, two methods
    ow = [words[i] for i in once]
    edges = near_by_hash(ow)
    dp_edges = set()
    bylen = collections.defaultdict(list)
    for n, w in enumerate(ow):
        bylen[len(w)].append(n)
    for n, w in enumerate(ow):
        for m in bylen[len(w)] + bylen.get(len(w) + 1, []):
            if m != n and lev(w, ow[m]) == 1:
                dp_edges.add(tuple(sorted((n, m))))
    # exact expectation under exchange within cells
    cellof = {i: rows[i][1] for i in range(len(rows))}
    cid = {}
    for r in rows:
        cid.setdefault(r[1], len(cid))
    cell_n = collections.Counter(cid[r[1]] for r in rows)
    O = collections.Counter(cid[rows[i][1]] for i in once)
    Ou = collections.Counter(cid[rows[i][1]] for i in unsplit)
    onepos = {i: n for n, i in enumerate(once)}
    N12, N12u = collections.Counter(), collections.Counter()
    for a, b in edges:
        ca, cb = cid[rows[once[a]][1]], cid[rows[once[b]][1]]
        key = tuple(sorted((ca, cb)))
        N12[key] += 1
        if once[a] in unsplit and once[b] in unsplit:
            N12u[key] += 1
    M = collections.Counter()
    for L in lines:
        for a in range(len(L)):
            for b in range(a + 1, len(L)):
                if L[b][0] - L[a][0] >= 2:
                    M[tuple(sorted((cid[rows[L[a][1]][1]], cid[rows[L[b][1]][1]])))] += 1
    EX = EXu = EX1 = 0.0
    for (c1, c2), m in M.items():
        n1, n2 = cell_n[c1], cell_n[c2]
        if c1 != c2:
            den = n1 * n2
            near, nearu = N12[(c1, c2)], N12u[(c1, c2)]
            EX += m * (O[c1] * O[c2] - near) / den
            EXu += m * (Ou[c1] * Ou[c2] - nearu) / den
            EX1 += m * near / den
        else:
            den = n1 * (n1 - 1)
            near, nearu = 2 * N12[(c1, c1)], 2 * N12u[(c1, c1)]
            EX += m * (O[c1] * (O[c1] - 1) - near) / den
            EXu += m * (Ou[c1] * (Ou[c1] - 1) - nearu) / den
            EX1 += m * near / den
    res = {"words": len(words), "types": len(types), "once": len(once), "movable": len(movable),
           "unsplit": len(unsplit), "split": len(once) - len(unsplit), "X": X, "Xu": Xu, "X1": X1,
           "cells": len(cid), "cells with once-only": len(O), "once cells with a mate": sum(
               1 for c in O if cell_n[c] > O[c]),
           "E_exact": EX, "Eu_exact": EXu, "E1_exact": EX1,
           "edges_hash": len(edges), "edges_dp": len(dp_edges), "edges_agree": edges == dp_edges,
           "lines": len(lines), "pages": len(B), "cases": cases}
    # own shuffle
    rng = np.random.default_rng(858)
    cellarr = np.array([cid[r[1]] for r in rows])
    ids = np.full(len(rows), -1, np.int32)
    ids[once] = np.arange(len(once))
    nearm = np.zeros((len(once), len(once)), bool)
    for a, b in edges:
        nearm[a, b] = nearm[b, a] = True
    whole = np.array([i in unsplit for i in once])
    pi, pj = [], []
    for L in lines:
        for a in range(len(L)):
            for b in range(a + 1, len(L)):
                if L[b][0] - L[a][0] >= 2:
                    pi.append(L[a][1]); pj.append(L[b][1])
    pi, pj = np.array(pi), np.array(pj)

    def count(arr):
        a, b = ids[arr[pi]], ids[arr[pj]]
        keep = (a >= 0) & (b >= 0)
        a, b = a[keep], b[keep]
        al = nearm[a, b]
        return int((~al).sum()), int((~al & whole[a] & whole[b]).sum())

    real = count(np.arange(len(rows)))
    assert real == (X, Xu), (real, X, Xu)
    order = np.argsort(cellarr, kind="stable")
    draws = []
    for _ in range(999):
        arr = np.empty(len(rows), np.int64)
        arr[np.argsort(cellarr + rng.random(len(rows)) * .999999)] = order
        draws.append(count(arr))
    d = np.array(draws)
    res["mc_E"], res["mc_SD"] = float(d[:, 0].mean()), float(d[:, 0].std())
    res["mc_p"] = float((1 + (d[:, 0] >= X).sum()) / 1000)
    res["mc_Eu"] = float(d[:, 1].mean())
    res["mc_pu"] = float((1 + (d[:, 1] >= Xu).sum()) / 1000)
    res["R_exact"] = X / EX - 1
    res["Ru_exact"] = Xu / EXu - 1
    res["digest"] = hashlib.sha256(path.read_bytes()).hexdigest()
    res["splitexamples"] = ["".join(words[i]) for i in once if i not in unsplit][:5]
    return res


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    variant = sys.argv[3] if len(sys.argv) > 3 else "base"
    out.mkdir(parents=True, exist_ok=True)
    allres = {}
    for name, f in FILES.items():
        allres[name] = analyse(name, ivtff / f, variant, None)
        r = allres[name]
        print(name, variant, {k: (round(v, 4) if isinstance(v, float) else v)
                              for k, v in r.items() if k not in ("cases", "splitexamples")}, flush=True)
    (out / f"recount_{variant}.json").write_text(json.dumps(allres, indent=1, default=str))


if __name__ == "__main__":
    main()
