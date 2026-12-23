#!/usr/bin/env python3
"""T1114: independent recount of T828 (page-turn echo direction). Standard library only."""
import argparse, csv, gzip, io, math, os, random, re, sys, unicodedata

OPT = dict(
    branch=0,          # [a:b] -> a (0) or b (1)
    label_types="L",   # locus types counted as labels
    para_types="P",
    apos="sep",        # ' and ? : sep (separator) or drop (deleted inside the word)
    at_ent="drop",     # @NNN; : drop or sep
    brace="keep",      # {x}: keep letters
    foot_borrow=0,     # 1: borrow words from earlier lines when the last line has <3
    page_filter="rv",  # all or rv (only f<n>r/v)
    skip_empty_last=1, # last paragraph line must hold a word
    min_len=4,
    offset="marker",   # marker: lines i,i+1,i+2 with no @ or * on i+1, i+2; para: <%> and <$> flags
    latin_stop=400,    # stop after the book that brings the page count to this; 0 keeps every book
    latin_norm=0,      # 1: NFKD and strip accents
    strict=1,          # 1: split on . and , only, keep whole [a-z]+ tokens, tags removed without a gap
    text_any=1,        # 1: a page has text when any locus type holds a word
)

def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass

HDR = re.compile(r"^<(f[^.>\s]*)>\s*<!(.*)>\s*$")
LOC = re.compile(r"^<([^>.\s]+)\.([^,>;\s]+)[,;]?([^>]*)>\s*(.*)$")
GRP = re.compile(r"\[([^\]\[:]*):([^\]\[]*)\]")

