#!/usr/bin/env python3
"""T1353 recount under the reviewed code's conventions, with a toggle per convention.

usage: t1353_compare.py DL_IVTFF OUT [--set key=value ...]
Own implementation: reads scripts/t130_133.py for its conventions only, never imports it.
"""
import csv
import math
import os
import random
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1353_recount as R  # own blind script

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

DEFAULTS = {
    "minpara": 4,        # reviewed: paragraph of >= 4 lines, first line dropped; 0 = keep every paragraph tail
    "null": "para",      # para (reviewed) | page
    "words": "az",       # az (reviewed: whole word [a-z]+) | any
    "pages": "folio",    # folio (reviewed: f\d+[rv]\d?) | all
    "start": "pct+@",    # reviewed: <%> or '@' marker | pct | marker3 (@ or *)
    "nested": "single",  # single (reviewed: one pass of [a:b]) | loop
    "braces": "discard", # discard (logged-era vx: letters inside braces dropped) | keep (committed zl_lines, current vx) | dropword
    "glyph": "tok",      # tok (reviewed vx.glyphs) | char
    "tilde": "join",     # join (reviewed: <~> removed, joins) | gap
    "draws": 200,
}
HEAD = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
HEAD_ALL = re.compile(r"<([^.>]+)>\s.*\$L=([AB])")
LOC_F = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
LOC_ALL = re.compile(r"<([^.>]+)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")


