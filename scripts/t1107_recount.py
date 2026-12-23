"""T1107: independent recount of T625's seven-apart paragraph-opening test in section S.

Standard library only. Usage:
  python3 -I -B t1107_recount.py IVTFF_DIR OUT_DIR MODE
MODE: controls | pass1 | pass2 (pass2 reads results/t1107/reviewed_cfg.json from OUT_DIR)
"""
import json
import math
import os
import random
import re
import sys

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
PERIOD = 7

PUBLISHED = {
    ("ZL", "whole"): dict(pairs=285, cross=160, matches=1, mcross=0, mean=1.174, sd=0.988, p=0.7256),
    ("ZL", "core"): dict(pairs=281, cross=158, matches=2, mcross=1, mean=2.694, sd=1.513, p=0.7762),
    ("IT2a", "whole"): dict(pairs=291, cross=162, matches=1, mcross=0, mean=1.040, sd=0.928, p=0.6908),
    ("IT2a", "core"): dict(pairs=287, cross=160, matches=3, mcross=2, mean=2.846, sd=1.560, p=0.5576),
}
PUB_DRAWS = 4999
PUB_PARAS = {"ZL": 292, "IT2a": 298}

BLIND = dict(u1="split", u2="a", u3="skip", u4="units", u5="keep", u6="drop", u7="break",
             u8="glyph", u10="shuffled", u11="marker", u12="any")

HDR = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LOC = re.compile(r"^<(f\w+)\.(\d+)[^>]*>\s*(.*)$")
ALT = re.compile(r"\[([^\]:]*):([^\]]*)\]")
GLYPH_UNITS = re.compile(r"\{[^}]*\}|@\d+;|cth|ckh|cph|cfh|ch|sh|.")
GLYPH_CHARS = re.compile(r"\{[^}]*\}|@\d+;|.")


def loc_at(line):
    m = re.match(r"^<[^>,]*,([@+*=~&]?)P", line)
    return bool(m and m.group(1) == "@")


def paragraphs_of(lines, cfg):
    """Group a page's (has <%>, @ locus, text) lines into paragraphs of text lines."""
    paras = []
    for pct, at, text in lines:
        if cfg["u11"] == "readable_lines" and not words_of(text, cfg):
            continue
        start = pct or (at and cfg["u11"] == "readable_lines")
        if start or not paras:
            paras.append([text])
        else:
            paras[-1].append(text)
    return paras


def read_section(path):
    """Return list of (page, [paragraph text lines]) for pages with $I=S, in file order."""
    pages = []
    cur = None
    in_s = False
    stray = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("#"):
                continue
            m = HDR.match(line)
            if m:
                in_s = "$I=S" in m.group(2).split()
                if in_s:
                    cur = (m.group(1), [])
                    pages.append(cur)
                continue
            if not in_s:
                continue
            m = LOC.match(line)
            if not m:
                continue
            text = m.group(3)
            cur[1].append((("<%>" in text), loc_at(line), text))
    return pages, stray


def words_of(text, cfg):
    t = re.sub(r"<[!@][^>]*>", "", text)
    t = t.replace("<%>", "").replace("<$>", "")
    if cfg["u7"] == "reviewed":
        t = t.replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
    else:
        t = re.sub(r"<[-~]>", "." if cfg["u7"] == "break" else "", t)
    t = ALT.sub(lambda m: m.group(1 if cfg["u2"] == "a" else 2), t)
    if cfg["u5"] == "splice":
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace(",", "." if cfg["u1"] == "split" else "")
    out = []
    for w in t.split("."):
        w = w.strip()
        if not w:
            continue
        if cfg["u12"] == "az" and not re.fullmatch(r"[a-z]+", w):
            continue
        out.append(w)
    return out


def glyphs(w, cfg):
    rx = GLYPH_UNITS if cfg["u4"] == "units" else GLYPH_CHARS
    g = rx.findall(w)
    if cfg["u6"] == "drop":
        g = [x for x in g if x != "'"]
    if cfg["u5"] == "drop":
        g = [x for x in g if not x.startswith("{")]
    if cfg["u8"] == "drop":
        g = [x for x in g if not x.startswith("@")]
    return g


def opening(para_lines, cfg):
    """Return glyph list of the first readable word, or None."""
    for text in para_lines:
        for w in words_of(text, cfg):
            g = glyphs(w, cfg)
            if not g:
                continue
            if "?" in w:
                if cfg["u3"] == "gap":
                    return None
                continue
            return g
    return None


