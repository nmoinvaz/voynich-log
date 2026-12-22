"""T964: independent recount of T935 (same-word choice at ch/sh, k/t, a/o). Standard library only.

usage: t964_recount.py DATA_DIR OUT_DIR [--draws=N] [--unstated=KEY=VAL ...] [--sweep]
DATA_DIR holds ZL3b-n.txt and IT2a-n.txt. Reads no T935, T913 or T442 code.
"""
import csv
import os
import random
import re
import sys
from fractions import Fraction

OPT = {"comma": "space", "pages": "ab", "ptype": "any", "first": "tag", "alt": "first", "brace": "keep",
       "qwords": "remove", "stratfeat": "yes", "pos": "all", "jsel": "prev", "nextpage": "anyvalid",
       "dprime_i": "pairs", "bench": "yes", "ytie": "mean", "yback": "2", "pn": "all", "edge": "unit"}
CHOICES = {"comma": ["space", "join"], "pages": ["ab", "all"], "ptype": ["any", "P0"],
           "first": ["tag", "at", "at_star", "at_star_eq"], "alt": ["first", "second"], "brace": ["keep", "drop"],
           "qwords": ["remove", "keep", "drop"], "stratfeat": ["yes", "no"], "pos": ["all", "eligline"],
           "jsel": ["prev", "nearest"], "nextpage": ["anyvalid", "anyelig", "featelig"],
           "dprime_i": ["pairs", "alleligible"], "bench": ["yes", "no"], "ytie": ["mean", "first", "last"],
           "yback": ["2", "none"], "pn": ["all", "elig"], "edge": ["unit", "char"]}
READINGS = [("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")]
STATED = {
    "ZL3b": dict(pairs=12831, D="+.00123", D4="+.0012", sd=".00172", npairs=9455, Dp="+.00050", Dp4="+.0005", sdp=".00100", hab="+.00574", hab4="+.0057", sdh=".00101"),
    "IT2a": dict(pairs=12678, D="+.00205", D4="+.0020", sd=".00175", npairs=9336, Dp="+.00047", Dp4="+.0005", sdp=".00103", hab="+.00619", hab4="+.0062", sdh=".00102"),
}
STATED_ARMS = {
    "ZL3b": {"ch/sh": (2758, "+.00173"), "k/t": (3153, "+.00280"), "a/o": (6920, "+.00031"), "A": (2618, "+.00576"),
             "B": (10213, "+.00007"), "edges-both-differ": (6383, "-.00242"), "edges-either-differs": (11774, "+.00078")},
    "IT2a": {"ch/sh": (2746, "-.00007"), "k/t": (3123, "+.00500"), "a/o": (6809, "+.00154"), "A": (2584, "+.00861"),
             "B": (10094, "+.00036"), "edges-both-differ": (6213, "-.00134"), "edges-either-differs": (11593, "+.00155")},
}
HEADER = re.compile(r"^<(?P<name>f[^.>,\s]+)>\s*<!(?P<hdr>.*)>\s*$")
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
ALT = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")
BENCH = ("cth", "ckh", "cph", "cfh")
EDGE_UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@[0-9]+;|.")
FEATS = ("ch/sh", "k/t", "a/o")


def Q(a, b):
    return Fraction(a, b)


def Qf(a, b):
    return a / b


class Use:
    __slots__ = ("id", "feat", "val", "mask", "pg", "line", "pos", "first", "strat", "valid", "elig", "edge", "fline")


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def clean_words(text):
    t = re.sub(r"<![^>]*>", "", text)
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = ALT.sub(lambda m: m.group(k), t)
        if new == t:
            break
        t = new
    if OPT["brace"] == "keep":
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^{}]*\}", "", t)
    t = t.replace(",", "." if OPT["comma"] == "space" else "")
    ws = [w for w in t.split(".") if w != ""]
    if OPT["qwords"] == "remove":
        ws = [w for w in ws if "?" not in w]
    return ws


