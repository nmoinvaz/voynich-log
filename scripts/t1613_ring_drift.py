"""T1613: does ring text, written with no margins, show the line drift?

usage: python3 -I -B scripts/t1613_ring_drift.py STAGE DL OUT [DATASET ...]
  STAGE  control | score | power (exploratory)
  DL     folder holding ivtff/ (IT2a-n.txt, ZL3b-n.txt)
  OUT    results/t1613
  DATASET  IT2a ZL3b (default: both)

The plan is results/t1613/plan.md. `score` refuses to run unless the control output exists
and was written against the same plan hash.
"""
import hashlib
import json
import os
import random
import re
import sys

PAIRS = ["ch/sh", "o/qo", "t/k"]
DPAR = {"ch/sh": 0.0542, "o/qo": 0.0335, "t/k": 0.0389}
SEED = 1613
NULL_N = 1000
CAL_STEPS = 40
CAL_DRAWS = 400
MIN_TOK = 10
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
LOCUS = re.compile(r"<(f\d+[rv]\d*)\.(\d+)[a-z]?,([@+=*&~-]?)(\w+)>\s*(.*)")


def parse_text(t):
    t = re.sub(r"<![^>]*>", "", t)
    t = re.sub(r"<%>|<\$>", "", t)
    t = re.sub(r"<->|<~>", ".", t)
    t = t.replace(",", ".")
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    return [w for w in t.split(".") if w]


def tags(w):
    """pair tags: +1 form A, -1 form B, 0 neither."""
    return (
        1 if w.startswith("ch") else -1 if w.startswith("sh") else 0,
        1 if w.startswith("o") else -1 if w.startswith("qo") else 0,
        (1 if "t" in w and "k" not in w else -1 if "k" in w and "t" not in w else 0),
    )


def load(dl, name):
    """loci: list of dict(page, num, kind 'C'|'R', plus, words)."""
    out = []
    path = os.path.join(dl, "ivtff", name + "-n.txt")
    with open(path, encoding="utf-8") as f:
        for raw in f:
            m = LOCUS.match(raw)
            if not m or m[4][0] not in "CR":
                continue
            out.append(dict(page=m[1], num=int(m[2]), kind=m[4][0], plus=m[3] == "+",
                            words=parse_text(m[5])))
    return out


def make_ring(words, chars):
    """ring record: glyph lengths and tags per word; dropped words get tags (0,0,0)."""
    g, tg = [], []
    for w in words:
        g.append(len(w) if chars else len(GLYPH.findall(w)))
        tg.append((0, 0, 0) if ("?" in w or "!" in w) else tags(w))
    return dict(g=g, tg=tg, total=sum(g), n=len(words))


def build(loci, kind, chains, chars, skip_pages=()):
    rings = []
    if kind == "C" and chains:
        cur = None
        for L in loci:
            if L["kind"] != "C" or L["page"] in skip_pages:
                continue
            if L["plus"] and cur is not None:
                cur["words"] = cur["words"] + L["words"]
            else:
                cur = dict(L)
                rings.append(cur)
        units = rings
    else:
        units = [L for L in loci if L["kind"] == kind and L["page"] not in skip_pages]
    return [make_ring(u["words"], chars) for u in units]


def token_counts(rings):
    c = [[0, 0] for _ in PAIRS]
    for r in rings:
        if r["n"] < 3:
            continue
        for i in range(1, r["n"] - 1):
            for p in range(3):
                t = r["tg"][i][p]
                if t:
                    c[p][0 if t > 0 else 1] += 1
    return c


def stats_from_order(rings, orders):
    """orders[k] = word order for ring k (list of indices). Returns [S per pair]."""
    sa = [0.0] * 3
    sb = [0.0] * 3
    for r, order in zip(rings, orders):
        if order is None:
            continue
        g, tg, tot = r["g"], r["tg"], r["total"]
        if tot == 0:
            continue
        acc = 0
        for j in order:
            t = tg[j]
            if t != (0, 0, 0) and 0 < r["_pos"][j] < r["n"] - 1:
                x = acc / tot
                for p in range(3):
                    if t[p] > 0:
                        sa[p] += x
                    elif t[p] < 0:
                        sb[p] += x
            acc += g[j]
    return sa, sb


def prep(rings):
    for r in rings:
        r["_pos"] = list(range(r["n"]))
    return rings


def draw_stat(rings, cnt, orders):
    sa, sb = stats_from_order(rings, orders)
    out = []
    for p in range(3):
        na, nb = cnt[p]
        out.append(sa[p] / na - sb[p] / nb if na and nb else float("nan"))
    return out