def build(reading, ivtff, cfg):
    pages, stray = read_section(os.path.join(ivtff, FILES[reading]))
    items = []  # (page_index, page_name, whole, core)
    for pi, (name, plines) in enumerate(pages):
        for lines in paragraphs_of(plines, cfg):
            g = opening(lines, cfg)
            if g is None:
                items.append((pi, name, None, None))
            else:
                core = "".join(g[1:-1]) if len(g) >= 3 else None
                items.append((pi, name, "".join(g), core))
    return items, len(pages), stray


def count(seq_pages, vals, period=PERIOD):
    """Return pairs, crossing pairs, matches, crossing matches over positions."""
    n = len(vals)
    pairs = cross = m = mc = 0
    hits = []
    for i in range(n - period):
        j = i + period
        c = seq_pages[i] != seq_pages[j]
        a, b = vals[i], vals[j]
        if a is not None and b is not None:
            pairs += 1
            cross += c
            if a == b:
                m += 1
                mc += c
                hits.append((i, j))
    return pairs, cross, m, mc, hits


def exact_mean(seq_pages, vals, period=PERIOD):
    """Expected match count under within-page shuffles; gaps shuffle with the items."""
    from collections import Counter
    pg = {}
    for p, v in zip(seq_pages, vals):
        pg.setdefault(p, []).append(v)
    cnt = {p: Counter(x for x in v if x is not None) for p, v in pg.items()}
    size = {p: len(v) for p, v in pg.items()}
    tot = 0.0
    for i in range(len(vals) - period):
        p, q = seq_pages[i], seq_pages[i + period]
        if p == q:
            N = size[p]
            tot += sum(k * (k - 1) for k in cnt[p].values()) / (N * (N - 1))
        else:
            a, b = cnt[p], cnt[q]
            if len(a) > len(b):
                a, b = b, a
            tot += sum(k * b.get(w, 0) for w, k in a.items()) / (size[p] * size[q])
    return tot


def draws_mc(seq_pages, whole, core, ndraw, seed, fixed_gaps=False):
    """Shuffle openings within pages; return per-draw (whole matches, core matches)."""
    rnd = random.Random(seed)
    n = len(whole)
    bounds = []
    s = 0
    for i in range(1, n + 1):
        if i == n or seq_pages[i] != seq_pages[s]:
            bounds.append((s, i))
            s = i
    wid, cid = {}, {}
    W = [wid.setdefault(x, len(wid) + 1) if x is not None else 0 for x in whole]
    C = [cid.setdefault(x, len(cid) + 1) if x is not None else 0 for x in core]
    perm = list(range(n))
    wres, cres = [], []
    shuffle = rnd.shuffle
    for _ in range(ndraw):
        if fixed_gaps:
            for a, b in bounds:
                idx = [k for k in range(a, b) if W[k] != 0]
                seg = idx[:]
                shuffle(seg)
                for d, s2 in zip(idx, seg):
                    perm[d] = s2
                for k in range(a, b):
                    if W[k] == 0:
                        perm[k] = k
        else:
            for a, b in bounds:
                seg = perm[a:b]
                shuffle(seg)
                perm[a:b] = seg
        w = [W[k] for k in perm]
        c = [C[k] for k in perm]
        wres.append(sum(1 for x, y in zip(w, w[PERIOD:]) if x and x == y))
        cres.append(sum(1 for x, y in zip(c, c[PERIOD:]) if x and x == y))
    return wres, cres


def summarize(res, obs):
    n = len(res)
    mean = sum(res) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in res) / (n - 1))
    p = (1 + sum(1 for x in res if x >= obs)) / (n + 1)
    return mean, sd, p


def run_cell(reading, ivtff, cfg, ndraw, seed, with_mc=True):
    items, npages, stray = build(reading, ivtff, cfg)
    sp = [x[0] for x in items]
    out = dict(reading=reading, paras=len(items), pages=npages, stray=stray)
    whole = [x[2] for x in items]
    core = [x[3] for x in items]
    res = {}
    for unit, vals in (("whole", whole), ("core", core)):
        pairs, cross, m, mc, hits = count(sp, vals)
        res[unit] = dict(pairs=pairs, cross=cross, matches=m, mcross=mc, hits=hits,
                         exact=exact_mean(sp, vals))
    if with_mc:
        wr, cr = draws_mc(sp, whole, core, ndraw, seed, cfg["u10"] == "fixed")
        for unit, r in (("whole", wr), ("core", cr)):
            mean, sd, p = summarize(r, res[unit]["matches"])
            res[unit].update(mc_mean=mean, mc_sd=sd, mc_p=p, mc_n=ndraw)
    out["units"] = res
    out["items"] = items
    return out