def load(path):
    """-> (pages, notes). page = dict(name, section, L, lines=[dict(fline, words, first)])"""
    pages, notes, cur = [], {"mismatch": [], "dupkey": []}, None
    seen = set()
    for ln, line in enumerate(read_lines(path), 1):
        h = HEADER.match(line)
        if h:
            var = dict(re.findall(r"\$(\w)=(\S+)", h.group("hdr")))
            cur = dict(name=h.group("name"), section=(var.get("L"), var.get("H"), var.get("I")), L=var.get("L"), lines=[])
            pages.append(cur)
            continue
        m = LOCUS.match(line)
        if not m or cur is None or m.group("sfx"):
            continue
        if OPT["ptype"] == "any":
            if m.group("type") != "P":
                continue
        elif m.group("type") + m.group("tr") != "P0":
            continue
        if m.group("page") != cur["name"]:
            notes["mismatch"].append(ln)
            continue
        key = (cur["name"], int(m.group("num")))
        if key in seen:
            notes["dupkey"].append(ln)
            continue
        seen.add(key)
        text = m.group("text")
        mark = m.group("mark")
        if OPT["first"] == "tag":
            first = "<%>" in text
        elif OPT["first"] == "at":
            first = mark == "@"
        elif OPT["first"] == "at_star":
            first = mark in "@*"
        else:
            first = mark in "@*="
        cur["lines"].append(dict(fline=ln, words=clean_words(text), first=first))
    if OPT["pages"] == "ab":
        pages = [p for p in pages if p["L"] in ("A", "B")]
    return pages, notes


def scan(word):
    """-> [(feature, value, masked)] for each counted unit."""
    out, i, n = [], 0, len(word)
    bench = BENCH if OPT["bench"] == "yes" else ()
    while i < n:
        three, two, one = word[i:i + 3], word[i:i + 2], word[i]
        if three in bench:
            i += 3
        elif two in ("ch", "sh"):
            out.append(("ch/sh", 1 if two == "ch" else 0, word[:i] + "#" + word[i + 2:]))
            i += 2
        else:
            if one in "kt":
                out.append(("k/t", 1 if one == "k" else 0, word[:i] + "#" + word[i + 1:]))
            elif one in "ao":
                out.append(("a/o", 1 if one == "a" else 0, word[:i] + "#" + word[i + 1:]))
            i += 1
    return out


def edge_of(words, wi):
    if OPT["edge"] == "char":
        return (words[wi - 1][-1] if wi > 0 else "", words[wi + 1][0] if wi + 1 < len(words) else "")
    return (EDGE_UNIT.findall(words[wi - 1])[-1] if wi > 0 else "",
            EDGE_UNIT.findall(words[wi + 1])[0] if wi + 1 < len(words) else "")


def build(pages, Qf_):
    """Build uses, strata and per-page structures."""
    uses, strata, skey = [], [], {}
    for pgi, pg in enumerate(pages):
        pos_all = 0
        pos_el = 0
        for li, ln in enumerate(pg["lines"]):
            words = ln["words"]
            for wi, w in enumerate(words):
                pos = pos_all if OPT["pos"] == "all" else pos_el
                pos_all += 1
                if not ln["first"]:
                    pos_el += 1
                if OPT["qwords"] == "drop" and "?" in w:
                    continue
                for feat, val, mask in scan(w):
                    u = Use()
                    u.id = len(uses)
                    u.feat, u.val, u.mask, u.pg, u.line, u.pos, u.first, u.fline = feat, val, mask, pgi, li, pos, ln["first"], ln["fline"]
                    u.edge = edge_of(words, wi)
                    key = (feat if OPT["stratfeat"] == "yes" else "", mask, pg["section"])
                    sid = skey.get(key)
                    if sid is None:
                        sid = skey[key] = len(strata)
                        strata.append(dict(key=key, ids=[], sumv=0))
                    u.strat = sid
                    strata[sid]["ids"].append(u.id)
                    strata[sid]["sumv"] += val
                    uses.append(u)
    for st in strata:
        st["N"] = len(st["ids"])
        st["valid"] = st["N"] >= 10
    for u in uses:
        u.valid = strata[u.strat]["valid"]
        u.elig = u.valid and not u.first
    return uses, strata