def clean_words(text, o):
    if o["strict"]:
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", lambda m: m.group(1) if o["branch"] == 0 else (m.group(2) or ":")[1:] or m.group(1), text)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"", t).replace(",", ".")
        return [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
    t = re.sub(r"<![^>]*>", "", text)
    t = t.replace("<->", " ").replace("<~>", " ")
    t = re.sub(r"<[^>]*>", "", t)
    t = GRP.sub(lambda m: m.group(1 + o["branch"]), t)
    t = re.sub(r"@\d+;", "" if o["at_ent"] == "drop" else " ", t)
    t = t.replace("{", "").replace("}", "")
    if o["apos"] == "drop":
        t = t.replace("'", "").replace("?", "")
    else:
        t = t.replace("'", " ").replace("?", " ")
    return re.findall(r"[a-z]+", t)

def parse(path, o):
    pages, cur = [], None
    groups_all = groups_pl = 0
    with open(path, encoding="latin-1") as fh:
        for ln, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            if line.startswith("#") or not line.strip():
                continue
            m = HDR.match(line)
            if m:
                attrs = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                if o["page_filter"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", m.group(1)):
                    cur = None
                    continue
                cur = dict(name=m.group(1), line=ln, Q=attrs.get("Q"), H=attrs.get("H"),
                           L=attrs.get("L"), I=attrs.get("I"), lines=[], labels=[], nany=0, seq=[])
                pages.append(cur)
                continue
            m = LOC.match(line)
            if not m or cur is None:
                continue
            typ = m.group(3).lstrip("@+*=&~-")[:1]
            body = m.group(4)
            nc = re.sub(r"<![^>]*>", "", body)
            groups_all += len(GRP.findall(nc))
            _w = clean_words(body, o)
            cur["nany"] += len(_w)
            if _w:
                mk = m.group(3)[:1]
                cur["seq"].append((m.group(3).lstrip("@+*=&~-"), _w, mk if mk in "@+*=&~" else ""))
            if typ in o["para_types"]:
                groups_pl += len(GRP.findall(nc))
                ws = clean_words(body, o)
                cur["lines"].append(dict(line=ln, words=ws, start="<%>" in nc, end="<$>" in nc))
            elif typ in o["label_types"]:
                groups_pl += len(GRP.findall(nc))
                cur["labels"].extend(clean_words(body, o))
    return pages, groups_all, groups_pl

def finish(pages, o):
    out = []
    for p in pages:
        allw = [w for l in p["lines"] for w in l["words"]]
        if o["text_any"]:
            if not p["nany"]:
                continue
        elif not allw:
            continue
        p["first"] = allw[:3]
        ls = [l for l in p["lines"] if l["words"]] if o["skip_empty_last"] else p["lines"]
        last = ls[-1]["words"] if ls else []
        if o["foot_borrow"] and len(last) < 3:
            last = allw[-3:]
        p["foot"] = last[-3:] + p["labels"]
        out.append(p)
    return out

def near(a, b):
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]

def match(A, B, mn=4, fn=near):
    for a in A:
        if len(a) < mn:
            continue
        for b in B:
            if len(b) >= mn and fn(a, b):
                return 1
    return 0

def exact(a, b):
    return a == b

def tail_exact(m, D):
    b0 = max(0, -((-(D + m)) // 2))
    if b0 > m:
        return 0.0
    return sum(math.comb(m, b) for b in range(b0, m + 1)) / 2 ** m

def d_needed(m, alpha=0.05):
    for b in range(m + 1):
        D = 2 * b - m
        if D > 0 and tail_exact(m, D) <= alpha:
            return D
    return None

def sampled_p(rng, m, D, n=10000):
    if m == 0:
        return 1.0
    thr = -((-(D + m)) // 2)
    gb = rng.getrandbits
    c = 0
    for _ in range(n):
        if 2 * gb(m).bit_count() - m >= D:
            c += 1
    return (1 + c) / (n + 1)

def turns_of(pages, mn=4):
    """list of (i, j, F, R, withinquire)"""
    res = []
    for i in range(len(pages) - 1):
        a, b = pages[i], pages[i + 1]
        F = match(a["foot"], b["first"], mn)
        R = match(a["first"], b["foot"], mn)
        res.append((i, i + 1, F, R, a["Q"] == b["Q"]))
    return res

def summarize(turns):
    F = sum(t[0] for t in turns)
    R = sum(t[1] for t in turns)
    m = sum(1 for t in turns if t[0] != t[1])
    return F, R, F - R, m

def fmt(x):
    return ("%.4f" % x) if isinstance(x, float) else str(x)

def write_csv(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(x) for x in r])

def load(dl, name, o):
    path = os.path.join(dl, "ivtff", name)
    pages, ga, gp = parse(path, o)
    return finish(pages, o), ga, gp, path

READINGS = [("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")]

PUB = {
    ("ZL3b", 0): dict(pages=226, trans=225, joins=17, within=208, fexact=5, fnear=25, joins_hit=0,
                      F=25, R=18, D=7, m=35, need=11, p=0.153, plant=996, scr=20),
    ("IT2a", 0): dict(pages=225, trans=224, joins=17, within=207, F=24, R=18, D=6, m=36, need=12, p=0.204,
                      plant=964, scr=21),
    ("ZL3b", 1): dict(F=25, R=19, D=6, m=36, need=12, p=0.206, groups=817),
}

class Checks:
    def __init__(self):
        self.rows = []

    def add(self, cid, item, reading, pub, mine, lo=None, hi=None, cases="", note=""):
        if lo is None:
            lo = hi = pub
        ok = (lo <= mine <= hi)
        tol = "exact" if lo == hi else "%s..%s" % (fmt(lo), fmt(hi))
        self.rows.append([cid, item, reading, pub, mine, tol, "pass" if ok else "FAIL", cases if not ok else "", note])
        return ok

    def write(self, path):
        write_csv(path, ["id", "item", "reading", "published", "mine", "tolerance", "result", "failing_cases", "note"],
                  self.rows)

def mc_band(p, n, k=3):
    se = math.sqrt(p * (1 - p) / n)
    return se, k * se

def hdr_ref(path, ln, dl):
    return "dl/ivtff/%s:%d" % (os.path.basename(path), ln)

def run_scores(dl, out, o, ck, tag="", only=None):
    rows = []
    seeds = {}
    state = {}
    for name, fn in READINGS + [("ZL3b", "ZL3b-n.txt")]:
        pass
    for name, fn, br in [("ZL3b", "ZL3b-n.txt", 0), ("IT2a", "IT2a-n.txt", 0), ("ZL3b", "ZL3b-n.txt", 1)]:
        oo = dict(o, branch=br)
        pages, ga, gp, path = load(dl, fn, oo)
        key = (name, br)
        pub = PUB[key]
        tr = turns_of(pages, oo["min_len"])
        within = [t for t in tr if t[4]]
        joins = [t for t in tr if not t[4]]
        rd = "%s V%d" % (name, br)
        if br == 0:
            ck.add("0.pages", "text pages", rd, pub["pages"], len(pages))
            ck.add("0.trans", "page transitions", rd, pub["trans"], len(tr))
            ck.add("0.joins", "quire joins", rd, pub["joins"], len(joins))
            ck.add("0.within", "within-quire turns", rd, pub["within"], len(within))
        else:
            ga2 = parse(path, dict(oo, page_filter="all"))[1]
            ck.add("0.groups", "[a:b] groups (all loci, all pages)", rd, pub["groups"], ga2, note="f<n>r/v pages only: %d" % ga)
        if name == "ZL3b" and br == 0:
            fe = sum(match(pages[t[0]]["foot"], pages[t[1]]["first"], oo["min_len"], exact) for t in tr)
            fn_ = sum(t[2] for t in tr)
            jh = sum(t[2] for t in joins)
            ck.add("1.fexact", "forward-only exact matches over all transitions", rd, pub["fexact"], fe,
                   cases=";".join(hdr_ref(path, pages[t[0]]["line"], dl) for t in tr if match(pages[t[0]]["foot"], pages[t[1]]["first"], oo["min_len"], exact)))
            ck.add("1.fnear", "forward-only within one edit over all transitions", rd, pub["fnear"], fn_,
                   cases=";".join(hdr_ref(path, pages[t[0]]["line"], dl) for t in tr if t[2]))
            ck.add("1.joinhit", "forward matches at quire joins", rd, pub["joins_hit"], jh)
        F, R, D, m = summarize([(t[2], t[3]) for t in within])
        fcases = ";".join(hdr_ref(path, pages[t[0]]["line"], dl) for t in within if t[2])
        rcases = ";".join(hdr_ref(path, pages[t[0]]["line"], dl) for t in within if t[3])
        ck.add("2.F", "F carry-over matches", rd, pub["F"], F, cases=fcases)
        ck.add("2.R", "R swapped matches", rd, pub["R"], R, cases=rcases)
        ck.add("2.D", "D", rd, pub["D"], D, cases=fcases)
        ck.add("2.m", "discordant turns", rd, pub["m"], m,
               cases=";".join(hdr_ref(path, pages[t[0]]["line"], dl) for t in within if t[2] != t[3]))
        need = d_needed(m)
        ck.add("2.need", "D needed at p .05 (exact tail)", rd, pub["need"], need)
        rng = random.Random("1114:p:%s:V%d" % (name, br))
        ps = sampled_p(rng, m, D)
        pe = tail_exact(m, D)
        se, w = mc_band(pub["p"], 10000)
        ck.add("3.p", "p sampled, 10,000 draws, own seed", rd, pub["p"], round(ps, 4), round(pub["p"] - w, 4), round(pub["p"] + w, 4),
               note="exact tail %.4f; band 3 sqrt2 SE: %.4f..%.4f" % (pe, pub["p"] - w * math.sqrt(2), pub["p"] + w * math.sqrt(2)))
        ck.add("3.pe", "p exact binomial tail", rd, pub["p"], round(pe, 4), round(pub["p"] - w, 4), round(pub["p"] + w, 4))
        rows.append([rd, len(pages), len(tr), len(joins), len(within), F, R, D, m, need, ps, pe,
                     sum(t[2] for t in joins), sum(t[3] for t in joins)])
        state[key] = (pages, tr, path)
    write_csv(os.path.join(out, "scores%s.csv" % tag),
              ["reading", "pages", "transitions", "joins", "within", "F", "R", "D", "discordant", "D_needed",
               "p_sampled", "p_exact", "join_F", "join_R"], rows)
    return state


def call(D, m, rng, alpha=0.05, n=10000):
    if D <= 0 or m == 0:
        return 0, 0
    pe = tail_exact(m, D)
    ps = sampled_p(rng, m, D, n)
    return int(ps <= alpha), int(pe <= alpha)

def fr_turns(pages, idx, first=None):
    fi = first or [p["first"] for p in pages]
    out = []
    for i in idx:
        F = match(pages[i]["foot"], fi[i + 1])
        R = match(fi[i], pages[i + 1]["foot"])
        out.append((F, R))
    return out

def within_idx(pages):
    return [i for i in range(len(pages) - 1) if pages[i]["Q"] == pages[i + 1]["Q"]]

def stat_of(pairs):
    F = sum(a for a, b in pairs)
    R = sum(b for a, b in pairs)
    return F, R, F - R, sum(1 for a, b in pairs if a != b)

def gate_plant(pages, name, ck, out_rows, copies=1000):
    idx = within_idx(pages)
    k = round(0.05 * len(idx))
    elig = [i for i in idx if any(len(w) >= 4 for w in pages[i]["foot"]) and pages[i + 1]["first"]]
    rng = random.Random("1114:plant:" + name)
    cs = ce = 0
    for _ in range(copies):
        first = [list(p["first"]) for p in pages]
        for i in rng.sample(elig, k):
            w = rng.choice([w for w in pages[i]["foot"] if len(w) >= 4])
            first[i + 1][rng.randrange(len(first[i + 1]))] = w
        F, R, D, m = stat_of(fr_turns(pages, idx, first))
        a, b = call(D, m, rng)
        cs += a
        ce += b
    out_rows.append([name, "plant", len(idx), 0.05, cs, ce, copies, k, len(elig)])
    return cs, ce

def gate_scramble(pages, name, out_rows, copies=1000):
    idx = within_idx(pages)
    pool = {}
    for j, p in enumerate(pages):
        pool.setdefault((p["I"], p["H"]), []).append(j)
    rng = random.Random("1114:scramble:" + name)
    cache = {}
    def FR(i, q):
        k = (i, q)
        if k not in cache:
            cache[k] = (match(pages[i]["foot"], pages[q]["first"]), match(pages[i]["first"], pages[q]["foot"]))
        return cache[k]
    cs = ce = 0
    for _ in range(copies):
        pr = []
        for i in idx:
            cand = pool[(pages[i + 1]["I"], pages[i + 1]["H"])]
            n_ok = len(cand) - (i in cand) - ((i + 1) in cand)
            if n_ok <= 0:
                pr.append((0, 0))
                continue
            while True:
                q = cand[rng.randrange(len(cand))]
                if q != i and q != i + 1:
                    break
            pr.append(FR(i, q))
        F, R, D, m = stat_of(pr)
        a, b = call(D, m, rng)
        cs += a
        ce += b
    out_rows.append([name, "scramble", len(idx), 0.05, cs, ce, copies, "", ""])
    return cs, ce

def reversal(pages):
    rev = pages[::-1]
    a = stat_of(fr_turns(pages, within_idx(pages)))
    b = stat_of(fr_turns(rev, within_idx(rev)))
    return a, b, (b[0] == a[1] and b[1] == a[0] and b[2] == -a[2])

def cut(words, per=200):
    n = len(words) // per
    return [dict(first=words[i * per:i * per + 3], foot=words[(i + 1) * per - 3:(i + 1) * per]) for i in range(n)]

def seq_turns(seqs):
    pr = []
    for pg in seqs:
        for i in range(len(pg) - 1):
            pr.append((match(pg[i]["foot"], pg[i + 1]["first"]), match(pg[i]["first"], pg[i + 1]["foot"])))
    return pr

def latin_books(dl, o):
    txt = open(os.path.join(dl, "bible", "Latin.xml"), encoding="utf-8").read()
    res = {}
    order = []
    for sid, body in re.findall(r"<seg id='([^']*)' type='verse'>(.*?)</seg>", txt, re.S):
        bk = sid.split(".")[1]
        import html
        b = html.unescape(body).lower()
        if o["latin_norm"]:
            b = unicodedata.normalize("NFKD", b)
            b = "".join(c for c in b if not unicodedata.combining(c))
        if bk not in res:
            res[bk] = []
            order.append(bk)
        res[bk].extend(re.findall(r"[a-z]+", b))
    return order, res

def offset_pairs(pages, drop_empty=0):
    pr = []
    for p in pages:
        L = p["lines"]
        if drop_empty:
            L = [l for l in L if l["words"]]
        para, pid, first = [], 0, True
        for l in L:
            if first or l["start"]:
                pid += 1
            first = False
            para.append(pid)
            if l["end"]:
                first = True
        for j in range(len(L) - 2):
            a, b = L[j]["words"], L[j + 2]["words"]
            if para[j] == para[j + 2] and len(a) >= 3 and len(b) >= 3:
                pr.append((match(a[-3:], b[:3]), match(a[:3], b[-3:])))
    return pr

def offset_pairs_marker(pages):
    pr = []
    for p in pages:
        L = p["seq"]
        for i in range(len(L) - 2):
            x, y, z = L[i], L[i + 1], L[i + 2]
            if not (x[0].startswith("P") and y[0].startswith("P") and z[0].startswith("P")):
                continue
            if y[2] in ("@", "*") or z[2] in ("@", "*"):
                continue
            if len(x[1]) < 3 or len(z[1]) < 3:
                continue
            pr.append((match(x[1][-3:], z[1][:3]), match(x[1][:3], z[1][-3:])))
    return pr

def run_rest(dl, out, o, ck, phases):
    data = {}
    for name, fn in READINGS:
        pages, ga, gp, path = load(dl, fn, o)
        data[name] = (pages, path)
    if "gates" in phases:
        rows = []
        for name, _ in READINGS:
            pages, path = data[name]
            pub = PUB[(name, 0)]
            cs, ce = gate_plant(pages, name, ck, rows)
            se = math.sqrt(pub["plant"] / 1000 * (1 - pub["plant"] / 1000) / 1000) * 1000
            ck.add("4.plant", "5% plant called at .05 of 1,000 (sampled p)", name, pub["plant"], cs,
                   {"ZL3b": 990, "IT2a": 947}[name], {"ZL3b": 1000, "IT2a": 981}[name],
                   note="exact-tail calls %d; 3 sqrt2 SE band %d..%d; bar 800" % (ce, math.ceil(pub["plant"] - 3 * se * math.sqrt(2)), int(pub["plant"] + 3 * se * math.sqrt(2))))
            ck.add("4.plantbar", "plant bar", name, 800, cs, 800, 1000)
            ss, se_ = gate_scramble(pages, name, rows)
            ck.add("5.scr", "scramble called at .05 (bar at most 70)", name, pub["scr"], ss, 0, 70,
                   note="published %d; exact-tail calls %d" % (pub["scr"], se_))
            a, b, okr = reversal(pages)
            ck.add("6.rev", "reversal flips D exactly", name, 1, int(okr), note="forward %s reversed %s" % (a, b))
        write_csv(os.path.join(out, "gates.csv"), ["reading", "gate", "turns", "alpha", "calls_sampled", "calls_exact", "copies", "planted", "eligible"], rows)
    if "controls" in phases:
        rows = []
        order, res = latin_books(dl, o)
        def ctl(label, pr, rng_label):
            F, R, D, m = stat_of(pr)
            rng = random.Random("1114:ctl:" + rng_label)
            ps = sampled_p(rng, m, D)
            pe = tail_exact(m, D)
            rows.append([label, len(pr), F, R, D, m, ps, pe])
            return F, R, D, m, ps, pe
        lat, npg = [], 0
        for b in order:
            pg = cut(res[b])
            lat.append(pg)
            npg += len(pg)
            if o["latin_stop"] and npg >= o["latin_stop"]:
                break
        lat = [pg for pg in lat if len(pg) > 1]
        sel = sorted(res)
        r = ctl("latin-all-books", seq_turns(lat), "latin-all")
        ck.add("7.latin_n", "Latin turns (all books, 200-word pages)", "Latin", 477, len(seq_turns(lat)))
        ck.add("7.latin", "Latin not called (D<=0 or p>.05)", "Latin", 1, int(not (r[2] > 0 and r[4] <= 0.05)), note="D %d p %.4f exact %.4f" % (r[2], r[4], r[5]))
        import glob
        tz = []
        for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t795", "texts", "seed*.txt.gz"))):
            w = gzip.open(f, "rt", encoding="utf-8").read().split()
            tz.append(cut(w))
        tp = seq_turns(tz)
        r = ctl("timm-t795-20", tp, "timm")
        ck.add("7.timm_n", "Timm turns", "Timm", 2692, len(tp))
        ck.add("7.timm", "Timm D>0 and p<=.05 (published D +295)", "Timm", 295, r[2], note="p %.4f exact %.4f F %d R %d" % (r[4], r[5], r[0], r[1]))
        write_csv(os.path.join(out, "controls.csv"), ["control", "pairs", "F", "R", "D", "discordant", "p_sampled", "p_exact"], rows)
    if "beside" in phases:
        rows = []
        for name, _ in READINGS:
            pages, path = data[name]
            idx = within_idx(pages)
            joins = [i for i in range(len(pages) - 1) if pages[i]["Q"] != pages[i + 1]["Q"]]
            jp = fr_turns(pages, joins)
            Fj, Rj = sum(a for a, b in jp), sum(b for a, b in jp)
            pubj = {"ZL3b": (0, 1), "IT2a": (0, 0)}[name]
            ck.add("8.joinF", "quire joins F", name, pubj[0], Fj)
            ck.add("8.joinR", "quire joins R", name, pubj[1], Rj)
            pr = offset_pairs_marker(pages) if o["offset"] == "marker" else offset_pairs(pages)
            F, R, D, m = stat_of(pr)
            rng = random.Random("1114:offset:" + name)
            ps = sampled_p(rng, m, D)
            pubo = {"ZL3b": (3423, 563, 557, 6, .43), "IT2a": (3425, 575, 571, 4, .46)}[name]
            oc = "dl/ivtff/ZL3b-n.txt (9 pairs more in the reviewed count; loci not identified, see README)" if name == "ZL3b" else ""
            ck.add("8.off_n", "within-page offset pairs", name, pubo[0], len(pr), cases=oc)
            ck.add("8.off_D", "within-page offset D", name, pubo[3], D, cases=oc, note="F %d R %d" % (F, R))
            ck.add("8.off_p", "within-page offset p", name, pubo[4], round(ps, 4), round(pubo[4] - .0155, 4), round(pubo[4] + .0155, 4), cases=oc, note="exact %.4f" % tail_exact(m, D))
            for lang in ("A", "B"):
                sub = [i for i in idx if pages[i]["L"] == lang]
                F, R, D, m = stat_of(fr_turns(pages, sub))
                rows.append([name, lang, len(sub), F, R, D, m])
        write_csv(os.path.join(out, "language_split.csv"), ["reading", "language_of_p", "turns", "F", "R", "D", "discordant"], rows)
        d = {(r[0], r[1]): r for r in rows}
        ck.add("8.langA", "ZL3b language A D", "ZL3b", 7, d[("ZL3b", "A")][5])
        ck.add("8.langB_m", "ZL3b language B discordant", "ZL3b", 12, d[("ZL3b", "B")][6])
        ck.add("8.langB_D", "ZL3b language B D", "ZL3b", 0, d[("ZL3b", "B")][5])
        ck.add("8.langB_IT", "IT2a language B D", "IT2a", -3, d[("IT2a", "B")][5])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--phase", default="scores")
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    set_priority()
    o = dict(OPT)
    for kv in a.set:
        k, v = kv.split("=", 1)
        o[k] = int(v) if isinstance(OPT[k], int) else v
    os.makedirs(a.out, exist_ok=True)
    ck = Checks()
    phases = a.phase.split(",")
    if "scores" in phases:
        run_scores(a.dl, a.out, o, ck)
    if set(phases) & {"gates", "controls", "beside"}:
        run_rest(a.dl, a.out, o, ck, phases)
    ck.write(os.path.join(a.out, "checks.csv"))
    for r in ck.rows:
        print(",".join(str(x) for x in r[:7]) + (("  [%d cases]" % (r[7].count(";") + 1)) if r[7] else ""))

if __name__ == "__main__":
    main()