def shuffled_orders(rings, rng):
    orders = []
    for r in rings:
        if r["n"] < 3:
            orders.append(None)
            continue
        mid = list(range(1, r["n"] - 1))
        rng.shuffle(mid)
        orders.append([0] + mid + [r["n"] - 1])
    return orders


def null_stats(rings, cnt, n, seed):
    rng = random.Random(seed)
    return [draw_stat(rings, cnt, shuffled_orders(rings, rng)) for _ in range(n)]


def planted_orders(rings, p, delta, us):
    orders = []
    k = 0
    for r in rings:
        if r["n"] < 3:
            orders.append(None)
            continue
        u = us[k]
        k += 1
        keys = []
        for i in range(1, r["n"] - 1):
            t = r["tg"][i][p]
            keys.append((u[i - 1] + (delta / 2 if t > 0 else -delta / 2 if t < 0 else 0.0), i))
        keys.sort()
        orders.append([0] + [i for _, i in keys] + [r["n"] - 1])
    return orders


def uniforms(rings, rng):
    return [[rng.random() for _ in range(r["n"] - 2)] for r in rings if r["n"] >= 3]


def quantile(sorted_vals, p):
    return sorted_vals[int(p * len(sorted_vals))]


def fmt(x):
    return "nan" if x != x else "%+.5f" % x


