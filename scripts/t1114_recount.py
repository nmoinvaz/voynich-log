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
    page_filter="all", # all or rv (only f<n>r/v)
    skip_empty_last=1, # last paragraph line must hold a word
    min_len=4,
    strict=0,          # 1: split on . and , only, keep whole [a-z]+ tokens, tags removed without a gap
    text_any=0,        # 1: a page has text when any locus type holds a word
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
                           L=attrs.get("L"), I=attrs.get("I"), lines=[], labels=[], nany=0)
                pages.append(cur)
                continue
            m = LOC.match(line)
            if not m or cur is None:
                continue
            typ = m.group(3).lstrip("@+*=&~-")[:1]
            body = m.group(4)
            nc = re.sub(r"<![^>]*>", "", body)
            groups_all += len(GRP.findall(nc))
            cur["nany"] += len(clean_words(body, o))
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
            ck.add("0.groups", "[a:b] groups (all loci)", rd, pub["groups"], ga, note="paragraph and label loci only: %d" % gp)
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
    ck.write(os.path.join(a.out, "checks_%s.csv" % a.phase.replace(",", "_")))
    for r in ck.rows:
        print(",".join(str(x) for x in r[:7]) + (("  [%d cases]" % (r[7].count(";") + 1)) if r[7] else ""))

if __name__ == "__main__":
    main()
