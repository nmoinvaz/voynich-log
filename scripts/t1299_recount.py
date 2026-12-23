#!/usr/bin/env python3
"""T1299: independent recount of T620 (hand 2, k/t drift). Standard library only.

usage: t1299_recount.py DATA_IVTFF_DIR RESULTS_T620_DIR OUT_DIR CONV [DRAWS_BIG]
CONV names a parse convention in CONVS. 'blind' is the reading fixed in plan.md before the
reviewed code was opened.
"""
import json
import os
import random
import re
import sys
from math import sqrt

CONVS = {
    "blind": dict(
        paragraph_types="P-anywhere",   # locator type contains P
        slot="kt-letter",               # every k or t letter is a slot
        slot_index="kth",               # index = which K in the word
        group="frame-slot",             # rate pooled per (frame, slot index)
        alt="first",                    # [a:b] keeps a
        comma="space",
        apostrophe="drop",
        gap_marks="space",              # <-> <~>
        bad_words="drop",               # words with ? or @..; are dropped
        halves="pages",
    ),
    "reviewed": dict(
        paragraph_types="reviewed",     # [@+*=~&]?P\w? after the comma
        slot="glyph-kt",                # glyph units cth ckh cph cfh ch sh; only bare k and t are slots
        slot_index="kth",
        group="frame-slot",
        alt="first",
        comma="space",
        apostrophe="keep",              # an apostrophe makes the word non [a-z]
        gap_marks="reviewed",           # <-> breaks the word, <~> is removed and joins the pieces
        bad_words="nonalpha",           # keep a word only if it is all [a-z]
        halves="pages",
    ),
}
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TYPE_RE = re.compile(r"[@+*=~&]?P\w?$")

SEED = 1299


def load_conv(name):
    return dict(CONVS[name])


def parse(path, cv):
    pages = {}
    order = []
    cur = None
    hdr = re.compile(r"^<(f[0-9a-z]+)>\s+<!\s*(.*)>\s*$")
    ln = re.compile(r"^<(f[0-9a-z]+)\.[^,>]*,([^>]*)>\s*(.*)$")
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            m = hdr.match(raw)
            if m:
                cur = m.group(1)
                tags = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                pages[cur] = dict(tags=tags, words=[], idx=len(order))
                order.append(cur)
                continue
            m = ln.match(raw)
            if not m:
                continue
            fid, typ, text = m.groups()
            if fid not in pages:
                continue
            if cv["paragraph_types"] == "P-anywhere" and "P" not in typ:
                continue
            if cv["paragraph_types"] == "reviewed" and not TYPE_RE.match(typ):
                continue
            pages[fid]["words"].extend(clean_words(text, cv))
    return pages, order


def clean_words(text, cv):
    t = re.sub(r"<![^>]*>", "", text)
    if cv["gap_marks"] == "space":
        t = t.replace("<->", ".").replace("<~>", ".")
    else:
        t = t.replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    if cv["apostrophe"] == "drop":
        t = t.replace("'", "")
    seps = r"[.,]" if cv["comma"] == "space" else r"[.]"
    out = []
    for w in re.split(seps, t):
        w = w.strip()
        if not w:
            continue
        if cv["bad_words"] == "drop" and ("?" in w or "@" in w):
            continue
        if cv["bad_words"] == "nonalpha" and not re.fullmatch(r"[a-z]+", w):
            continue
        out.append(w)
    return out


def slots_of(word, cv):
    """yield (frame, slot_index, is_t)"""
    if cv["slot"] == "glyph-kt":
        g = TOK.findall(word)
        pos = [i for i, c in enumerate(g) if c in ("k", "t")]
        if not pos:
            return
        frame = "|".join("K" if c in ("k", "t") else c for c in g)
        for j, i in enumerate(pos):
            yield frame, j, 1 if g[i] == "t" else 0
        return
    pos = [i for i, c in enumerate(word) if c in "kt"]
    if not pos:
        return
    frame = "".join("K" if c in "kt" else c for c in word)
    for j, i in enumerate(pos):
        yield frame, j, 1 if word[i] == "t" else 0


def leaf_no(fid):
    return int(re.match(r"f(\d+)", fid).group(1))