def plan_hash(out):
    with open(os.path.join(out, "plan.md"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def control(dl, out, name):
    loci = load(dl, name)
    rings = prep(build(loci, "C", False, False))
    cnt = token_counts(rings)
    nulls = null_stats(rings, cnt, NULL_N, SEED)
    res = dict(dataset=name, plan_sha256=plan_hash(out), ring_loci=len(rings),
               rings_used=sum(1 for r in rings if r["n"] >= 3), pairs={})
    for p, pair in enumerate(PAIRS):
        col = sorted(x[p] for x in nulls if x[p] == x[p])
        e = dict(tokens_A=cnt[p][0], tokens_B=cnt[p][1], D=DPAR[pair])
        if min(cnt[p]) < MIN_TOK:
            e.update(decidable=False, reason="fewer than %d tokens in a form" % MIN_TOK)
            res["pairs"][pair] = e
            continue
        q99, q95 = quantile(col, 0.99), quantile(col, 0.95)
        e.update(null_mean=sum(col) / len(col), q95=q95, q99=q99)
        rng = random.Random(SEED * 1000 + p)
        us = [uniforms(rings, rng) for _ in range(CAL_DRAWS)]

        def mean_s(delta):
            tot = 0.0
            for u in us:
                tot += draw_stat(rings, cnt, planted_orders(rings, p, delta, u))[p]
            return tot / len(us)

        base = mean_s(0.0)
        lo, hi = 0.0, 4.0
        feasible = mean_s(hi) - base >= DPAR[pair]
        if feasible:
            for _ in range(CAL_STEPS):
                mid = (lo + hi) / 2
                if mean_s(mid) - base < DPAR[pair]:
                    lo = mid
                else:
                    hi = mid
        delta = (lo + hi) / 2
        pl, un = [], []
        for k in range(20):
            r1 = random.Random(SEED * 1000 + 1 + k)
            pl.append(draw_stat(rings, cnt, planted_orders(rings, p, delta, uniforms(rings, r1)))[p])
            r2 = random.Random(SEED * 1000 + 101 + k)
            un.append(draw_stat(rings, cnt, planted_orders(rings, p, 0.0, uniforms(rings, r2)))[p])
        npl = sum(1 for x in pl if x > q99)
        nun = sum(1 for x in un if x > q99)
        e.update(feasible=feasible, delta=delta, planted_mean=sum(pl) / 20, planted_pass99=npl,
                 unplanted_pass99=nun, unplanted_flag=nun > 2,
                 planted_margin_over_q99=sum(pl) / 20 - q99,
                 decidable=bool(feasible and npl >= 18))
        res["pairs"][pair] = e
    return res


def control_text(res):
    L = ["T1613 positive control, %s (plan sha256 %s)" % (res["dataset"], res["plan_sha256"]),
         "ring loci %d, with >=3 words %d" % (res["ring_loci"], res["rings_used"]),
         "pair | tokens A/B | D planted | null mean | q99 | planted mean S | planted>q99 /20 | "
         "unplanted>q99 /20 | decidable"]
    for pair in PAIRS:
        e = res["pairs"][pair]
        if "q99" not in e:
            L.append("%s | %d/%d | %s | undecided: %s" % (pair, e["tokens_A"], e["tokens_B"],
                                                         fmt(e["D"]), e["reason"]))
            continue
        L.append("%s | %d/%d | %s | %s | %s | %s | %d | %d%s | %s" % (
            pair, e["tokens_A"], e["tokens_B"], fmt(e["D"]), fmt(e["null_mean"]), fmt(e["q99"]),
            fmt(e["planted_mean"]), e["planted_pass99"], e["unplanted_pass99"],
            " FLAG" if e["unplanted_flag"] else "", "yes" if e["decidable"] else "NO"))
    return "\n".join(L) + "\n"


def one_score(rings, cnt, order_obs, nulls):
    """order_obs: observed S per pair; returns per-pair dict."""
    res = {}
    for p, pair in enumerate(PAIRS):
        col = sorted(x[p] for x in nulls if x[p] == x[p])
        s = order_obs[p]
        if not col or s != s:
            res[pair] = dict(tokens_A=cnt[p][0], tokens_B=cnt[p][1], note="no tokens")
            continue
        m = sum(col) / len(col)
        sd = (sum((x - m) ** 2 for x in col) / (len(col) - 1)) ** 0.5
        ge = sum(1 for x in col if x >= s)
        res[pair] = dict(tokens_A=cnt[p][0], tokens_B=cnt[p][1], S=s, null_mean=m, null_sd=sd,
                         z=(s - m) / sd if sd else float("nan"), q95=quantile(col, 0.95),
                         q99=quantile(col, 0.99), p=(1 + ge) / (len(col) + 1),
                         pass99=s > quantile(col, 0.99), pass95=s > quantile(col, 0.95))
    return res


def observed(rings, cnt):
    orders = [None if r["n"] < 3 else list(range(r["n"])) for r in rings]
    return draw_stat(rings, cnt, orders)


def variant(loci, kind, chains, chars, skip=()):
    rings = prep(build(loci, kind, chains, chars, skip))
    cnt = token_counts(rings)
    nulls = null_stats(rings, cnt, NULL_N, SEED)
    r = one_score(rings, cnt, observed(rings, cnt), nulls)
    r["_units"] = len(rings)
    r["_units_used"] = sum(1 for x in rings if x["n"] >= 3)
    mean_pos = {}
    for p, pair in enumerate(PAIRS):
        sa = sb = 0.0
        sa, sb = stats_from_order(rings, [None if x["n"] < 3 else list(range(x["n"])) for x in rings])
        mean_pos[pair] = [sa[p] / cnt[p][0] if cnt[p][0] else float("nan"),
                          sb[p] / cnt[p][1] if cnt[p][1] else float("nan")]
    r["_mean_pos"] = mean_pos
    return r


def score(dl, out, name):
    cpath = os.path.join(out, "control_%s.json" % name)
    if not os.path.exists(cpath):
        sys.exit("control output missing: run the control stage first")
    with open(cpath) as f:
        ctl = json.load(f)
    if ctl["plan_sha256"] != plan_hash(out):
        sys.exit("plan.md changed since the control ran")
    decidable = [p for p in PAIRS if ctl["pairs"][p].get("decidable")]
    res = dict(dataset=name, decidable=decidable)
    if len(decidable) < 2:
        res.update(verdict="undecided", pass99=[], pass95=[], not_scored=True)
        return res
    loci = load(dl, name)
    main = variant(loci, "C", False, False)
    res["primary"] = {p: (main[p] if p in decidable else dict(undecided=True)) for p in PAIRS}
    res["primary"]["_units"] = main["_units"]
    res["primary"]["_units_used"] = main["_units_used"]
    res["primary"]["_mean_pos"] = main["_mean_pos"]
    passing99 = [p for p in decidable if main[p].get("pass99")]
    passing95 = [p for p in decidable if main[p].get("pass95")]
    if len(decidable) < 2:
        verdict = "undecided"
    elif len(passing99) >= 2:
        verdict = "supported"
    elif not passing95:
        verdict = "refuted"
    else:
        verdict = "mixed"
    res["verdict"] = verdict
    res["pass99"], res["pass95"] = passing99, passing95
    extras = {
        "chains": variant(loci, "C", True, False),
        "chars": variant(loci, "C", False, True),
        "no_f57v": variant(loci, "C", False, False, ("f57v",)),
        "radial": variant(loci, "R", False, False),
    }
    res["extras"] = extras
    return res


def score_text(res):
    if res.get("not_scored"):
        return ("T1613 manuscript score, %s. Decidable pairs: %s\nverdict (%s): undecided (control-failed); "
                "the manuscript was not scored.\n" % (res["dataset"], ", ".join(res["decidable"]) or "none",
                                                      "deciding" if res["dataset"] == "IT2a" else "exploratory"))
    L = ["T1613 manuscript score, %s. Decidable pairs: %s" % (res["dataset"], ", ".join(res["decidable"]) or "none"),
         "verdict (%s): %s" % ("deciding" if res["dataset"] == "IT2a" else "exploratory", res["verdict"]),
         "passing q99: %s; passing q95: %s" % (res["pass99"], res["pass95"]), ""]

    def block(title, r, only=None):
        L.append("%s | units %s, with >=3 words %s" % (title, r.get("_units"), r.get("_units_used")))
        L.append("pair | tok A/B | S | null mean | sd | z | q95 | q99 | p | >q99 | >q95")
        for pair in PAIRS:
            e = r[pair]
            if e.get("undecided"):
                L.append("%s | undecided (control), not scored" % pair)
            elif "S" not in e:
                L.append("%s | %d/%d | no tokens" % (pair, e["tokens_A"], e["tokens_B"]))
            else:
                L.append("%s | %d/%d | %s | %s | %.5f | %.2f | %s | %s | %.4f | %s | %s" % (
                    pair, e["tokens_A"], e["tokens_B"], fmt(e["S"]), fmt(e["null_mean"]), e["null_sd"],
                    e["z"], fmt(e["q95"]), fmt(e["q99"]), e["p"], "yes" if e["pass99"] else "no",
                    "yes" if e["pass95"] else "no"))
        if "_mean_pos" in r:
            L.append("mean position A/B: " + "; ".join("%s %.4f/%.4f" % (p, *r["_mean_pos"][p]) for p in PAIRS))
        L.append("")

    block("PRIMARY (loci, glyph units)", res["primary"])
    for k, title in [("chains", "chains (not deciding)"), ("chars", "per-character counts (not deciding)"),
                     ("no_f57v", "without f57v (not deciding)"), ("radial", "radial @R loci (not deciding)")]:
        block(title, res["extras"][k])
    return "\n".join(L)


def power(dl, out, name):
    """Exploratory: plant size at which a planted copy passes q99 in 90% of draws (no manuscript order used)."""
    loci = load(dl, name)
    rings = prep(build(loci, "C", False, False))
    cnt = token_counts(rings)
    nulls = null_stats(rings, cnt, NULL_N, SEED)
    res = dict(dataset=name, exploratory=True, pairs={})
    for p, pair in enumerate(PAIRS):
        col = sorted(x[p] for x in nulls)
        q99 = quantile(col, 0.99)
        nm = sum(col) / len(col)
        rng = random.Random(SEED * 1000 + 500 + p)
        us = [uniforms(rings, rng) for _ in range(CAL_DRAWS)]

        def run(delta):
            v = [draw_stat(rings, cnt, planted_orders(rings, p, delta, u))[p] for u in us]
            return sum(1 for x in v if x > q99) / len(v), sum(v) / len(v) - nm

        lo, hi = 0.0, 8.0
        top = run(hi)
        if top[0] < 0.9:
            res["pairs"][pair] = dict(reached=False, max_power=top[0], max_D=top[1])
            continue
        for _ in range(30):
            mid = (lo + hi) / 2
            if run(mid)[0] < 0.9:
                lo = mid
            else:
                hi = mid
        pw, d = run(hi)
        res["pairs"][pair] = dict(reached=True, delta=hi, power=pw, D_for_90pct=d, paragraph_D=DPAR[pair],
                                  ratio=d / DPAR[pair])
    return res


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    stage, dl, out = sys.argv[1:4]
    names = sys.argv[4:] or ["IT2a", "ZL3b"]
    for name in names:
        if stage == "control":
            res = control(dl, out, name)
            with open(os.path.join(out, "control_%s.json" % name), "w") as f:
                json.dump(res, f, indent=1, sort_keys=True)
                f.write("\n")
            with open(os.path.join(out, "control_%s.txt" % name), "w") as f:
                f.write(control_text(res))
            sys.stdout.write(control_text(res))
        elif stage == "score":
            res = score(dl, out, name)
            with open(os.path.join(out, "score_%s.json" % name), "w") as f:
                json.dump(res, f, indent=1, sort_keys=True)
                f.write("\n")
            with open(os.path.join(out, "score_%s.txt" % name), "w") as f:
                f.write(score_text(res))
            sys.stdout.write(score_text(res))
        elif stage == "power":
            res = power(dl, out, name)
            txt = json.dumps(res, indent=1, sort_keys=True) + "\n"
            with open(os.path.join(out, "power_%s.json" % name), "w") as f:
                f.write(txt)
            sys.stdout.write(txt)
        else:
            sys.exit("unknown stage")


if __name__ == "__main__":
    main()
