#!/usr/bin/env python3
"""T1452: independent recount of T413e (re-dipping rhythm in doubtful readings).

usage: t1452_recount.py DL OUT [--reading blind|reviewed] [--replay] [--draws N] [--seed S]
                        [--plant-seeds K] [--set key=value ...]

The default reading is the blind pass. "reviewed" holds the conventions T413e's code uses for
steps its report does not state. --replay also uses that code's seeds and draw order.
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

CONVENTIONS = {          # blind pass
    "pages": "all",      # all | frv (f<n>r/v pages only)
    "parastart": "page", # page: <%> or a new page | at: <%> or an @ locus
    "stream": "para",    # para | page
    "chars": "all",      # all | az (letters, '?' and @nnn; only)
    "space": 1,          # characters each '.' or ',' occupies when chars=all
    "alt": "one",        # one | first (length of the first alternative)
    "merge": 0,          # join events this close on one line
    "minlines": 1,       # drop shorter paragraphs
    "pstep": 1,
    "norm": "maxmean",   # maxmean: max R / mean max R | perp: max over P of R(P) / mean R(P)
    "perm": "offset",    # offset | relative
    "plant": "total",    # total | para (each paragraph keeps its event count)
    "dip": "grid",       # grid | jitter (random phase, cycle sd 15%)
    "lineend": "chars5", # chars5 | pct15
}
REVIEWED = dict(CONVENTIONS, pages="frv", parastart="at", chars="az", alt="first", merge=2,
                minlines=2, pstep=2, norm="perp", perm="relative", plant="para", dip="jitter",
                lineend="pct15")
REPLAY_SEED = 413
REPLAY_PLANT = {"dip35": 425, "dip70": 425, "uniform": 420, "lineend": 422}


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def units(text, conv):
    """(number of characters, offsets of doubt events) of one locus."""
    text = re.sub(r"<[^>]*>", "", text)
    az = conv["chars"] == "az"
    if not az:
        text = re.sub(r"[{}\s]", "", text)
    n, events = 0, []
    for u in UNIT.findall(text):
        if u[0] == "[" and len(u) > 1:
            parts = re.split(r"[:|]", u[1:-1])
            if az and len(parts) == 1:
                n += len(re.findall(r"[a-z?]|@\d+;", parts[0]))
                continue
            events.append(n)
            width = len(re.findall(r"[a-z?]|@\d+;", parts[0]))
            n += max(1, width) if conv["alt"] == "first" else 1
        elif u == "?":
            events.append(n)
            n += 1
        elif u[0] == "@" and len(u) > 1:
            n += 1
        elif az:
            n += "a" <= u <= "z"
        elif u in ".,":
            n += int(conv["space"])
        else:
            n += 1
    kept = []
    for e in events:
        if not kept or not int(conv["merge"]) or e - kept[-1] > int(conv["merge"]):
            kept.append(e)
    return n, kept


def load(path, conv):
    """Paragraphs: lists of (file line number, length, event offsets)."""
    paras, cur, page = [], [], None
    with open(path, encoding="utf-8") as fh:
        for no, raw in enumerate(fh, 1):
            m = LOCUS.match(raw.rstrip("\n"))
            if not m or m.group(4)[0] != "P":
                continue
            if conv["pages"] == "frv" and not re.fullmatch(r"f\d+[rv]\d?", m.group(1)):
                continue
            body = m.group(5)
            text = re.sub(r"<![^>]*>", "", body)
            new_page, page = m.group(1) != page, m.group(1)
            if conv["stream"] == "page":
                starts = new_page
            elif conv["parastart"] == "at":
                starts = "<%>" in body or m.group(3) == "@"
            else:
                starts = "<%>" in text or new_page
            if starts and cur:
                paras.append(cur)
                cur = []
            n, events = units(text, conv)
            cur.append((no, n, events))
            if "<$>" in body and conv["stream"] == "para":
                paras.append(cur)
                cur = []
    if cur:
        paras.append(cur)
    return [p for p in paras if len(p) >= int(conv["minlines"])]


def starts_of(para):
    out, at = [], 0
    for _, n, _ in para:
        out.append(at)
        at += n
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


def rvector(counts, conv):
    """(pairs, [R(P)]) for P = 20, 20 + step, ..., 120."""
    n = sum(counts)
    step = int(conv["pstep"])
    if not n:
        return 0, [0.0] * len(PERIODS[::step])
    return n, [(sum(map(mul, counts, c)) ** 2 + sum(map(mul, counts, s)) ** 2) / n
               for c, s in zip(COS[::step], SIN[::step])]


def shuffled(para, pats, conv, rng):
    if conv["perm"] == "offset":
        if len(pats) < 2 or not any(pats):
            return pats
        pats = list(pats)
        rng.shuffle(pats)
        return pats
    rel = [[e / max(n, 1) for e in pat] for (_, n, _), pat in zip(para, pats)]
    rng.shuffle(rel)
    return [sorted(min(n - 1, int(x * n)) for x in pat) for (_, n, _), pat in zip(para, rel)]


def score(paras, patterns, conv, draws, rng):
    starts = [starts_of(p) for p in paras]
    counts = [0] * (MAXD + 1)
    for st, pats in zip(starts, patterns):
        add_pairs(counts, st, pats)
    pairs, obs = rvector(counts, conv)
    null = []
    for _ in range(draws):
        counts = [0] * (MAXD + 1)
        for para, st, pats in zip(paras, starts, patterns):
            add_pairs(counts, st, shuffled(para, pats, conv, rng))
        null.append(rvector(counts, conv)[1])
    periods = PERIODS[::int(conv["pstep"])]
    if conv["norm"] == "perp":
        mean = [math.fsum(v[k] for v in null) / draws or 1e-12 for k in range(len(periods))]
        stat = [max(x / m for x, m in zip(v, mean)) for v in null]
        best = max(range(len(periods)), key=lambda k: obs[k] / mean[k])
        s, centre = obs[best] / mean[best], mean[best]
        sd = statistics.stdev(v[best] for v in null)
    else:
        stat = [max(v) for v in null]
        best = max(range(len(periods)), key=lambda k: obs[k])
        centre = math.fsum(stat) / draws
        sd = statistics.stdev(stat)
        s = obs[best] / centre
        stat = [x / centre for x in stat]
    hits = sum(x >= s for x in stat)
    p = (1 + hits) / (draws + 1)
    return {
        "events": sum(len(x) for pats in patterns for x in pats),
        "pairs": pairs, "best_p": periods[best], "r_best": obs[best], "null_mean": centre,
        "null_sd": sd, "S": s, "se_S": s * sd / (centre * math.sqrt(draws)),
        "hits": hits, "near_ties": sum(abs(x - s) <= 1e-9 * s for x in stat),
        "draws": draws, "p": p, "se_p": math.sqrt(p * (1 - p) / draws),
    }


def dip_positions(total, cycle, conv, rng):
    """Positions 0..total-1 that fall in the last fifth of a dip cycle."""
    if conv["dip"] == "grid":
        return [x for x in range(total) if 5 * (x % cycle) >= 4 * cycle]
    faint, x = [], -rng.uniform(0, cycle)
    while x < total:
        length = max(5.0, rng.gauss(cycle, .15 * cycle))
        faint.extend(i for i in range(int(x + .8 * length), int(x + length)) if 0 <= i < total)
        x += length
    return faint or list(range(total))


def candidates(para, kind, conv, rng):
    """Stream positions of one paragraph where a plant may put an event."""
    total = sum(n for _, n, _ in para)
    if kind.startswith("dip"):
        return dip_positions(total, int(kind[3:]), conv, rng)
    if kind == "uniform":
        return list(range(total))
    out = []
    for st, (_, n, _) in zip(starts_of(para), para):
        first = n - 5 if conv["lineend"] == "chars5" else int(.85 * n)
        out.extend(st + i for i in range(max(first, 0), n))
    return out


def split(para, picks):
    return [[x - st for x in picks if st <= x < st + n]
            for st, (_, n, _) in zip(starts_of(para), para)]


def plant(paras, kind, conv, seed):
    """Event offsets per paragraph and line."""
    rng = random.Random(seed)
    if conv["plant"] == "para":
        out = []
        for para in paras:
            want = sum(len(e) for _, _, e in para)
            pool = candidates(para, kind, conv, rng)
            picks = sorted(rng.sample(pool, min(want, len(pool)))) if pool else []
            out.append(split(para, picks))
        return out
    pool = [(k, x) for k, para in enumerate(paras) for x in candidates(para, kind, conv, rng)]
    picks = [[] for _ in paras]
    for k, x in rng.sample(pool, sum(len(e) for p in paras for _, _, e in p)):
        picks[k].append(x)
    return [split(para, sorted(v)) for para, v in zip(paras, picks)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--reading", choices=["blind", "reviewed"], default="blind")
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--draws", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1452)
    ap.add_argument("--plant-seeds", type=int, default=20)
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    below_normal()
    conv = dict(CONVENTIONS if a.reading == "blind" else REVIEWED)
    if a.replay:
        a.seed, a.plant_seeds = REPLAY_SEED, 1
    for kv in a.set:
        key, value = kv.split("=", 1)
        if key not in conv:
            ap.error("unknown convention " + key)
        conv[key] = value
    os.makedirs(a.out, exist_ok=True)
    out = {"conventions": {k: str(v) for k, v in conv.items()}, "draws": a.draws,
           "reading": a.reading, "replay": a.replay,
           "seed": a.seed, "plant_seeds": a.plant_seeds, "sha256": {}, "rows": {}}
    shared = random.Random(REPLAY_SEED)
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
        for kind in KINDS[1:] + KINDS[:1]:
            runs = []
            for k in range(1 if kind == "voynich" else max(1, a.plant_seeds)):
                if kind == "voynich":
                    pats = real
                else:
                    seed = REPLAY_PLANT[kind] if a.replay else a.seed + k
                    pats = plant(paras, kind, conv, seed)
                rng = shared if a.replay else random.Random(a.seed)
                runs.append(score(paras, pats, conv, a.draws, rng))
            row = dict(runs[0])
            if len(runs) > 1:
                for key in ("events", "pairs", "S", "p", "best_p"):
                    values = [r[key] for r in runs]
                    row["spread_" + key] = {"mean": statistics.fmean(values),
                                            "sd": statistics.stdev(values),
                                            "min": min(values), "max": max(values)}
                if kind.startswith("dip"):
                    row["seeds_pass"] = sum(r["p"] <= .01 for r in runs)
                else:
                    row["seeds_pass"] = sum(r["p"] > .05 for r in runs)
            out["rows"][name][kind] = row
            print(name, kind, row["events"], row["pairs"], row["best_p"],
                  "%.2f" % row["S"], "%.4f" % row["p"], row.get("seeds_pass", ""), flush=True)
    with open(os.path.join(a.out, "recount.json"), "w", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
