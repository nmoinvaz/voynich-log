"""T1453: rebuild T413d under the reviewed conventions (own code) and compare. Usage: t1453_check.py DL OUTDIR"""
import csv, html, json, math, random, re, sys, unicodedata
from statistics import mean, pstdev

UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS, PF = 5000, {"p", "f", "cph", "cfh"}
OWN_SEED, PLANT_SEEDS = 1453, 200

# Logged values: results/t413d/t413d.md, rows as (pages, [m: head, later, body, D, null, p_up, p_lo])
LOGGED = """latin_A 82 .034 .031 .033 .003 .000 .1982 .8020 5.259 5.116 5.282 .204 -.001 .0524 .9478
latin_B 72 .030 .036 .035 -.003 -.000 .8314 .1688 5.184 5.327 5.341 -.061 -.003 .6981 .3021
planted_A 82 .036 .031 .033 .005 .000 .1100 .8902 6.560 5.116 5.282 1.504 .002 .0002 1.0000
planted_B 72 .033 .036 .035 -.001 -.000 .5915 .4087 6.613 5.327 5.341 1.368 -.002 .0002 1.0000
zl_A 82 .064 .044 .003 .022 -.000 .0002 1.0000 4.430 4.473 4.187 .033 -.001 .3601 .6401
zl_B 72 .058 .042 .003 .012 .000 .0036 .9966 4.993 5.002 4.597 .125 .001 .0596 .9406
it_A 83 .064 .044 .003 .021 .000 .0002 1.0000 4.495 4.466 4.235 .097 .000 .1718 .8284
it_B 73 .061 .041 .003 .014 -.000 .0010 .9992 5.007 5.037 4.661 .098 .001 .1082 .8920"""
FIELDS = ["head", "later", "body", "D", "null", "p_up", "p_lo"]


def lines(path):
    """(layout, page, words as unit lists, starts, ends, first word dropped)"""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        start, end = "<%>" in t or m[2] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        parts = [x for x in t.split(".") if x]
        words = [UNIT.findall(x) for x in parts if re.fullmatch(r"[a-z]+", x)]
        if words and lang.get(m[1]):
            out.append((lang[m[1]], m[1], words, start, end, not re.fullmatch(r"[a-z]+", parts[0])))
    return out


def pages(L, lang):
    paras, cur = [], []
    for l in L:
        if l[0] != lang:
            continue
        if cur and (l[3] or cur[-1][1] != l[1]):
            paras.append(cur)
            cur = []
        cur.append(l)
        if l[4]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    by_page = {}
    for p in paras:
        by_page.setdefault(p[0][1], []).append(p)
    out = []
    for name in sorted(by_page):
        ps = by_page[name]
        kept = [p for p in ps if len(p) >= 2]
        if len(kept) >= 2 and len(ps[0]) >= 2:
            out.append(([p[0][2] for p in kept], [l[2] for p in ps for l in p[1:]]))
    return out


def value(words, m):
    units = [u for w in words for u in w]
    return sum(u in PF for u in units) / len(units) if m == 0 else len(units) / len(words)


def stats(sel, m, rng):
    values = [[value(h, m) for h in heads] for heads, _ in sel]
    d_of = lambda picks: sum(v[k] - (sum(v) - v[k]) / (len(v) - 1) for v, k in zip(values, picks)) / len(values)
    obs = d_of([0] * len(values))
    null = [d_of([rng.randrange(len(v)) for v in values]) for _ in range(DRAWS)]
    body = [value(l, m) for _, b in sel for l in b]
    return {"head": mean(v[0] for v in values), "later": mean(x for v in values for x in v[1:]),
            "body": mean(body), "D": obs, "null": mean(null), "null_sd": pstdev(null),
            "p_up": (1 + sum(x >= obs for x in null)) / (DRAWS + 1),
            "p_lo": (1 + sum(x <= obs for x in null)) / (DRAWS + 1)}


def latin(path):
    raw = open(path, encoding="utf-8").read()
    out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            t = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c) for c in t)
            t = "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")
            if t:
                out.append(t)
    return out


def plant(L, longs, rng):
    out, seen = [], set()
    for l in L:
        if l[1] not in seen:
            seen.add(l[1])
            l = l[:2] + ([rng.choice(longs) if rng.random() < .25 else w for w in l[2]],) + l[3:]
        out.append(l)
    return out


