#!/usr/bin/env python3
"""T1353 blind recount of T130 (adjacent non-initial lines sharing their first glyph).

usage: t1353_recount.py DL_IVTFF OUT [--set key=value ...] [--seeds N] [--big N]
Standard library only. Does not import any reviewed task script.
"""
import csv
import math
import os
import random
import re
import sys
from fractions import Fraction

DEFAULTS = {
    "glyph": "tok",       # tok | char
    "initial": "para",    # para (<%> or page-first P line) | marker | pct
    "loci": "P",          # P | all
    "braces": "keep",     # keep | drop
    "unknown": "keep",    # keep | drop
    "pages": "all",       # all | folio
    "null": "noninit",    # noninit | all
    "p": "plus1",         # plus1 | plain
    "draws": 200,
}

LOCUS = re.compile(r"^<([^.>]+)\.([^,>]+),([^A-Za-z>])([A-Za-z])([^>]*)>\s*(.*?)\s*$")
HEAD = re.compile(r"^<([^.>]+)>\s+<!(.*)>\s*$")
TOKRE = {
    "tok": re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|."),
    "char": re.compile(r"@\d+;|."),
}


def set_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def parse_pages(path):
    pages = []
    cur = None
    with open(path, encoding="latin-1", newline="") as fh:
        for no, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            m = HEAD.match(line)
            if m:
                lm = re.search(r"\$L=(\S)", m.group(2))
                cur = {"name": m.group(1), "lang": lm.group(1) if lm else "?", "lines": []}
                pages.append(cur)
                continue
            m = LOCUS.match(line)
            if m and cur is not None and m.group(1) == cur["name"]:
                cur["lines"].append({
                    "file_line": no, "locus": m.group(2), "mark": m.group(3),
                    "type": m.group(4), "raw": m.group(6),
                })
    return pages


def clean(raw, braces):
    t = re.sub(r"<![^>]*>", "", raw)
    is_pct = "<%>" in raw
    t = re.sub(r"<[^>]*>", lambda m: " " if m.group(0) in ("<->", "<~>") else "", t)
    prev = None
    while prev != t:
        prev = t
        t = re.sub(r"\[([^\[\]:]*)(?::[^\[\]]*)?\]", r"\1", t)
    if braces == "drop":
        words = re.split(r"[.,\s]+", t)
        words = [w for w in words if w and "{" not in w]
        t = ".".join(words)
    else:
        t = t.replace("{", "").replace("}", "")
    words = [w for w in re.split(r"[.,\s]+", t) if w]
    return words, is_pct


def build(pages, cfg):
    out = {}
    for pg in pages:
        if pg["lang"] not in ("A", "B"):
            continue
        if cfg["pages"] == "folio" and not re.fullmatch(r"f\d+[rv]\d?", pg["name"]):
            continue
        seq = []
        first_p = True
        for ln in pg["lines"]:
            if cfg["loci"] == "P" and ln["type"] != "P":
                continue
            words, is_pct = clean(ln["raw"], cfg["braces"])
            if cfg["initial"] == "para":
                init = is_pct or first_p
            elif cfg["initial"] == "pct":
                init = is_pct
            else:
                init = ln["mark"] in "@*"
            first_p = False
            lab = None
            if words:
                lab = TOKRE[cfg["glyph"]].match(words[0]).group(0)
                if lab == "?" and cfg["unknown"] == "drop":
                    lab = None
            seq.append({"file_line": ln["file_line"], "locus": ln["locus"], "init": init, "lab": lab,
                        "page": pg["name"]})
        out.setdefault(pg["lang"], []).append(seq)
    return out


def page_struct(seq, null):
    pairs = [(i, i + 1) for i in range(len(seq) - 1)
             if not seq[i]["init"] and not seq[i + 1]["init"]
             and seq[i]["lab"] is not None and seq[i + 1]["lab"] is not None]
    if null == "noninit":
        pool = [i for i, s in enumerate(seq) if not s["init"] and s["lab"] is not None]
    else:
        pool = [i for i, s in enumerate(seq) if s["lab"] is not None]
    return pairs, pool


def prepare(seqs, null):
    prep = []
    ids = {}
    for seq in seqs:
        pairs, pool = page_struct(seq, null)
        if not pairs:
            continue
        labs = [ids.setdefault(seq[i]["lab"], len(ids)) for i in pool]
        pos = {i: k for k, i in enumerate(pool)}
        pk = [(pos[i], pos[j]) if i in pos and j in pos else None for i, j in pairs]
        base = [ids[seq[i]["lab"]] for i in range(len(seq)) if seq[i]["lab"] is not None]
        prep.append((pool, labs, pairs, pk, seq))
    return prep


def real_hits(seqs, null):
    hits = 0
    npairs = 0
    for seq in seqs:
        pairs, _ = page_struct(seq, null)
        for i, j in pairs:
            npairs += 1
            hits += seq[i]["lab"] == seq[j]["lab"]
    return npairs, hits