def stats(uses, strata, Qf_):
    if OPT["pn"] == "elig":
        for st in strata:
            st["Ne"] = sum(1 for x in st["ids"] if uses[x].elig)
            st["sume"] = sum(uses[x].val for x in st["ids"] if uses[x].elig)
    for st in strata:
        if st["valid"]:
            n, sv = (st["N"], st["sumv"]) if OPT["pn"] == "all" else (st["Ne"], st["sume"])
            if n < 2:
                st["p"], st["E"] = Qf_(0, 1) if n == 0 else Qf_(sv, n), Qf_(0, 1)
                continue
            p = Qf_(sv, n)
            st["p"] = p
            st["E"] = -p * (1 - p) / (n - 1)
    r = [None] * len(uses)
    for u in uses:
        if u.valid:
            r[u.id] = u.val - strata[u.strat]["p"]
    return r


def make_pairs(pages, uses):
    groups = {}
    for u in uses:
        if u.elig:
            groups.setdefault((u.pg, u.feat), []).append(u)
    pairs = []
    for key in sorted(groups):
        lst = groups[key]
        for idx, u in enumerate(lst):
            j = None
            for q in range(idx - 1, -1, -1):
                c = lst[q]
                if c.strat != u.strat:
                    continue
                if u.pos - c.pos >= 2:
                    j = q
                    break
                if OPT["jsel"] == "prev":
                    break
            if j is None:
                continue
            k = idx - j
            best, ys = None, []
            for q in range(idx):
                c = lst[q]
                if c.strat == u.strat or u.pos - c.pos < (2 if OPT["yback"] == "2" else 0):
                    continue
                dist = abs((idx - q) - k)
                if best is None or dist < best:
                    best, ys = dist, [c]
                elif dist == best:
                    ys.append(c)
            if not ys:
                continue
            if OPT["ytie"] == "first":
                ys = ys[:1]
            elif OPT["ytie"] == "last":
                ys = ys[-1:]
            pairs.append((u, lst[j], ys, idx + 1, j + 1))
    return pairs, groups


def next_pages(pages, uses):
    mode = OPT["nextpage"]
    anyv, anye, fe = set(), set(), set()
    for u in uses:
        if u.valid:
            anyv.add(u.pg)
        if u.elig:
            anye.add(u.pg)
            fe.add((u.pg, u.feat))
    by_sec = {}
    for i, pg in enumerate(pages):
        by_sec.setdefault(pg["section"], []).append(i)

    def nxt(pgi, feat):
        lst = by_sec[pages[pgi]["section"]]
        for q in lst[lst.index(pgi) + 1:]:
            if mode == "anyvalid" and q in anyv:
                return q
            if mode == "anyelig" and q in anye:
                return q
            if mode == "featelig" and (q, feat) in fe:
                return q
        return None
    return nxt


def mean(xs):
    return sum(xs) / len(xs)


def observed(pages, uses, strata, Qf_):
    r = stats(uses, strata, Qf_)
    pairs, groups = make_pairs(pages, uses)
    nxt = next_pages(pages, uses)
    est, efeat = {}, {}
    for u in uses:
        if u.elig:
            est.setdefault((u.pg, u.strat), []).append(u)
            efeat.setdefault((u.pg, u.feat), []).append(u)
    rows = []
    for u, ju, ys, si, sj in pairs:
        E = strata[u.strat]["E"]
        cij = r[u.id] * r[ju.id] - E
        cy = mean([r[u.id] * r[y.id] for y in ys])
        rows.append(dict(i=u, j=ju, n_y=len(ys), s_i=si, s_j=sj, d=cij - cy, hab=cy))
    dprime = []
    if OPT["dprime_i"] == "pairs":
        items = [u for u, _, _, _, _ in pairs]
    else:
        items = [u for u in uses if u.elig]
    for u in items:
        q = nxt(u.pg, u.feat)
        if q is None:
            continue
        J = est.get((q, u.strat), [])
        Y = [y for y in efeat.get((q, u.feat), []) if y.strat != u.strat]
        if not J or not Y:
            continue
        E = strata[u.strat]["E"]
        dprime.append((u, mean([r[u.id] * r[j.id] - E for j in J]) - mean([r[u.id] * r[y.id] for y in Y])))
    return dict(r=r, rows=rows, dprime=dprime, pairs=pairs, groups=groups, nxt=nxt, est=est, efeat=efeat)