def zl_lines(path, cfg):
    head = HEAD if cfg["pages"] == "folio" else HEAD_ALL
    loc = LOC_F if cfg["pages"] == "folio" else LOC_ALL
    lang, out = {}, []
    with open(path, encoding="utf-8", newline="") as fh:
        for no, raw in enumerate(fh, 1):
            raw = raw.rstrip("\r\n")
            h = head.match(raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = loc.match(raw)
            if not m:
                continue
            t = m[4]
            if cfg["nested"] == "single":
                t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
            else:
                prev = None
                while prev != t:
                    prev = t
                    t = re.sub(r"\[([^\[\]:]*)(?::[^\[\]]*)?\]", r"\1", t)
            t = t.replace("<->", ".")
            if cfg["tilde"] == "gap":
                t = t.replace("<~>", ".")
            if cfg["start"] == "pct+@":
                start = "<%>" in t or m[3] == "@"
            elif cfg["start"] == "pct":
                start = "<%>" in t
            else:
                start = "<%>" in t or m[3] in ("@", "*")
            t = re.sub(r"<[^>]*>", "", t)
            if cfg["braces"] == "keep":
                t = re.sub(r"\{([^}]*)\}", r"\1", t)
            elif cfg["braces"] == "discard":
                t = re.sub(r"\{[^}]*\}", "", t)
            t = t.replace(",", ".")
            if cfg["words"] == "az":
                ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
            else:
                ws = [x for x in t.split(".") if x]
            if ws:
                first = (TOK.findall(ws[0])[0] if cfg["glyph"] == "tok" else ws[0][0]) if re.match(r"[a-z]", ws[0]) else ws[0][0]
                out.append((lang.get(m[1]), m[1], first, start, no, m[2]))
    return out


def runs_for(Z, L, cfg):
    paras, cur = [], []
    for lg, pg, g, st, no, loc in Z:
        if lg != L:
            continue
        if st or (cur and cur[-1][0] != pg):
            paras.append(cur)
            cur = []
        cur.append((pg, g, no, loc))
    paras.append(cur)
    return [p[1:] for p in paras if len(p) >= max(cfg["minpara"], 2)]


def observed(runs):
    t = h = 0
    for r in runs:
        for a, b in zip(r, r[1:]):
            t += 1
            h += a[1] == b[1]
    return t, h


def exact_null_para(runs):
    tot = Fraction(0)
    for r in runs:
        n = len(r)
        cnt = {}
        for x in r:
            cnt[x[1]] = cnt.get(x[1], 0) + 1
        tot += Fraction(sum(c * (c - 1) for c in cnt.values()), n)
    return tot


def exact_null_page(runs):
    bypage = {}
    for r in runs:
        bypage.setdefault(r[0][0], []).append(r)
    tot = Fraction(0)
    for rs in bypage.values():
        n = sum(len(r) for r in rs)
        cnt = {}
        for r in rs:
            for x in r:
                cnt[x[1]] = cnt.get(x[1], 0) + 1
        npairs = sum(len(r) - 1 for r in rs)
        tot += Fraction(npairs * sum(c * (c - 1) for c in cnt.values()), n * (n - 1))
    return tot


def draw_counts(runs, cfg, rng, draws, replay=False):
    labs = [[x[1] for x in r] for r in runs]
    counts = []
    if cfg["null"] == "para":
        for _ in range(draws):
            tot = 0
            for r in labs:
                l = rng.sample(r, len(r)) if replay else r[:]
                if not replay:
                    rng.shuffle(l)
                for a, b in zip(l, l[1:]):
                    tot += a == b
            counts.append(tot)
    else:
        pages = {}
        for r, rr in zip(labs, runs):
            pages.setdefault(rr[0][0], []).append(r)
        struct = []
        for rs in pages.values():
            flat = [x for r in rs for x in r]
            idx, k = [], 0
            for r in rs:
                idx.append(list(range(k, k + len(r))))
                k += len(r)
            struct.append((flat, idx))
        for _ in range(draws):
            tot = 0
            for flat, idx in struct:
                l = flat[:]
                rng.shuffle(l)
                for ix in idx:
                    for a, b in zip(ix, ix[1:]):
                        tot += l[a] == l[b]
            counts.append(tot)
    return counts


def summarize(runs, cfg, seed, draws=None, replay=False):
    draws = draws or cfg["draws"]
    n, hits = observed(runs)
    counts = draw_counts(runs, cfg, random.Random(seed), draws, replay)
    mean, sd = R.stats(counts)
    le = sum(1 for c in counts if c <= hits)
    ex = exact_null_para(runs) if cfg["null"] == "para" else exact_null_page(runs)
    return {"pairs": n, "hits": hits, "real": Fraction(hits, n), "shuf": mean / n,
            "se": sd / math.sqrt(draws) / n, "p": Fraction(le + 1, draws + 1), "le": le,
            "draws": draws, "exact": ex / n, "runs": len(runs)}


def main(argv):
    R.set_priority()
    cfg = dict(DEFAULTS)
    pos = []
    seeds = 0
    i = 0
    while i < len(argv):
        if argv[i] == "--set":
            k, v = argv[i + 1].split("=", 1)
            assert k in cfg, k
            cfg[k] = int(v) if k in ("minpara", "draws") else v
            i += 2
        elif argv[i] == "--seeds":
            seeds = int(argv[i + 1]); i += 2
        else:
            pos.append(argv[i]); i += 1
    dl, out = pos
    os.makedirs(out, exist_ok=True)
    Z = zl_lines(os.path.join(dl, "ZL3b-n.txt"), cfg)
    assert sum(1 for z in Z if z[0] == "A") > 1000
    rows = []
    for L in "AB":
        runs = runs_for(Z, L, cfg)
        r = summarize(runs, cfg, "1353:judged:" + L)
        rep = summarize(runs, cfg, 9, replay=True) if cfg["null"] == "para" else None
        row = {"lang": L, "runs": r["runs"], "pairs": r["pairs"], "hits": r["hits"],
               "real_pct": "%.1f" % (100 * r["real"]), "real_exact": "%.4f" % (100 * r["real"]),
               "shuf_pct": "%.2f" % (100 * r["shuf"]), "se_pct": "%.3f" % (100 * r["se"]),
               "ratio": "%.3f" % (r["real"] / r["shuf"]), "p": "%.4f" % r["p"], "le": r["le"],
               "exact_null_pct": "%.2f" % (100 * r["exact"])}
        if rep:
            row["replay9_shuf_pct"] = "%.2f" % (100 * rep["shuf"])
            row["replay9_ratio"] = "%.3f" % (rep["real"] / rep["shuf"])
            row["replay9_p"] = "%.4f" % rep["p"]
        if seeds:
            sp = [summarize(runs, cfg, "1353:seed%d:%s" % (k, L))["shuf"] for k in range(seeds)]
            row["seed_shuf_min_pct"] = "%.2f" % (100 * min(sp))
            row["seed_shuf_max_pct"] = "%.2f" % (100 * max(sp))
        rows.append(row)
        with open(os.path.join(out, "pairs_%s.csv" % L), "w", newline="\n") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["page", "file_line_1", "locus_1", "glyph_1", "file_line_2", "locus_2", "glyph_2", "same"])
            for rr in runs:
                for a, b in zip(rr, rr[1:]):
                    w.writerow([a[0], a[2], a[3], a[1], b[2], b[3], b[1], int(a[1] == b[1])])
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(out, "compare.csv"), "w", newline="\n") as fh:
        w = csv.DictWriter(fh, keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1:])