def draw_counts(seqs, null, seed, draws):
    rng = random.Random(seed)
    pages = []
    for seq in seqs:
        pairs, pool = page_struct(seq, null)
        if not pairs:
            continue
        labs = [seq[i]["lab"] for i in pool]
        pos = {i: k for k, i in enumerate(pool)}
        pk = [(pos[i], pos[j]) for i, j in pairs]
        pages.append((labs, pk))
    counts = []
    for _ in range(draws):
        tot = 0
        for labs, pk in pages:
            l = labs[:]
            rng.shuffle(l)
            for a, b in pk:
                if l[a] == l[b]:
                    tot += 1
        counts.append(tot)
    return counts


def exact_null(seqs, null):
    tot = Fraction(0)
    for seq in seqs:
        pairs, pool = page_struct(seq, null)
        n = len(pool)
        if not pairs or n < 2:
            continue
        cnt = {}
        for i in pool:
            cnt[seq[i]["lab"]] = cnt.get(seq[i]["lab"], 0) + 1
        tot += Fraction(len(pairs) * sum(c * (c - 1) for c in cnt.values()), n * (n - 1))
    return tot


def stats(counts):
    n = len(counts)
    s = sum(counts)
    ss = sum(c * c for c in counts)
    var = Fraction(ss * n - s * s, n * (n - 1))
    return Fraction(s, n), math.sqrt(var)


def summarize(seqs, cfg, seed, draws=None):
    draws = draws or cfg["draws"]
    npairs, hits = real_hits(seqs, cfg["null"])
    counts = draw_counts(seqs, cfg["null"], seed, draws)
    mean, sd = stats(counts)
    le = sum(1 for c in counts if c <= hits)
    p = Fraction(le + 1, draws + 1) if cfg["p"] == "plus1" else Fraction(le, draws)
    real = Fraction(hits, npairs)
    shuf = mean / npairs
    se = sd / math.sqrt(draws) / npairs
    return {"pairs": npairs, "hits": hits, "real": real, "shuf": shuf, "se": se,
            "ratio": real / shuf if shuf else None, "p": p, "le": le, "draws": draws,
            "exact": exact_null(seqs, cfg["null"]) / npairs}


def fmt(r):
    return {
        "pairs": r["pairs"], "hits": r["hits"],
        "real_pct": "%.1f" % (100 * r["real"]),
        "shuf_pct": "%.2f" % (100 * r["shuf"]),
        "se_pct": "%.3f" % (100 * r["se"]),
        "ratio": "%.3f" % (r["real"] / r["shuf"]),
        "p": "%.4f" % r["p"], "draws_le_real": r["le"],
        "exact_null_pct": "%.2f" % (100 * r["exact"]),
    }


def parse_args(argv):
    cfg = dict(DEFAULTS)
    pos = []
    seeds = 0
    big = 0
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--set":
            k, v = argv[i + 1].split("=", 1)
            assert k in cfg, k
            cfg[k] = int(v) if k == "draws" else v
            i += 2
        elif a == "--seeds":
            seeds = int(argv[i + 1]); i += 2
        elif a == "--big":
            big = int(argv[i + 1]); i += 2
        else:
            pos.append(a); i += 1
    return cfg, pos, seeds, big


def main(argv):
    set_priority()
    cfg, pos, seeds, big = parse_args(argv)
    dl, out = pos
    os.makedirs(out, exist_ok=True)
    pages = parse_pages(os.path.join(dl, "ZL3b-n.txt"))
    data = build(pages, cfg)
    assert data.get("A") and data.get("B")
    rows = []
    for lang in "AB":
        seqs = data[lang]
        nloc = sum(len(s) for s in seqs)
        assert nloc > 0
        r = summarize(seqs, cfg, "1353:judged:" + lang)
        row = {"lang": lang, "pages": len(seqs), "lines": nloc}
        row.update(fmt(r))
        if seeds:
            spread = []
            for k in range(seeds):
                rr = summarize(seqs, cfg, "1353:seed%d:%s" % (k, lang))
                spread.append(rr["shuf"])
            row["seed_shuf_min_pct"] = "%.2f" % (100 * min(spread))
            row["seed_shuf_max_pct"] = "%.2f" % (100 * max(spread))
        if big:
            counts = draw_counts(seqs, cfg["null"], "1353:big:" + lang, big)
            mean, sd = stats(counts)
            row["big_draws"] = big
            row["big_z"] = "%.2f" % ((r["hits"] - float(mean)) / sd)
            row["big_le"] = sum(1 for c in counts if c <= r["hits"])
        rows.append(row)
        with open(os.path.join(out, "pairs_%s.csv" % lang), "w", newline="\n") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["page", "file_line_1", "locus_1", "glyph_1", "file_line_2", "locus_2", "glyph_2", "same"])
            for seq in seqs:
                pairs, _ = page_struct(seq, cfg["null"])
                for i, j in pairs:
                    a, b = seq[i], seq[j]
                    w.writerow([a["page"], a["file_line"], a["locus"], a["lab"], b["file_line"], b["locus"],
                                b["lab"], int(a["lab"] == b["lab"])])
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(out, "blind.csv"), "w", newline="\n") as fh:
        w = csv.DictWriter(fh, keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1:])