def arms(rows, pages):
    out = {}
    for f in FEATS:
        out[f] = [x["d"] for x in rows if x["i"].feat == f]
    for L in ("A", "B"):
        out[L] = [x["d"] for x in rows if pages[x["i"].pg]["L"] == L]
    out["edges-both-differ"] = [x["d"] for x in rows if x["i"].edge[0] != x["j"].edge[0] and x["i"].edge[1] != x["j"].edge[1]]
    out["edges-either-differs"] = [x["d"] for x in rows if x["i"].edge[0] != x["j"].edge[0] or x["i"].edge[1] != x["j"].edge[1]]
    return out


def fmt(fr, nd=5):
    fr = Fraction(fr)
    neg = fr < 0
    n = abs(fr) * 10 ** nd
    q = (2 * n.numerator + n.denominator) // (2 * n.denominator)
    s = "%0*d" % (nd + 1, q)
    body = "." + s[-nd:] if s[:-nd] == "0" else s[:-nd] + "." + s[-nd:]
    return ("-" if neg else "+") + body


def parse_stated(s):
    neg = s.startswith("-")
    s = s.lstrip("+-")
    f = Fraction(int(s.replace(".", "")), 10 ** len(s.split(".")[1]))
    return -f if neg else f


def close(mine, stated4):
    return fmt(mine, 4) == stated4


def close5(mine, stated):
    return abs(Fraction(mine) - parse_stated(stated)) < Fraction(5, 10 ** 6)