def select_pages(pages, order):
    sel = [f for f in order if pages[f]["tags"].get("H") == "2" and pages[f]["tags"].get("L") == "B"]
    sel.sort(key=lambda f: (leaf_no(f), pages[f]["idx"]))
    return sel


def collect(pages, sel, cv, marks=None):
    """marks: optional dict page -> list of replacement t marks in slot order."""
    recs = []  # (page, frame, j, t)
    for f in sel:
        k = 0
        for w in pages[f]["words"]:
            for fr, j, t in slots_of(w, cv):
                if marks is not None:
                    t = marks[f][k]
                recs.append((f, fr, j, t))
                k += 1
    return recs


def rates(recs):
    n = {}
    s = {}
    for f, fr, j, t in recs:
        key = (fr, j)
        n[key] = n.get(key, 0) + 1
        s[key] = s.get(key, 0) + t
    return n, s


def residuals(recs):
    """per-page dict f -> [slots, t_obs, expected, resid] over mixed groups"""
    n, s = rates(recs)
    per = {}
    for f, fr, j, t in recs:
        key = (fr, j)
        if s[key] == 0 or s[key] == n[key]:
            continue
        r = s[key] / n[key]
        d = per.setdefault(f, [0, 0, 0.0, 0.0])
        d[0] += 1
        d[1] += t
        d[2] += r
        d[3] += t - r
    return per


def leaf_table(per, pages, sel):
    leaves = []
    seen = {}
    for f in sel:
        ln = leaf_no(f)
        if ln not in seen:
            seen[ln] = dict(leaf=ln, pages=[], n=0, t=0, e=0.0, r=0.0)
            leaves.append(seen[ln])
        L = seen[ln]
        L["pages"].append(f)
        if f in per:
            d = per[f]
            L["n"] += d[0]
            L["t"] += d[1]
            L["e"] += d[2]
            L["r"] += d[3]
    return leaves


MINSIDE = 4


def scan(leaves):
    """return list of (gap_index, score) for cuts leaving >= MINSIDE leaves each side"""
    nL = len(leaves)
    R = [l["r"] for l in leaves]
    N = [l["n"] for l in leaves]
    totR = sum(R)
    totN = sum(N)
    out = []
    pr = pn = 0.0
    cum = []
    for i in range(nL):
        pr += R[i]
        pn += N[i]
        cum.append((pr, pn))
    for k in range(MINSIDE, nL - MINSIDE + 1):
        a, an = cum[k - 1]
        b, bn = totR - a, totN - an
        sc = (a * a / an if an else 0.0) + (b * b / bn if bn else 0.0)
        out.append((k, sc))
    return out


def best(scores):
    bk, bs = None, -1.0
    for k, s in scores:
        if s > bs + 1e-12:
            bk, bs = k, s
    return bk, bs


def perm_p(leaves, draws, rng):
    obs = best(scan(leaves))[1]
    idx = list(range(len(leaves)))
    ge = 0
    base = [dict(r=l["r"], n=l["n"]) for l in leaves]
    for _ in range(draws):
        rng.shuffle(idx)
        pl = [base[i] for i in idx]
        if best(scan(pl))[1] >= obs - 1e-9:
            ge += 1
    return (1 + ge) / (draws + 1)


def gap_name(leaves, k):
    a = leaves[k - 1]["pages"][-1]
    b = leaves[k]["pages"][0]
    return a, b


def ratios(leaves, k):
    t1 = sum(l["t"] for l in leaves[:k])
    e1 = sum(l["e"] for l in leaves[:k])
    t2 = sum(l["t"] for l in leaves[k:])
    e2 = sum(l["e"] for l in leaves[k:])
    return t1 / e1, t2 / e2


def location(gaps_ks, boundary_flags, peak_k):
    """gaps_ks: list of k; boundary_flags: dict k -> (qchg, ichg)"""
    res = {}
    pos = {k: i for i, k in enumerate(gaps_ks)}
    for name, fn in (("Q", lambda q, i: q), ("I", lambda q, i: i), ("Either", lambda q, i: q or i)):
        el = [pos[k] for k in gaps_ks if fn(*boundary_flags[k])]
        if not el:
            continue
        dist = lambda p: min(abs(p - e) for e in el)
        d_obs = dist(pos[peak_k])
        hit = sum(1 for p in range(len(gaps_ks)) if dist(p) <= d_obs)
        res[name] = dict(eligible=len(el), distance=d_obs, hit=hit, total=len(gaps_ks), p=hit / len(gaps_ks))
    return res