def main(dl, outdir):
    lat = latin(f"{dl}/bible/Latin.xml")
    longs = sorted({tuple(w) for w in lat if len(w) >= 9})
    zl, it = lines(f"{dl}/ivtff/ZL3b-n.txt"), lines(f"{dl}/ivtff/IT2a-n.txt")
    words = iter(lat)
    poured = [l[:2] + ([tuple(next(words)) for _ in l[2]],) + l[3:] for l in zl]
    texts = {"latin": poured, "planted": plant(poured, longs, random.Random(OWN_SEED)), "zl": zl, "it": it}
    own = {}
    rng = random.Random(OWN_SEED)
    for name, L in texts.items():
        for lang in "AB":
            sel = pages(L, lang)
            own[f"{name}_{lang}"] = {"pages": len(sel), "m1": stats(sel, 0, rng), "m2": stats(sel, 1, rng)}

    # spread of the planted rows over planting seeds
    spread = {}
    for seed in range(PLANT_SEEDS):
        L = plant(poured, longs, random.Random(10000 + seed))
        for lang in "AB":
            sel = pages(L, lang)
            for m in (0, 1):
                values = [[value(h, m) for h in heads] for heads, _ in sel]
                obs = mean(v[0] - mean(v[1:]) for v in values)
                null_rng = random.Random(20000 + seed)
                hits = sum(mean(v[k] - (sum(v) - v[k]) / (len(v) - 1) for v, k in
                                zip(values, [null_rng.randrange(len(v)) for v in values])) >= obs for _ in range(400))
                s = spread.setdefault((f"planted_{lang}", f"m{m + 1}"), {"head": [], "D": [], "p_up": []})
                s["head"].append(mean(v[0] for v in values))
                s["D"].append(obs)
                p = (1 + hits) / 401
                s["p_up"].append(p)
                s.setdefault("p_lo", []).append(1 - p)
    spread = {k: {f: pstdev(v) for f, v in s.items()} for k, s in spread.items()}

    rows = []

    def add(name, logged, got, tol, deciding):
        ok = abs(float(logged) - got) <= tol + 1e-9 if tol is not None else str(logged) == str(got)
        rows.append([name, logged, f"{got:.5f}" if isinstance(got, float) else got,
                     "exact" if tol is None else f"{tol:.5f}", "yes" if deciding else "no", "yes" if ok else "no"])

    def exact(name, logged, got, deciding=True):
        digits = len(logged.split(".")[1])
        text = f"{got:.{digits}f}"
        rows.append([name, logged, f"{got:.5f}", "last digit", "yes" if deciding else "no",
                     "yes" if float(text) == float(logged) else "no"])

    def half(logged):
        return .5 * 10 ** -len(logged.split(".")[1])

    def p_tol(logged, got, extra=0.0):
        floor = 1 / (DRAWS + 1)
        if any(p <= floor + 5e-5 or p >= 1 - 5e-5 for p in (float(logged), got)):
            hits = round(float(logged) * (DRAWS + 1) - 1) + round(got * (DRAWS + 1) - 1)
            pbar = (hits + 1) / (2 * DRAWS + 2)
        else:
            pbar = got
        se2 = pbar * (1 - pbar) / DRAWS + extra ** 2
        return 4 * math.sqrt(2 * se2) + half(logged)

    for line in LOGGED.splitlines():
        key, n, *v = line.split()
        o = own[key]
        add(f"{key} pages", int(n), o["pages"], None, True)
        for i, m in enumerate(("m1", "m2")):
            for f, logged in zip(FIELDS, v[i * 7:i * 7 + 7]):
                got, name = o[m][f], f"{key} {m} {f}"
                planted = key.startswith("planted")
                if f == "null":
                    add(name, logged, got, 4 * math.sqrt(2 * o[m]["null_sd"] ** 2 / DRAWS) + half(logged), True)
                elif f.startswith("p_"):
                    extra = spread[(key, m)][f] if planted else 0.0
                    add(name, logged, got, p_tol(logged, got, extra), True)
                elif planted and f in ("head", "D"):
                    add(name, logged, got, 4 * math.sqrt(2) * spread[(key, m)][f] + half(logged), True)
                else:
                    exact(name, logged, got)

    ctl = all(own[f"latin_{l}"][m]["p_up"] > .05 for l in "AB" for m in ("m1", "m2")) and \
        all(own[f"planted_{l}"]["m2"]["p_up"] <= .005 for l in "AB")
    add("controls", "pass", "pass" if ctl else "FAIL", None, True)
    for lang in "AB":
        ps = [[own[f"{t}_{lang}"][m]["p_up"] for t in ("zl", "it")] for m in ("m1", "m2")]
        call = "control-failed" if not ctl else "supported" if any(max(p) <= .005 for p in ps) else \
            "refuted" if all(x > .05 for p in ps for x in p) else "undecided"
        add(f"call {lang}", "supported", call, None, True)

    z, i = ({l: own[f"{t}_{l}"]["m1"] for l in "AB"} for t in ("zl", "it"))
    for name, logged, got in [("A head", ".064", z["A"]["head"]), ("A later", ".044", z["A"]["later"]),
                              ("A body", ".003", z["A"]["body"]), ("B head low", ".058", z["B"]["head"]),
                              ("B head high", ".061", i["B"]["head"]), ("B later low", ".041", i["B"]["later"]),
                              ("B later high", ".042", z["B"]["later"]), ("B body", ".003", z["B"]["body"])]:
        exact(f"F440 {name}", logged, got)
    ratios = [own[f"{t}_{l}"]["m1"]["head"] / own[f"{t}_{l}"]["m1"]["later"] for t in ("zl", "it") for l in "AB"]
    exact("F440 ratio low", "1.4", min(ratios))
    exact("F440 ratio high", "1.5", max(ratios))
    for name, logged, got in [("A p ZL", ".0002", z["A"]["p_up"]), ("A p IT2a", ".0002", i["A"]["p_up"]),
                              ("B p ZL", ".0036", z["B"]["p_up"]), ("B p IT2a", ".0010", i["B"]["p_up"])]:
        add(f"F440 {name}", logged, got, p_tol(logged, got), True)
    m2p = [own[f"{t}_{l}"]["m2"]["p_up"] for t in ("zl", "it") for l in "AB"]
    add("F440 word length p low", ".06", min(m2p), p_tol(".06", min(m2p)), True)
    add("F440 word length p high", ".36", max(m2p), p_tol(".36", max(m2p)), True)
    lp = min(own[f"latin_{l}"]["m2"]["p_up"] for l in "AB")
    add("F440 Latin word length p", ".052", lp, p_tol(".052", lp), True)
    pp = max(own[f"planted_{l}"]["m2"]["p_up"] for l in "AB")
    add("F440 planted p", ".0002", pp, p_tol(".0002", pp), True)

    # F440's numbers from the exploratory follow-up
    rest = {}
    for t, L in (("zl", zl), ("it", it)):
        for l in "AB":
            sel = pages(L, l)
            rest[t, l] = (mean(value(h[0][1:], 0) for h, _ in sel if h[0][1:]),
                          mean(value(x[1:], 0) for h, _ in sel for x in h[1:] if x[1:]),
                          mean(h[0][0][0] in PF for h, _ in sel), mean(x[0][0] in PF for h, _ in sel for x in h[1:]))
    exact("F440 rest of line A head", ".060", rest["zl", "A"][0], False)
    exact("F440 rest of line A later", ".037", rest["zl", "A"][1], False)
    exact("F440 rest of line B head low", ".052", rest["zl", "B"][0], False)
    exact("F440 rest of line B head high", ".054", rest["it", "B"][0], False)
    exact("F440 rest of line B later ZL", ".034", rest["zl", "B"][1], False)
    exact("F440 rest of line B later IT2a", ".034", rest["it", "B"][1], False)
    heads = [l for l in zl if l[3]]
    add("F440 ZL heads", 709, len(heads), None, False)
    add("F440 ZL heads that lost their first word", 28, sum(l[5] for l in heads), None, False)

    with open(f"{outdir}/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T413", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)
    json.dump({"own": own, "planting_sd": {" ".join(k): v for k, v in spread.items()}, "open_with_pf":
               {f"{t}_{l}": rest[t, l][2:] for t, l in rest}}, open(f"{outdir}/recount.json", "w"), indent=1, sort_keys=True)
    bad = [r for r in rows if r[5] == "no"]
    print(f"rows {len(rows)}, deciding {sum(r[4] == 'yes' for r in rows)}, failing {len(bad)}")
    for r in bad:
        print(",".join(map(str, r)))


main(*sys.argv[1:])