def sd_of(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def null_machinery(obs, uses, strata, pages):
    """Prepare flat structures; returns draw(values)->(D, Dp, hab) in floats."""
    npairs = len(obs["pairs"])
    pi = [u.id for u, _, _, _, _ in obs["pairs"]]
    pj = [j.id for _, j, _, _, _ in obs["pairs"]]
    pys = [tuple(y.id for y in ys) for _, _, ys, _, _ in obs["pairs"]]
    Esum = sum(float(strata[u.strat]["E"]) for u, _, _, _, _ in obs["pairs"])
    gs_idx, gg_idx, gs_mem, gg_mem = {}, {}, [], []
    items = []
    for u, _ in obs["dprime"]:
        q = obs["nxt"](u.pg, u.feat)
        ks, kg = (q, u.strat), (q, u.feat)
        if ks not in gs_idx:
            gs_idx[ks] = len(gs_mem)
            gs_mem.append([x.id for x in obs["est"].get(ks, [])])
        if kg not in gg_idx:
            gg_idx[kg] = len(gg_mem)
            gg_mem.append([x.id for x in obs["efeat"].get(kg, [])])
        cJ = len(gs_mem[gs_idx[ks]])
        cY = len(gg_mem[gg_idx[kg]]) - cJ
        items.append((u.id, gs_idx[ks], gg_idx[kg], cJ, cY, float(strata[u.strat]["E"])))
    pooled = [(st["ids"], float(st["p"])) for st in strata if st["valid"]]

    def draw(vals):
        r = {}
        for ids, p in pooled:
            for x in ids:
                r[x] = vals[x] - p
        ds = hb = 0.0
        for a in range(npairs):
            ri = r[pi[a]]
            ys = pys[a]
            my = sum(r[y] for y in ys) / len(ys)
            ds += ri * (r[pj[a]] - my)
            hb += ri * my
        D = (ds - Esum) / npairs
        hab = hb / npairs
        ss = [sum(r[x] for x in m) for m in gs_mem]
        sg = [sum(r[x] for x in m) for m in gg_mem]
        dp = 0.0
        for iid, s, g, cJ, cY, E in items:
            dp += r[iid] * (ss[s] / cJ - (sg[g] - ss[s]) / cY) - E
        Dp = dp / len(items) if items else 0.0
        return D, Dp, hab
    return draw


def run_reading(path, label, draws, with_null=True):
    pages, notes = load(path)
    uses, strata = build(pages, Q)
    obs = observed(pages, uses, strata, Q)
    res = dict(pages=pages, notes=notes, uses=uses, strata=strata, obs=obs)
    rows = obs["rows"]
    res["pairs"] = len(rows)
    res["D"] = sum(x["d"] for x in rows) / len(rows)
    res["hab"] = sum(x["hab"] for x in rows) / len(rows)
    res["npairs"] = len(obs["dprime"])
    res["Dp"] = sum(d for _, d in obs["dprime"]) / len(obs["dprime"])
    res["arms"] = {k: (len(v), (sum(v) / len(v)) if v else None) for k, v in arms(rows, pages).items()}
    if with_null:
        draw = null_machinery(obs, uses, strata, pages)
        v0 = {u.id: u.val for u in uses if u.valid}
        o = draw(v0)
        res["route2"] = (o, (float(res["D"]), float(res["Dp"]), float(res["hab"])))
        rng = random.Random("964:%s" % label)
        pools = [[st["ids"], [uses[x].val for x in st["ids"]]] for st in strata if st["valid"]]
        Ds, Dps, Hs = [], [], []
        hits = hitsp = hitsh = 0
        fD, fDp, fH = float(res["D"]), float(res["Dp"]), float(res["hab"])
        for _ in range(draws):
            vals = {}
            for ids, vs in pools:
                sv = vs[:]
                rng.shuffle(sv)
                for x, v in zip(ids, sv):
                    vals[x] = v
            D, Dp, H = draw(vals)
            Ds.append(D)
            Dps.append(Dp)
            Hs.append(H)
            hits += D >= fD
            hitsp += Dp >= fDp
            hitsh += H >= fH
        res["null"] = dict(sd=sd_of(Ds), sdp=sd_of(Dps), sdh=sd_of(Hs), p=(1 + hits) / (1 + draws),
                           pp=(1 + hitsp) / (1 + draws), ph=(1 + hitsh) / (1 + draws), draws=draws)
    return res


def brute(pages_in):
    """Reference by definition on synthetic pages: returns (pairs, D) in fractions."""
    from collections import defaultdict
    cnt = defaultdict(int)
    sm = defaultdict(int)
    allu = []
    for pgi, pg in enumerate(pages_in):
        words_before = 0
        for li, ln in enumerate(pg["lines"]):
            for wi, w in enumerate(ln["words"]):
                for feat, val, mask in scan(w):
                    key = (feat, mask, pg["section"])
                    cnt[key] += 1
                    sm[key] += val
                    allu.append((pgi, li, words_before + wi, feat, val, key, ln["first"]))
            words_before += len(ln["words"])
    ds = []
    for pgi in range(len(pages_in)):
        for feat in FEATS:
            el = [u for u in allu if u[0] == pgi and u[3] == feat and not u[6] and cnt[u[5]] >= 10]
            for a, u in enumerate(el):
                same = [(b, el[b]) for b in range(a) if el[b][5] == u[5]]
                if OPT["jsel"] == "nearest":
                    same = [x for x in same if u[2] - x[1][2] >= 2]
                if not same:
                    continue
                b, jw = same[-1]
                if u[2] - jw[2] < 2:
                    continue
                k = (a + 1) - (b + 1)
                oth = [(c, el[c]) for c in range(a) if el[c][5] != u[5] and u[2] - el[c][2] >= 2]
                if not oth:
                    continue
                m = min(abs((a - c) - k) for c, _ in oth)
                yy = [x for c, x in oth if abs((a - c) - k) == m]

                def rr(x):
                    return x[4] - Fraction(sm[x[5]], cnt[x[5]])
                p = Fraction(sm[u[5]], cnt[u[5]])
                E = -p * (1 - p) / (cnt[u[5]] - 1)
                ds.append(rr(u) * rr(jw) - E - sum(rr(u) * rr(y) for y in yy) / len(yy))
    return len(ds), (sum(ds) / len(ds) if ds else None)


def synth(rng, plant=0.0, npages=70):
    tmpl = [("ch/sh", "#edy", ("ch", "sh")), ("k/t", "#ol", ("k", "t")), ("a/o", "d#r", ("a", "o"))]
    pages = []
    for p in range(npages):
        sec = ("A" if p % 2 else "B", "1", "H")
        last = {}
        lines = []
        for li in range(8):
            words = []
            for wi in range(9):
                t = tmpl[rng.randrange(3)]
                fam = rng.randrange(2)
                wkey = (t[1], fam)
                if plant and wkey in last and rng.random() < plant:
                    v = last[wkey]
                else:
                    v = rng.randrange(2)
                last[wkey] = v
                form = t[1].replace("#", t[2][v])
                words.append(form + ("y" if fam else ""))
            lines.append(dict(fline=li + 1, words=words, first=(li == 0)))
        pages.append(dict(name="f%dr" % p, section=sec, L=sec[0], lines=lines))
    return pages


def fixtures(chk):
    sc = lambda w: [(f, v, m) for f, v, m in scan(w)]
    chk("fixture-unit-bench", sc("cthol") == [("a/o", 0, "cth#l")] and sc("ckhor") == [("a/o", 0, "ckh#r")] and sc("cphy") == [], str(sc("cthol")))
    chk("fixture-unit-chsh", sc("chedy") == [("ch/sh", 1, "#edy")] and sc("shedy") == [("ch/sh", 0, "#edy")], str(sc("chedy")))
    chk("fixture-unit-kt-ao", [x[0] for x in sc("qokal")] == ["a/o", "k/t", "a/o"] and sc("kchsh") == [("k/t", 1, "#chsh"), ("ch/sh", 1, "k#sh"), ("ch/sh", 0, "kch#")], str(sc("kchsh")))
    chk("fixture-unit-ssh", sc("ssh") == [("ch/sh", 0, "s#")] and sc("chh") == [("ch/sh", 1, "#h")], str(sc("ssh")))
    rng = random.Random("964:fixtures")
    base = synth(rng, 0.0)
    pl = synth(random.Random("964:plant"), 0.5)
    for name, pages_in in (("plain", base), ("planted", pl)):
        uses, strata = build(pages_in, Q)
        o = observed(pages_in, uses, strata, Q)
        n, Db = brute(pages_in)
        D = sum(x["d"] for x in o["rows"]) / len(o["rows"])
        chk("fixture-brute-%s" % name, n == len(o["rows"]) and D == Db, "pairs %d vs %d" % (len(o["rows"]), n))
        if name == "plain":
            chk("fixture-null-D-near-zero", abs(float(D)) < 0.01, "D %s" % fmt(D))
            dr = null_machinery(o, uses, strata, pages_in)
            got = dr({u.id: u.val for u in uses if u.valid})
            chk("fixture-route2-plain", abs(got[0] - float(D)) < 1e-12, "%s vs %s" % (got[0], float(D)))
        else:
            chk("fixture-plant-raises-D", float(D) > 0.02, "D %s" % fmt(D))
    # mutant: take a random earlier use as j rather than the same word's: D must collapse on the plant
    uses, strata = build(pl, Q)
    o = observed(pl, uses, strata, Q)
    r = o["r"]
    mut = random.Random("964:mut2")
    vs = []
    for u, j, ys, _, _ in o["pairs"]:
        cand = [x for x in o["groups"][(u.pg, u.feat)] if x.id != u.id and x.strat != u.strat]
        jm = mut.choice(cand)
        vs.append(r[u.id] * r[jm.id] - sum(r[u.id] * r[y.id] for y in ys) / len(ys))
    Dm = sum(vs) / len(vs)
    Dtrue = sum(x["d"] for x in o["rows"]) / len(o["rows"])
    chk("fixture-mutant-j-fails", float(Dm) < float(Dtrue) / 3, "mutant %s true %s" % (fmt(Dm), fmt(Dtrue)))
    cases = [("+.0012", Fraction(12266, 10 ** 7), True), ("+.0012", Fraction(1249, 10 ** 6), True), ("+.0012", Fraction(1250, 10 ** 6), False),
             ("+.0012", Fraction(1149, 10 ** 6), False), ("+.0020", Fraction(20434, 10 ** 7), True), ("-.0001", Fraction(-72, 10 ** 6), True),
             ("+.0021", Fraction(20434, 10 ** 7), False)]
    bad = [c for c in cases if close(c[1], c[0]) != c[2]]
    chk("fixture-pass-rule-boundaries", not bad, "%d of %d" % (len(cases) - len(bad), len(cases)))


def run(data, out, draws):
    checks = []

    def chk(name, ok, detail, info=False):
        checks.append((name, "pass" if ok else ("info" if info else "FAIL"), detail))

    summary, armrows = [], []
    for label, fn in READINGS:
        path = os.path.join(data, fn)
        res = run_reading(path, label, draws)
        st = STATED[label]
        chk("%s-loader-notes" % label, not res["notes"]["mismatch"] and not res["notes"]["dupkey"],
            "page mismatches %d, duplicate keys %d" % (len(res["notes"]["mismatch"]), len(res["notes"]["dupkey"])))
        first = res["obs"]["rows"][0]["i"].fline if res["obs"]["rows"] else 0
        where = "first pair %s:%d" % (fn, first)
        chk("%s-pairs" % label, res["pairs"] == st["pairs"], "got %d expect %d (%s)" % (res["pairs"], st["pairs"], where))
        chk("%s-D" % label, close(res["D"], st["D4"]), "got %s (4 decimals %s) expect %s" % (fmt(res["D"], 7), fmt(res["D"], 4), st["D4"]))
        chk("%s-D-5dp" % label, close5(res["D"], st["D"]), "got %s expect %s (not decisive: the rule is 4 decimals)" % (fmt(res["D"]), st["D"]), True)
        chk("%s-next-page-pairs" % label, res["npairs"] == st["npairs"], "got %d expect %d" % (res["npairs"], st["npairs"]))
        chk("%s-Dprime" % label, close(res["Dp"], st["Dp4"]), "got %s (4 decimals %s) expect %s" % (fmt(res["Dp"], 7), fmt(res["Dp"], 4), st["Dp4"]))
        chk("%s-Dprime-5dp" % label, close5(res["Dp"], st["Dp"]), "got %s expect %s (not decisive)" % (fmt(res["Dp"]), st["Dp"]), True)
        chk("%s-page-habit" % label, close(res["hab"], st["hab4"]), "got %s (4 decimals %s) expect %s" % (fmt(res["hab"], 7), fmt(res["hab"], 4), st["hab4"]))
        chk("%s-page-habit-5dp" % label, close5(res["hab"], st["hab"]), "got %s expect %s (not decisive)" % (fmt(res["hab"]), st["hab"]), True)
        nl = res["null"]
        for key, name, sdkey in (("sd", "D", "sd"), ("sdp", "Dprime", "sdp"), ("sdh", "page-habit", "sdh")):
            exp = float(parse_stated(st[sdkey]))
            chk("%s-null-sd-%s" % (label, name), abs(nl[key] - exp) <= 0.15 * exp, "got %.5f expect %s (within 15%%: %.2f%%)" % (nl[key], st[sdkey], 100 * (nl[key] / exp - 1)))
        o2, o1 = res["route2"]
        chk("%s-two-routes" % label, all(abs(a - b) < 1e-12 for a, b in zip(o2, o1)), "D %.3e Dprime %.3e habit %.3e" % tuple(abs(a - b) for a, b in zip(o2, o1)))
        summary.append([label, res["pairs"], fmt(res["D"]), "%.5f" % nl["sd"], "%.5f" % nl["p"], res["npairs"], fmt(res["Dp"]), "%.5f" % nl["sdp"],
                        "%.5f" % nl["pp"], fmt(res["hab"]), "%.5f" % nl["sdh"], "%.5f" % nl["ph"], len(res["uses"]), sum(1 for s in res["strata"] if s["valid"]), nl["draws"]])
        for k, (n, v) in res["arms"].items():
            exp = STATED_ARMS[label].get(k)
            ok = exp is not None and n == exp[0] and v is not None and close5(v, exp[1])
            armrows.append([label, k, n, "" if v is None else fmt(v), "" if exp is None else "%d %s" % exp, "match" if ok else "differs"])
            if exp is not None:
                chk("%s-arm-%s" % (label, k), ok, "got %d pairs %s expect %s (beside, not decisive)" % (n, "" if v is None else fmt(v), exp), True)
        with open(os.path.join(out, "pairs_%s.csv" % label), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["page", "file_line_i", "file_line_j", "feature", "s_i", "s_j", "n_y", "d"])
            for x in res["obs"]["rows"]:
                w.writerow([res["pages"][x["i"].pg]["name"], "%s:%d" % (fn, x["i"].fline), "%s:%d" % (fn, x["j"].fline), x["i"].feat, x["s_i"], x["s_j"], x["n_y"], "%.12f" % float(x["d"])])
    fixtures(chk)
    v = "supported" if all(c[1] != "FAIL" for c in checks) else "see checks"
    chk("verdict", v == "supported", v)

    def wr(name, head, rows):
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)
    wr("summary.csv", ["reading", "pairs", "D", "null_sd", "p", "next_page_pairs", "Dprime", "sd_Dprime", "p_Dprime", "page_habit", "sd_habit", "p_habit", "uses", "valid_strata", "draws"], summary)
    wr("arms.csv", ["reading", "arm", "pairs", "D", "T935", "match"], armrows)
    wr("checks.csv", ["check", "result", "detail"], checks)
    return checks


