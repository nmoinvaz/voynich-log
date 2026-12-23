#!/usr/bin/env python3
"""T1452: independent recount of T413e (re-dipping rhythm in doubtful readings).

usage: t1452_recount.py DL OUT [--draws N] [--seed S] [--plant-seeds K] [--set key=value ...]
"""
import argparse
import ctypes
import hashlib
import json
import math
import os
import random
import re
import statistics
from operator import mul

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
PERIODS = range(20, 121)
MAXD = 240
COS = [[math.cos(2 * math.pi * d / p) for d in range(MAXD + 1)] for p in PERIODS]
SIN = [[math.sin(2 * math.pi * d / p) for d in range(MAXD + 1)] for p in PERIODS]
KINDS = ["voynich", "dip35", "dip70", "uniform", "lineend"]

LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.(\w+),(.)(..)[^>]*>\s*(.*)$")
UNIT = re.compile(r"\[[^\]]*\]|@\d+;|.")

CONVENTIONS = {
    "space": "1",        # characters each '.' or ',' occupies
    "stream": "para",    # para | page
    "lineend": 5,
    "linebreak": 0,      # characters between joined lines
}


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def units(text, conv):
    """(number of characters, offsets of doubt events) of one locus."""
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"[{}\s]", "", text)
    n, events = 0, []
    for u in UNIT.findall(text):
        if u in ".,":
            n += int(conv["space"])
            continue
        if u == "?" or u.startswith("["):
            events.append(n)
        n += 1
    return n, events


def load(path, conv):
    """Paragraphs: lists of (file line number, length, event offsets)."""
    paras, cur, page = [], [], None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for no, raw in enumerate(fh, 1):
            m = LOCUS.match(raw.rstrip("\n"))
            if not m or m.group(4)[0] != "P":
                continue
            text = re.sub(r"<![^>]*>", "", m.group(5))
            starts = "<%>" in text or m.group(1) != page
            if conv["stream"] == "page":
                starts = m.group(1) != page
            if starts and cur:
                paras.append(cur)
                cur = []
            page = m.group(1)
            n, events = units(text, conv)
            cur.append((no, n, events))
            if "<$>" in text and conv["stream"] == "para":
                paras.append(cur)
                cur = []
    if cur:
        paras.append(cur)
    return paras


def starts_of(para, conv):
    out, at = [], 0
    for _, n, _ in para:
        out.append(at)
        at += n + int(conv["linebreak"])
    return out


def add_pairs(counts, starts, patterns):
    ev = [(starts[i] + o, i) for i, pat in enumerate(patterns) for o in pat]
    ev.sort()
    for a, (x, i) in enumerate(ev):
        for y, j in ev[a + 1:]:
            if y - x > MAXD:
                break
            if i != j:
                counts[y - x] += 1


def rmax(counts):
    n = sum(counts)
    best, bp = 0.0, None
    for p, c, s in zip(PERIODS, COS, SIN):
        r = (sum(map(mul, counts, c)) ** 2 + sum(map(mul, counts, s)) ** 2) / n
        if r > best:
            best, bp = r, p
    return n, best, bp


def score(paras, patterns, conv, draws, seed):
    starts = [starts_of(p, conv) for p in paras]
    counts = [0] * (MAXD + 1)
    for st, pats in zip(starts, patterns):
        add_pairs(counts, st, pats)
    pairs, obs, bp = rmax(counts)
    rng = random.Random(seed)
    null = []
    movable = [(st, pats) for st, pats in zip(starts, patterns) if len(pats) > 1 and any(pats)]
    for _ in range(draws):
        counts = [0] * (MAXD + 1)
        for st, pats in movable:
            perm = list(pats)
            rng.shuffle(perm)
            add_pairs(counts, st, perm)
        null.append(rmax(counts)[1])
    mean = statistics.fmean(null)
    sd = statistics.stdev(null)
    hits = sum(x >= obs for x in null)
    s = obs / mean
    p = (1 + hits) / (draws + 1)
    return {
        "events": sum(len(x) for pats in patterns for x in pats),
        "pairs": pairs, "best_p": bp, "rmax": obs, "null_mean": mean, "null_sd": sd,
        "S": s, "se_S": s * sd / (mean * math.sqrt(draws)),
        "hits": hits, "draws": draws, "p": p, "se_p": math.sqrt(p * (1 - p) / draws),
    }


def plant(paras, kind, total, conv, seed):
    """Event offsets per paragraph and line, `total` events planted."""
    pool = []
    for k, para in enumerate(paras):
        st = starts_of(para, conv)
        for i, (_, n, _) in enumerate(para):
            for o in range(n):
                x = st[i] + o
                if kind.startswith("dip"):
                    c = int(kind[3:])
                    ok = 5 * (x % c) >= 4 * c
                elif kind == "lineend":
                    ok = o >= n - int(conv["lineend"])
                else:
                    ok = True
                if ok:
                    pool.append((k, i, o))
    out = [[[] for _ in para] for para in paras]
    for k, i, o in random.Random(seed).sample(pool, total):
        out[k][i].append(o)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--draws", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1452)
    ap.add_argument("--plant-seeds", type=int, default=20)
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    below_normal()
    conv = dict(CONVENTIONS)
    for kv in a.set:
        key, value = kv.split("=", 1)
        if key not in conv:
            ap.error("unknown convention " + key)
        conv[key] = value
    os.makedirs(a.out, exist_ok=True)
    out = {"conventions": {k: str(v) for k, v in conv.items()}, "draws": a.draws,
           "seed": a.seed, "plant_seeds": a.plant_seeds, "sha256": {}, "rows": {}}
    for name, fname in FILES.items():
        path = os.path.join(a.dl, fname)
        with open(path, "rb") as fh:
            out["sha256"][fname] = hashlib.sha256(fh.read()).hexdigest()
        paras = load(path, conv)
        real = [[e for _, _, e in para] for para in paras]
        total = sum(len(x) for pats in real for x in pats)
        out["rows"][name] = {
            "paragraphs": len(paras), "lines": sum(map(len, paras)),
            "chars": sum(n for para in paras for _, n, _ in para),
            "event_lines": [[no, len(e)] for para in paras for no, _, e in para if e],
        }
        for kind in KINDS:
            runs = []
            for k in range(1 if kind == "voynich" else max(1, a.plant_seeds)):
                pats = real if kind == "voynich" else plant(paras, kind, total, conv, a.seed + k)
                runs.append(score(paras, pats, conv, a.draws, a.seed))
            row = dict(runs[0])
            if len(runs) > 1:
                for key in ("pairs", "S", "p", "best_p"):
                    values = [r[key] for r in runs]
                    row["spread_" + key] = {"mean": statistics.fmean(values),
                                            "sd": statistics.stdev(values),
                                            "min": min(values), "max": max(values)}
            out["rows"][name][kind] = row
            print(name, kind, row["events"], row["pairs"], row["best_p"],
                  "%.2f" % row["S"], "%.4f" % row["p"], flush=True)
    with open(os.path.join(a.out, "recount.json"), "w", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
