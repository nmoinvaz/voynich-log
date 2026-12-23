"""Recount of the stroke-count hand test. Usage: t1470_recount.py IVTFF_DIR OUT.json [--opt ...]"""
import argparse
import json
import math
import random
import re

STRENGTHS = (.15, .20, .30, .40, .60)
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
CELLS = [(t, g, s) for t in ("ZL", "IT") for g in ("e", "i") for s in ("all B", "herbal B")]


def read_pages(path, loader, gaps, words_rule):
    pages, meta = {}, {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            head = re.match(r"<(f[^.>]+)>\s", line)
            if head:
                meta[head[1]] = dict(re.findall(r"\$(\w)=(\w)", line))
                continue
            loc = re.match(r"<(f[^.>]+)\.[^,>]+,.(\w)[^>]*>\s+(.*)", line)
            if not loc or loc[2] != "P":
                continue
            text = loc[3]
            text = text.replace("<->", "" if gaps == "join" else ".")
            text = text.replace("<~>", "." if gaps == "space" else "")  # "code": <-> splits, <~> joins
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
            if loader == "logged":
                text = re.sub(r"\{[^}]*\}", "", text)
            else:
                text = text.replace("{", "").replace("}", "")
            text = re.sub(r"@\d+;", "*", text)
            words = [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]
            if words_rule == "letters":
                words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
            pages.setdefault(loc[1], []).extend(words)
    return pages, meta


def tokens(pages, meta, glyph, labelset):
    """[(page, hand, frame, mark)] for words with exactly one run of the glyph."""
    out = []
    for page, words in pages.items():
        m = meta.get(page, {})
        if m.get("L") != "B" or m.get("H") not in ("2", "3", "5"):
            continue
        if labelset == "herbal B" and m.get("I") != "H":
            continue
        for w in words:
            runs = list(re.finditer(glyph + "+", w))
            if len(runs) != 1:
                continue
            a, b = runs[0].span()
            out.append((page, m["H"], w[:a] + "#" + w[b:], int(b - a >= 2)))
    return out


def summarize(toks):
    total, long_ = {}, {}
    for _, _, f, x in toks:
        total[f] = total.get(f, 0) + 1
        long_[f] = long_.get(f, 0) + x
    resid, slots, hand, obs, exp = {}, {}, {}, {}, {}
    for page, h, f, x in toks:
        if not 0 < long_[f] < total[f]:
            continue
        rate = long_[f] / total[f]
        resid[page] = resid.get(page, 0.0) + x - rate
        slots[page] = slots.get(page, 0) + 1
        hand[page] = h
        obs[h] = obs.get(h, 0) + x
        exp[h] = exp.get(h, 0.0) + rate
    order = sorted(slots)
    oe = {h: obs[h] / exp[h] for h in sorted(obs)}
    return [resid[p] for p in order], [slots[p] for p in order], [hand[p] for p in order], oe


def statistic(groups, resid, slots):
    total = 0.0
    for idx in groups:
        r = sum(resid[i] for i in idx)
        n = sum(slots[i] for i in idx)
        total += r * r / n
    return total


def test(toks, nperm, rng, boot=0):
    resid, slots, labels, oe = summarize(toks)
    bounds, start = [], 0
    for h in sorted(set(labels)):
        c = labels.count(h)
        bounds.append((start, start + c))
        start += c
    observed = statistic([[i for i, l in enumerate(labels) if l == h] for h in sorted(set(labels))], resid, slots)
    idx = list(range(len(labels)))
    null = []
    for _ in range(nperm):
        rng.shuffle(idx)
        null.append(statistic([idx[a:b] for a, b in bounds], resid, slots))
    z = zscore(observed, null)
    res = {"z": z, "pages": len(labels), "tokens": sum(slots), "oe": oe}
    if boot:
        zs = [zscore(observed, rng.choices(null, k=len(null))) for _ in range(boot)]
        res["z_se"] = sd(zs)
    return res


def sd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def zscore(observed, null):
    s = sd(null)
    return (observed - sum(null) / len(null)) / s if s else 0.0


def shuffle_within_frame(toks, rng):
    byframe = {}
    for i, t in enumerate(toks):
        byframe.setdefault(t[2], []).append(i)
    out = list(toks)
    for idx in byframe.values():
        marks = [toks[i][3] for i in idx]
        rng.shuffle(marks)
        for i, x in zip(idx, marks):
            p, h, f, _ = toks[i]
            out[i] = (p, h, f, x)
    return out


def plant(toks, direction, s, rng):
    frm, to = (0, 1) if direction == "up" else (1, 0)
    return [(p, h, f, to if h == "3" and x == frm and rng.random() < s else x) for p, h, f, x in toks]


def condition(toks, direction, s, rng, draws, nperm):
    zs, oes = [], []
    for _ in range(draws):
        t = shuffle_within_frame(toks, rng)
        if direction:
            t = plant(t, direction, s, rng)
        r = test(t, nperm, rng)
        zs.append(r["z"])
        oes.append(r["oe"].get("3", 0.0))
    hits = sum(z >= 5 for z in zs) if direction else sum(z < 3 for z in zs)
    return {"hits": hits, "draws": draws, "oe": sum(oes) / draws, "oe_se": sd(oes) / math.sqrt(draws)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    ap.add_argument("--loader", default="logged", choices=("logged", "committed"))
    ap.add_argument("--gaps", default="space", choices=("space", "join", "code"))
    ap.add_argument("--words", default="no-query", choices=("no-query", "letters"))
    ap.add_argument("--nperm", type=int, default=2000)
    ap.add_argument("--draws", type=int, default=20)
    ap.add_argument("--plant-nperm", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1470)
    a = ap.parse_args()
    data = {k: read_pages(a.ivtff + "/" + v, a.loader, a.gaps, a.words) for k, v in FILES.items()}
    cells = []
    for tr, glyph, labelset in CELLS:
        key = f"{a.seed}|{tr}|{glyph}|{labelset}"
        toks = tokens(*data[tr], glyph, labelset)
        cell = {"tr": tr, "glyph": glyph, "set": labelset,
                "voynich": test(toks, a.nperm, random.Random(key + "|v"), boot=500),
                "neg": condition(toks, None, 0, random.Random(key + "|neg"), a.draws, a.plant_nperm)}
        for d in ("up", "down"):
            for s in STRENGTHS:
                cell[f"{d} {s:.2f}"] = condition(toks, d, s, random.Random(f"{key}|{d}|{s}"), a.draws, a.plant_nperm)
        cells.append(cell)
        v = cell["voynich"]
        print(tr, glyph, labelset, f"z {v['z']:.2f} pages {v['pages']} tokens {v['tokens']}", flush=True)
    with open(a.out, "w") as fh:
        json.dump({"args": {k: v for k, v in vars(a).items() if k not in ("ivtff", "out")}, "cells": cells},
                  fh, indent=1, sort_keys=True)
        fh.write("\n")


main()