def fmt_cfg(cfg):
    return " ".join("%s=%s" % (k, cfg[k]) for k in sorted(cfg)
                    if k not in ("u11", "u12") or cfg[k] != BLIND[k])


# ---------------------------------------------------------------- controls
def controls(out):
    lines = []
    ok = True

    def chk(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        lines.append("%s,%s,%s" % (name, "pass" if cond else "FAIL", detail))

    # (a) toy: pages of 8, 4, 3; hand count 8 pairs, 7 crossing, 4 matches, 3 crossing matches
    seq = list("abcdefga") + list("bije") + list("lma")
    # positions: p1 a b c d e f g a | p2 b i j e | p3 l m a
    pg = [0] * 8 + [1] * 4 + [2] * 3
    pairs, cross, m, mc, hits = count(pg, seq)
    chk("toy_pairs", pairs == 8, str(pairs))
    chk("toy_cross", cross == 7, str(cross))
    chk("toy_matches", m == 4, "%d %s" % (m, hits))
    chk("toy_match_cross", mc == 3, str(mc))
    # toy exact mean by full enumeration, 10 items on pages of 5, 3, 2
    import itertools
    seq2 = list("abcab") + list("cab") + list("bc")
    pg2 = [0] * 5 + [1] * 3 + [2] * 2
    tot = 0
    nperm = 0
    for p0 in set(itertools.permutations(range(5))):
        for p1 in itertools.permutations(range(5, 8)):
            for p2 in itertools.permutations(range(8, 10)):
                perm = list(p0) + list(p1) + list(p2)
                v = [seq2[k] for k in perm]
                tot += sum(1 for i in range(3) if v[i] == v[i + 7])
                nperm += 1
    chk("toy_exact_mean", abs(tot / nperm - exact_mean(pg2, seq2)) < 1e-12,
        "enum %.6f formula %.6f over %d perms" % (tot / nperm, exact_mean(pg2, seq2), nperm))
    # same with a gap in the page
    seq3 = ["a", None, "b", "a", "b", "a", None, "b", "a", "b"]
    tot = 0
    nperm = 0
    for p0 in itertools.permutations(range(5)):
        for p1 in itertools.permutations(range(5, 8)):
            for p2 in itertools.permutations(range(8, 10)):
                perm = list(p0) + list(p1) + list(p2)
                v = [seq3[k] for k in perm]
                tot += sum(1 for i in range(3) if v[i] is not None and v[i] == v[i + 7])
                nperm += 1
    chk("toy_exact_mean_gaps", abs(tot / nperm - exact_mean(pg2, seq3)) < 1e-12,
        "enum %.6f formula %.6f" % (tot / nperm, exact_mean(pg2, seq3)))
    # (b) planted period 7
    planted = [("w%d" % (i % 7)) for i in range(60)]
    pgp = [i // 12 for i in range(60)]
    pr, cr, mm, mcc, _ = count(pgp, planted)
    chk("planted_all_match", pr == 53 and mm == 53, "%d %d" % (pr, mm))
    # (c) all distinct
    dist = ["d%d" % i for i in range(60)]
    pr, cr, mm, mcc, _ = count(pgp, dist)
    chk("distinct_zero", mm == 0 and exact_mean(pgp, dist) == 0.0)
    # (d) exact mean against shuffle mean on a mid-size synthetic with repeats
    rr = random.Random(5)
    syn = [rr.choice(["a", "b", "c", "d", None]) for _ in range(80)]
    pgs = [i // 10 for i in range(80)]
    wr, _ = draws_mc(pgs, syn, syn, 20000, 99)
    mean, sd, _ = summarize(wr, 0)
    ex = exact_mean(pgs, syn)
    se = sd / math.sqrt(20000)
    chk("synthetic_exact_vs_mc", abs(mean - ex) < 3 * se, "exact %.4f mc %.4f se %.4f" % (ex, mean, se))
    # planted cycle detection through the pipeline: 3 pages, planted seven-apart words
    plant = ["p%d" % (i % 7) for i in range(21)]
    pgq = [0] * 7 + [1] * 7 + [2] * 7
    wr, _ = draws_mc(pgq, plant, plant, 2000, 3)
    mean, sd, p = summarize(wr, 14)
    chk("planted_detected", count(pgq, plant)[2] == 14 and p <= 0.005, "obs 14 p %.4f" % p)
    out.write("check,result,detail\n" + "\n".join(lines) + "\n")
    return ok


# ---------------------------------------------------------------- compare
def compare(reading, unit, r, ndraw_pub=PUB_DRAWS):
    pub = PUBLISHED[(reading, unit)]
    u = r["units"][unit]
    rows = []

    def add(name, mine, theirs, ok, detail=""):
        rows.append((name, mine, theirs, "ok" if ok else "FAIL", detail))

    add("pairs", u["pairs"], pub["pairs"], u["pairs"] == pub["pairs"])
    add("cross_pairs", u["cross"], pub["cross"], u["cross"] == pub["cross"])
    add("matches", u["matches"], pub["matches"], u["matches"] == pub["matches"])
    add("matches_cross", u["mcross"], pub["mcross"], u["mcross"] == pub["mcross"])
    if "mc_mean" in u:
        n = u["mc_n"]
        se_pub = pub["sd"] / math.sqrt(ndraw_pub)
        se_my = u["mc_sd"] / math.sqrt(n)
        se = math.hypot(se_pub, se_my)
        add("null_mean_vs_mc", round(u["mc_mean"], 4), pub["mean"],
            abs(u["mc_mean"] - pub["mean"]) <= 3 * se, "3se=%.4f" % (3 * se))
        add("null_mean_exact", round(u["exact"], 4), pub["mean"],
            abs(u["exact"] - pub["mean"]) <= 3 * se_pub, "3se_pub=%.4f" % (3 * se_pub))
        sd_se = math.hypot(pub["sd"] / math.sqrt(2 * (ndraw_pub - 1)), u["mc_sd"] / math.sqrt(2 * (n - 1)))
        add("null_sd", round(u["mc_sd"], 4), pub["sd"], abs(u["mc_sd"] - pub["sd"]) <= 3 * sd_se,
            "3se=%.4f" % (3 * sd_se))
        pse = math.hypot(math.sqrt(pub["p"] * (1 - pub["p"]) / ndraw_pub),
                         math.sqrt(u["mc_p"] * (1 - u["mc_p"]) / n))
        add("p_upper", round(u["mc_p"], 4), pub["p"], abs(u["mc_p"] - pub["p"]) <= 3 * pse,
            "3se=%.4f" % (3 * pse))
    return rows


def write_items(path, r):
    with open(path, "w") as fh:
        fh.write("idx\tpage\twhole\tcore\n")
        for i, (pi, name, w, c) in enumerate(r["items"]):
            fh.write("%d\t%s\t%s\t%s\n" % (i, name, w if w is not None else "-", c if c is not None else "-"))


def write_hits(fh, r, unit):
    items = r["items"]
    col = 2 if unit == "whole" else 3
    for i, j in r["units"][unit]["hits"]:
        fh.write("  %s: para %d (%s) = para %d (%s): %s\n" % (
            unit, i, items[i][1], j, items[j][1], items[i][col]))


def fmt_row(r, unit, cfg):
    u = r["units"][unit]
    return [r["reading"], unit, fmt_cfg(cfg), r["paras"], u["pairs"], u["cross"], u["matches"],
            u["mcross"], "%.4f" % u["exact"],
            "%.4f" % u.get("mc_mean", float("nan")), "%.4f" % u.get("mc_sd", float("nan")),
            "%.4f" % u.get("mc_p", float("nan")), u.get("mc_n", 0)]


COLS = ["reading", "unit", "config", "paragraphs", "pairs", "cross_pairs", "matches", "matches_cross",
        "exact_null_mean", "mc_mean", "mc_sd", "mc_p", "draws"]


def main():
    ivtff, outdir, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    if mode == "controls":
        with open(os.path.join(outdir, "controls.csv"), "w") as fh:
            ok = controls(fh)
        print(open(os.path.join(outdir, "controls.csv")).read())
        sys.exit(0 if ok else 1)

    if mode == "pass1":
        cfg = dict(BLIND)
        tag = "pass1"
        cfgs = [("blind", cfg)]
        for k, alt in (("u1", "join"), ("u2", "b"), ("u3", "gap"), ("u4", "chars"), ("u5", "drop"),
                       ("u6", "keep"), ("u7", "join"), ("u8", "drop"), ("u10", "fixed")):
            c = dict(BLIND)
            c[k] = alt
            cfgs.append(("single_" + k + "_" + alt, c))
        grid = []
        for u1 in ("split", "join"):
            for u2 in ("a", "b"):
                for u3 in ("skip", "gap"):
                    for u4 in ("units", "chars"):
                        c = dict(BLIND)
                        c.update(u1=u1, u2=u2, u3=u3, u4=u4)
                        grid.append(c)
        readings = sys.argv[4].split(",") if len(sys.argv) > 4 else ["ZL", "IT2a"]
        run_all(ivtff, outdir, tag, cfgs, grid, readings)
    elif mode == "steps":
        rev = dict(BLIND, **json.load(open(os.path.join(outdir, "reviewed_cfg.json"))))
        lines = ["reading\tstep\tparas\twhole_pairs\twhole_matches\twhole_exact\tcore_pairs\tcore_matches\tcore_exact"]
        order = [k for k in sorted(rev) if rev[k] != BLIND[k]]
        for reading in ("ZL", "IT2a"):
            cells = [("blind", dict(BLIND))]
            for k in order:
                cells.append(("blind+%s=%s" % (k, rev[k]), dict(BLIND, **{k: rev[k]})))
            for k in order:
                cells.append(("reviewed-%s=%s" % (k, BLIND[k]), dict(rev, **{k: BLIND[k]})))
            cells.append(("reviewed", rev))
            for name, cfg in cells:
                r = run_cell(reading, ivtff, cfg, 0, 0, with_mc=False)
                w, c = r["units"]["whole"], r["units"]["core"]
                lines.append("%s\t%s\t%d\t%d\t%d\t%.4f\t%d\t%d\t%.4f" % (
                    reading, name, r["paras"], w["pairs"], w["matches"], w["exact"],
                    c["pairs"], c["matches"], c["exact"]))
        open(os.path.join(outdir, "steps.tsv"), "w").write("\n".join(lines) + "\n")
    elif mode == "pass2":
        cfg = json.load(open(os.path.join(outdir, "reviewed_cfg.json")))
        cfg = dict(BLIND, **cfg)
        run_all(ivtff, outdir, "pass2", [("reviewed", cfg)], [], ["ZL", "IT2a"])


def run_all(ivtff, outdir, tag, cfgs, grid, readings):
    rows = []
    cmp_rows = []
    hits_fh = open(os.path.join(outdir, tag + "_matches.txt"), "w")
    for reading in readings:
        for ci, (name, cfg) in enumerate(cfgs):
            # headline: 4,999 draws (as published) and 200,000 draws
            r1 = run_cell(reading, ivtff, cfg, PUB_DRAWS, 1107)
            r2 = run_cell(reading, ivtff, cfg, 200000, 11070) if name in ("blind", "reviewed") else None
            if name in ("blind", "reviewed"):
                write_items(os.path.join(outdir, "%s_%s_paragraphs.tsv" % (tag, reading)), r1)
            hits_fh.write("%s %s %s\n" % (reading, name, fmt_cfg(cfg)))
            for unit in ("whole", "core"):
                write_hits(hits_fh, r1, unit)
                rows.append([name] + fmt_row(r1, unit, cfg))
                if r2:
                    rows.append([name + "_200k"] + fmt_row(r2, unit, cfg))
                if name in ("blind", "reviewed"):
                    for tagr, rr in (("4999", r1), ("200k", r2)):
                        for row in compare(reading, unit, rr):
                            cmp_rows.append([name, tagr, reading, unit] + list(row))
        for gi, cfg in enumerate(grid):
            r1 = run_cell(reading, ivtff, cfg, PUB_DRAWS, 1107 + 1 + gi)
            for unit in ("whole", "core"):
                rows.append(["grid"] + fmt_row(r1, unit, cfg))
    hits_fh.close()
    with open(os.path.join(outdir, tag + "_results.tsv"), "w") as fh:
        fh.write("\t".join(["cell"] + COLS) + "\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")
    with open(os.path.join(outdir, tag + "_compare.tsv"), "w") as fh:
        fh.write("\t".join(["cell", "draws", "reading", "unit", "quantity", "recount", "published",
                            "status", "detail"]) + "\n")
        for r in cmp_rows:
            fh.write("\t".join(str(x) for x in r) + "\n")


if __name__ == "__main__":
    main()
