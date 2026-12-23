"""T1390 recount of T162 (glyph-matched test of the detachable line-first glyph).
Usage: t1390_recount.py DL OUT.json [key=value ...]   (standard library only)"""
import json, random, re, sys
from collections import Counter
from math import log, exp, sqrt

OPT = dict(braces="K", pstart="blind", unread="keep", markers="any", tilde="break", emptyline="keep",
           vlang="lang", units="lig", floor=20, draws=2000, small=200, nsets=20, seed=1390, unit="word")
REVIEWED = dict(pstart="reviewed", unread="shift", markers="reviewed", tilde="join", emptyline="skip")
GL = ("cth", "ckh", "cph", "cfh", "ch", "sh")

def glyphs(w, lig=True):
    if not lig: return list(w)
    out, i = [], 0
    while i < len(w):
        for g in GL:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out

def load(path, o):
    lang, loci = {}, []
    page_first = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=(\w)", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([^\s>]*?)P(\w?)>\s*(.*)", raw)
        if not m: continue
        if o["markers"] == "reviewed" and m[3] not in ("", "@", "+", "*", "=", "~", "&"): continue
        t = m[5].rstrip("\n")
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = t.replace("<->", ".")
        if o["tilde"] == "break": t = t.replace("<~>", ".")
        start, end = "<%>" in t, "<$>" in t
        t = re.sub(r"<[^>]*>", "", t)
        if o["braces"] == "K": t = re.sub(r"\{([^}]*)\}", r"\1", t)
        else: t = re.sub(r"\{[^}]*\}", "", t)
        t = t.replace(",", ".")
        toks = [x for x in t.split(".") if x != ""]
        if o["unread"] == "shift": toks = [x for x in toks if re.fullmatch(r"[a-z]+", x)]
        loci.append(dict(page=m[1], n=int(m[2]), mark=m[3], toks=toks, start=start, end=end))
    return lang, loci

def build(path, o):
    lang, loci = load(path, o)
    pages = {}
    for L in loci: pages.setdefault(L["page"], []).append(L)
    data = {"A": dict(first=[], mid=[]), "B": dict(first=[], mid=[])}
    for pg, ls in pages.items():
        lg = lang.get(pg)
        if lg not in data: continue
        inpar, seen = False, False
        for L in ls:
            toks = L["toks"]
            if o["pstart"] == "reviewed":
                if o["emptyline"] == "skip" and not any(re.fullmatch(r"[a-z]+", x) for x in toks): continue
                first_line = L["start"] or L["mark"] == "@" or not seen
                seen = True
            else:
                first_line = L["start"] or (not inpar)
                inpar = not L["end"]
            for j, x in enumerate(toks):
                if not re.fullmatch(r"[a-z]+", x): continue
                if j == 0:
                    if not first_line: data[lg]["first"].append(x)
                else: data[lg]["mid"].append(x)
    return data

def mh(tabs):
    num = den = 0.0
    for a, b, c, d in tabs:
        n = a + b + c + d
        num += a * d / n; den += b * c / n
    return num / den

def run(path, o):
    data = build(path, o)
    out = {}
    allmid = set(w for l in data for w in data[l]["mid"])
    for lg in "AB":
        D = data[lg]
        voc = set(D["mid"]) if o["vlang"] == "lang" else allmid
        strata = {}
        for kind in ("first", "mid"):
            for w in D[kind]:
                g = glyphs(w, o["units"] == "lig")
                if len(g) < 2: continue
                rest = "".join(g[1:])
                strata.setdefault(g[0], dict(first=[0, 0], mid=[0, 0]))[kind][0 if rest in voc else 1] += 1
        cnt = Counter(D["mid"]); ordinary = sum(cnt[w] > 1 for w in D["mid"]) / len(D["mid"])
        kept = {g: s for g, s in strata.items() if sum(s["first"]) >= o["floor"] and sum(s["mid"]) >= o["floor"]}
        tabs = [(s["first"][0], s["first"][1], s["mid"][0], s["mid"][1]) for g, s in sorted(kept.items())]
        orr = mh(tabs)
        tot_f = sum(map(sum, (s["first"] for s in strata.values()))); tot_m = sum(map(sum, (s["mid"] for s in strata.values())))
        # RBG closed interval
        P = Q = R = S = PS_QR = 0.0
        for a, b, c, d in tabs:
            n = a + b + c + d; r = a * d / n; s = b * c / n; p = (a + d) / n; q = (b + c) / n
            R += r; S += s; P += p * r; Q += q * s; PS_QR += p * s + q * r
        var = P / (2 * R * R) + PS_QR / (2 * R * S) + Q / (2 * S * S)
        rbg = (exp(log(orr) - 1.96 * sqrt(var)), exp(log(orr) + 1.96 * sqrt(var)))
        # bootstrap
        def boot(rng, n):
            res = []
            for _ in range(n):
                tb = []
                for a, b, c, d in tabs:
                    nf, nm = a + b, c + d
                    a2 = sum(rng.random() < a / nf for _ in range(nf)) if o["unit"] == "word" else a
                    c2 = sum(rng.random() < c / nm for _ in range(nm)) if o["unit"] == "word" else c
                    tb.append((a2, nf - a2, c2, nm - c2))
                try: res.append(mh(tb))
                except ZeroDivisionError: pass
            res.sort()
            return res[int(0.025 * len(res))], res[int(0.975 * len(res)) - 1]
        lo = hi = None; sets = []
        if o["draws"]:
            lo, hi = boot(random.Random(o["seed"]), o["draws"])
            sets = [boot(random.Random(o["seed"] + 1 + k), o["small"]) for k in range(o["nsets"])]
        def sd(v):
            m = sum(v) / len(v); return sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
        out[lg] = dict(ordinary=ordinary, or_=orr, strata=len(kept), glyphs=sorted(kept), tables={g: [*kept[g]["first"], *kept[g]["mid"]] for g in sorted(kept)},
                       all_strata={g: [*strata[g]["first"], *strata[g]["mid"]] for g in sorted(strata)},
                       first_words=len(D["first"]), mid_words=len(D["mid"]), vocab=len(voc),
                       tot_first=tot_f, tot_mid=tot_m, boot=[lo, hi], boot_sd200=[sd([s[0] for s in sets]), sd([s[1] for s in sets])] if sets else None,
                       rbg=list(rbg))
    return out

if __name__ == "__main__":
    dl, outp = sys.argv[1], sys.argv[2]
    o = dict(OPT)
    if "rev=1" in sys.argv[3:]: o.update(REVIEWED)
    for kv in sys.argv[3:]:
        if kv == "rev=1": continue
        k, v = kv.split("="); o[k] = int(v) if v.isdigit() else v
    res = run(dl + "/ivtff/ZL3b-n.txt", o)
    json.dump(dict(options=o, result=res), open(outp, "w"), indent=1, sort_keys=True)
    for lg in "AB":
        r = res[lg]
        print(lg, "OR %.10f" % r["or_"], "strata", r["strata"], "".join(" " + g for g in r["glyphs"]), "first", r["first_words"], "mid", r["mid_words"])