def analyze(path, cv, draws, rng):
    pages, order = parse(path, cv)
    sel = select_pages(pages, order)
    recs = collect(pages, sel, cv)
    per = residuals(recs)
    leaves = leaf_table(per, pages, sel)
    sc = scan(leaves)
    bk, bs = best(sc)
    ks = [k for k, _ in sc]
    flags = {}
    for k in ks:
        a, b = gap_name(leaves, k)
        ta, tb = pages[a]["tags"], pages[b]["tags"]
        flags[k] = (ta.get("Q") != tb.get("Q"), ta.get("I") != tb.get("I"))
    rows = []
    for k, s in sc:
        a, b = gap_name(leaves, k)
        r1, r2 = ratios(leaves, k)
        rows.append(dict(gap="%s / %s" % (a, b), quire="%s / %s" % (pages[a]["tags"].get("Q"), pages[b]["tags"].get("Q")),
                         section="%s / %s" % (pages[a]["tags"].get("I"), pages[b]["tags"].get("I")),
                         before=round(r1, 3), after=round(r2, 3), score=round(s, 3), k=k))
    # page halves
    cut = len(sel) // 2
    def half(fs):
        t = sum(per[f][1] for f in fs if f in per)
        e = sum(per[f][2] for f in fs if f in per)
        return t / e
    h1, h2 = half(sel[:cut]), half(sel[cut:])
    p = perm_p(leaves, draws, rng)
    res = dict(
        pages=len(sel), leaves=len(leaves), slots=sum(l["n"] for l in leaves), gaps=len(sc),
        half_ratios=[round(h1, 2), round(h2, 2)],
        best_gap=rows[[r["k"] for r in rows].index(bk)]["gap"], best_k=bk, best_score=round(bs, 3),
        order_p=round(p, 4), order_draws=draws,
        order_se=round(sqrt(p * (1 - p) / max(draws, 1)), 5),
        location=location(ks, flags, bk), rows=rows,
        n_mixed_groups=len({(fr, j) for f, fr, j, t in recs} & set()) or None,
    )
    res.pop("n_mixed_groups")
    return res, dict(pages=pages, sel=sel, recs=recs, leaves=leaves, cv=cv)