def sweep(data, out, name="unstated.csv"):
    base = dict(OPT)
    rows = []
    for key, vals in CHOICES.items():
        for v in vals:
            OPT.clear()
            OPT.update(base)
            OPT[key] = v
            cells, fails = [], 0
            for label, fn in READINGS:
                st = STATED[label]
                try:
                    pages, _ = load(os.path.join(data, fn))
                    uses, strata = build(pages, Qf)
                    o = observed(pages, uses, strata, Qf)
                    n = len(o["rows"])
                    D = sum(x["d"] for x in o["rows"]) / n
                    hab = sum(x["hab"] for x in o["rows"]) / n
                    npr = len(o["dprime"])
                    Dp = sum(d for _, d in o["dprime"]) / npr
                except Exception as exc:
                    cells.append("%s error %s" % (label, type(exc).__name__))
                    fails += 4
                    continue
                f = [n != st["pairs"], not close(Fraction(D).limit_denominator(10 ** 9), st["D4"]),
                     npr != st["npairs"], not close(Fraction(Dp).limit_denominator(10 ** 9), st["Dp4"]),
                     not close(Fraction(hab).limit_denominator(10 ** 9), st["hab4"])]
                fails += sum(f)
                cells.append("%s pairs %d D %s npairs %d D' %s hab %s" % (label, n, fmt(Fraction(D).limit_denominator(10 ** 9), 7), npr, fmt(Fraction(Dp).limit_denominator(10 ** 9), 7), fmt(Fraction(hab).limit_denominator(10 ** 9), 7)))
            rows.append([key, v, "default" if v == base[key] else "variant", fails] + cells)
    OPT.clear()
    OPT.update(base)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "value", "kind", "failing_decisive_numbers", "ZL3b", "IT2a"])
        w.writerows(rows)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    do_sweep, draws, name = False, 2000, "unstated.csv"
    for a in sys.argv[1:]:
        if a == "--sweep":
            do_sweep = True
        elif a.startswith("--name="):
            name = a.split("=")[1]
        elif a.startswith("--draws="):
            draws = int(a.split("=")[1])
        elif a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            assert k in OPT and v in CHOICES[k], a
            OPT[k] = v
    data, out = args[0], args[1]
    os.makedirs(out, exist_ok=True)
    if do_sweep:
        sweep(data, out, name)
        return
    checks = run(data, out, draws)
    for c in checks:
        if c[1] == "FAIL":
            print(*c, sep="\t")
    print(open(os.path.join(out, "summary.csv")).read())


if __name__ == "__main__":
    main()