def controls(ctx, rng, trials=20, draws=499):
    pages, sel, cv = ctx["pages"], ctx["sel"], ctx["cv"]
    base = collect(pages, sel, cv)
    leaves0 = ctx["leaves"]
    ks = list(range(MINSIDE, len(leaves0) - MINSIDE + 1))
    mid = ks[(len(ks) - 1) // 2]  # lower median
    leaf_before = {l["leaf"] for l in leaves0[:mid]}
    # group indices by (frame, j) for shuffling
    groups = {}
    for i, (f, fr, j, t) in enumerate(base):
        groups.setdefault((fr, j), []).append(i)

    def run(recs):
        per = residuals(recs)
        lv = leaf_table(per, pages, sel)
        sc = scan(lv)
        bk, _ = best(sc)
        p = perm_p(lv, draws, rng)
        r1, r2 = ratios(lv, bk)
        return bk, p, r2 > r1

    planted_hits = false_pos = 0
    for _ in range(trials):
        sh = [r[3] for r in base]
        for idxs in groups.values():
            vals = [sh[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                sh[i] = v
        shuf = [(r[0], r[1], r[2], sh[i]) for i, r in enumerate(base)]
        bk, p, inc = run(shuf)
        if p <= 0.01:
            false_pos += 1
        pl = []
        for i, r in enumerate(base):
            t = sh[i]
            if rng.random() < 0.70:
                t = 0 if leaf_no(r[0]) in leaf_before else 1
            pl.append((r[0], r[1], r[2], t))
        bk, p, inc = run(pl)
        if p <= 0.01 and abs(bk - mid) <= 1 and inc:
            planted_hits += 1
    # artificial boundary check: five gaps, only the middle marked
    flags = {k: (k == 3, False) for k in range(1, 6)}
    art = location(list(range(1, 6)), flags, 3)["Q"]
    art_obs = art["p"]
    flags1 = {k: (k == 3, False) for k in range(1, 6)}
    # one-gap tail: observed peak one gap from the marked gap
    art_tail = location(list(range(1, 6)), flags1, 2)["Q"]["p"]
    return dict(planted_hits=planted_hits, false_positives=false_pos, trials=trials, draws=draws,
                artificial_overlap=art_obs, artificial_one_gap=art_tail, mid_k=mid)


def parse_t620(path):
    """read the published values from t620.md (allowed input) with line numbers"""
    out = {}
    src = None
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            src = line[3:].strip()
            out[src] = dict(rows=[], loc={}, line={})
            continue
        if src is None or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0].isdigit() and len(cells) == 7 and cells[1].startswith("f"):
            pass
        if len(cells) == 7 and cells[0].isdigit() and "/" in cells[1]:
            gap = cells[1].replace("**peak**", "").strip()
            out[src]["rows"].append(dict(line=i, gap=gap, quire=cells[2], section=cells[3],
                                         before=float(cells[4]), after=float(cells[5]), score=float(cells[6])))
        elif len(cells) == 7 and cells[0].isdigit() and cells[0] == "46":
            pass
        elif len(cells) == 7 and cells[0] == "46":
            pass
        if len(cells) == 7 and cells[0] == "46":
            out[src]["main"] = dict(line=i, pages=int(cells[0]), leaves=int(cells[1]), slots=int(cells[2]),
                                    half=[float(x) for x in cells[3].split("/")], gaps=int(cells[4]),
                                    best=cells[5], p=float(cells[6]))
        if len(cells) == 4 and cells[0] in ("Q", "I", "Either"):
            out[src]["loc"][cells[0]] = dict(line=i, eligible=int(cells[1]), distance=int(cells[2]), p=float(cells[3]))
        if len(cells) == 3 and cells[0] in ("ZL3b-n", "IT2a-n") and cells[1].isdigit():
            out[src]["ctrl"] = dict(line=i, hits=int(cells[1]), fp=int(cells[2]))
    ctrl = {}
    for i, line in enumerate(lines, 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and len(cells) == 3 and cells[0] in ("ZL3b-n", "IT2a-n") and cells[1].isdigit():
            ctrl[cells[0]] = dict(line=i, hits=int(cells[1]), fp=int(cells[2]))
    return out, ctrl


def main():
    data, t620dir, outdir, conv = sys.argv[1:5]
    big = int(sys.argv[5]) if len(sys.argv) > 5 else 99999
    cv = load_conv(conv)
    os.makedirs(outdir, exist_ok=True)
    results = {}
    pub, ctrl_pub = parse_t620(os.path.join(t620dir, "t620.md"))
    checks = []
    for src in ("ZL3b-n", "IT2a-n"):
        rng = random.Random(SEED)
        res, ctx = analyze(os.path.join(data, src + ".txt"), cv, 9999, rng)
        rng2 = random.Random(SEED + 1)
        res["order_p_big"] = round(perm_p(ctx["leaves"], big, rng2), 5)
        res["order_p_big_draws"] = big
        res["controls"] = controls(ctx, random.Random(SEED + 2))
        results[src] = res
        P = pub[src]
        T = "t620.md"
        deciding = src == "ZL3b-n"

        def add(row, mine, theirs, ok, line, dec=None):
            checks.append(dict(source=src, row=row, mine=mine, t620=theirs, match="yes" if ok else "NO",
                               deciding="yes" if (deciding if dec is None else dec) else "no",
                               where="%s:%d" % (T, line) if not ok else ""))
        m = P["main"]
        add("pages", res["pages"], m["pages"], res["pages"] == m["pages"], m["line"])
        add("leaves", res["leaves"], m["leaves"], res["leaves"] == m["leaves"], m["line"])
        add("slots", res["slots"], m["slots"], res["slots"] == m["slots"], m["line"])
        add("gaps", res["gaps"], m["gaps"], res["gaps"] == m["gaps"], m["line"])
        add("half ratios", "/".join("%.2f" % x for x in res["half_ratios"]), "/".join("%.2f" % x for x in m["half"]),
            res["half_ratios"] == m["half"], m["line"])
        add("best gap", res["best_gap"], m["best"], res["best_gap"] == m["best"], m["line"])
        pk = [r for r in P["rows"] if r["gap"] == m["best"]]
        mk = [r for r in res["rows"] if r["gap"] == m["best"]]
        if pk and mk:
            add("t O/E before best gap", mk[0]["before"], pk[0]["before"], abs(mk[0]["before"] - pk[0]["before"]) < 5e-4, pk[0]["line"])
            add("t O/E after best gap", mk[0]["after"], pk[0]["after"], abs(mk[0]["after"] - pk[0]["after"]) < 5e-4, pk[0]["line"])
        else:
            add("t O/E at T620's best gap", "n/a", "n/a", False, m["line"])
        p = res["order_p"]
        se = sqrt(p * (1 - p) / 9999)
        add("order p (9,999 draws; tol 3 SE=%.4f)" % (3 * se), p, m["p"], abs(p - m["p"]) <= 3 * se, m["line"])
        for b in ("Q", "I", "Either"):
            L = res["location"][b]
            Pl = P["loc"][b]
            add("eligible " + b, L["eligible"], Pl["eligible"], L["eligible"] == Pl["eligible"], Pl["line"])
            add("distance " + b, L["distance"], Pl["distance"], L["distance"] == Pl["distance"], Pl["line"])
            add("location p " + b, "%d/%d=%.4f" % (L["hit"], L["total"], L["p"]), "%.4f" % Pl["p"],
                abs(round(L["p"], 4) - Pl["p"]) < 5e-5, Pl["line"])
        for r in res["rows"]:
            pr = [x for x in P["rows"] if x["gap"] == r["gap"]]
            if not pr:
                add("gap row " + r["gap"], "present", "absent", False, m["line"], dec=False)
                continue
            pr = pr[0]
            ok = (abs(r["before"] - pr["before"]) < 5e-4 and abs(r["after"] - pr["after"]) < 5e-4
                  and abs(r["score"] - pr["score"]) < 5e-4 and r["quire"] == pr["quire"] and r["section"] == pr["section"])
            add("gap row " + r["gap"], "%s %s %s" % (r["before"], r["after"], r["score"]),
                "%s %s %s" % (pr["before"], pr["after"], pr["score"]), ok, pr["line"], dec=False)
        c = res["controls"]
        cp = ctrl_pub[src]
        add("control planted hits /20 (499 orders, own seed)", c["planted_hits"], cp["hits"], c["planted_hits"] >= 18, cp["line"], dec=False)
        add("control false positives /20", c["false_positives"], cp["fp"], c["false_positives"] <= 2, cp["line"], dec=False)
    c = results["ZL3b-n"]["controls"]
    checks.append(dict(source="both", row="artificial boundary overlap 1/5", mine=c["artificial_overlap"], t620=0.2,
                       match="yes" if abs(c["artificial_overlap"] - 0.2) < 1e-9 else "NO", deciding="no",
                       where="" if abs(c["artificial_overlap"] - 0.2) < 1e-9 else "plan.md:artificial"))
    checks.append(dict(source="both", row="artificial boundary one-gap tail 3/5", mine=c["artificial_one_gap"], t620=0.6,
                       match="yes" if abs(c["artificial_one_gap"] - 0.6) < 1e-9 else "NO", deciding="no",
                       where="" if abs(c["artificial_one_gap"] - 0.6) < 1e-9 else "plan.md:artificial"))
    with open(os.path.join(outdir, "counts_%s.json" % conv), "w") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
        fh.write("\n")
    cols = ["source", "row", "mine", "t620", "match", "deciding", "where"]
    with open(os.path.join(outdir, "checks_%s.csv" % conv), "w") as fh:
        fh.write(",".join(cols) + "\n")
        for r in checks:
            fh.write(",".join('"%s"' % str(r[c]).replace('"', '""') for c in cols) + "\n")
    dec = [r for r in checks if r["deciding"] == "yes"]
    print("deciding rows:", len(dec), "failing:", sum(1 for r in dec if r["match"] == "NO"))
    for r in checks:
        if r["match"] == "NO":
            print("FAIL", r["source"], r["row"], r["mine"], "vs", r["t620"], r["where"], "(deciding)" if r["deciding"] == "yes" else "")


if __name__ == "__main__":
    main()
