"""T476: do the key-like pages list the order he steps through? Plan: results/t476/plan.md.
Usage: python3 -I -B t476_key_order.py REPO BIBLES WORK DL OUT   (run from REPO, under nice)
Stages: controls first (written to OUT/controls.json), then the Voynich only if the positive control passes."""
import json, math, random, re, sys, time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from song_check import TOK  # noqa: E402

ZL = Path(sys.argv[4]) / "ivtff" / "ZL3b-n.txt"
OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
NPERM, NSHUF, NALT = 1000, 200, 200
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def clean(t):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    return re.sub(r"\{([^}]*)\}", r"\1", t)


def read_zl():
    """pages: {page: {lang, lines: [[first-glyph of each word]], loci: {n: (type, text)}}}"""
    pages, cur = {}, None
    for raw in open(ZL, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s+<!(.*)>", raw)
        if h:
            v = dict(re.findall(r"\$(\w)=([^\s>]+)", h[2]))
            cur = pages.setdefault(h[1], {"lang": v.get("L"), "lines": [], "loci": {}})
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or m[1] not in pages: continue
        pg = pages[m[1]]
        pg["loci"][int(m[2])] = (m[4], m[5])
        if m[4].startswith("P"):
            ws = [w for w in clean(m[5]).replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
            if ws: pg["lines"].append([TOK.match(w)[0] for w in ws])
    return pages


def entries_of(text):
    return [e for e in clean(text).replace(",", ".").split(".") if e]


def dedupe(seq):
    out = []
    for e in seq:
        if e not in out: out.append(e)
    return out


def build_orders(pages):
    o = {}
    o["f57v ring"] = dedupe(entries_of(pages["f57v"]["loci"][3][1])[:17])
    o["f49v column"] = dedupe([entries_of(t)[0] for n, (ty, t) in sorted(pages["f49v"]["loci"].items()) if ty == "L0"])
    o["f66r column"] = dedupe([entries_of(t)[0] for n, (ty, t) in sorted(pages["f66r"]["loci"].items()) if ty == "L0" and 16 <= n <= 49])
    o["f76r column"] = dedupe([entries_of(t)[0] for n, (ty, t) in sorted(pages["f76r"]["loci"].items()) if ty == "L0"])
    return o


KEYPAGE = {"f57v ring": "f57v", "f49v column": "f49v", "f66r column": "f66r", "f76r column": "f76r"}


def glyph_map(entries, merge_fp=False):
    g2i = {e: i for i, e in enumerate(entries) if GLYPH.fullmatch(e)}
    if merge_fp and "f" in g2i: g2i["p"] = g2i["f"]
    return g2i


def eval_lines(pages, lang, drop_pages, cross=False):
    out = []
    for p, d in pages.items():
        if d["lang"] != lang or p in drop_pages: continue
        out.extend([[w for ln in d["lines"] for w in ln]] if cross else d["lines"])
    return out


def cells_of(lines, g2i):
    c = Counter(); npairs = 0
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            npairs += 1
            if a in g2i and b in g2i: c[g2i[a], g2i[b]] += 1
    return c, npairs


def ent(hist):
    n = sum(hist.values())
    return -sum(v / n * math.log2(v / n) for v in hist.values()) if n else float("nan")


def H_of(cells, rank, L, linear):
    h = Counter()
    for (i, j), n in cells.items():
        d = rank[j] - rank[i]
        h[d if linear else d % L] += n
    return ent(h)


def test(cells, L, key_rank, nperm, seed, linear=False):
    rnd = random.Random(seed); hk = H_of(cells, key_rank, L, linear)
    base = list(range(L)); null = []
    for _ in range(nperm):
        rnd.shuffle(base); null.append(H_of(cells, base, L, linear))
    mu = sum(null) / nperm; sd = (sum((x - mu) ** 2 for x in null) / nperm) ** .5
    le = sum(x <= hk + 1e-12 for x in null)
    return {"H": hk, "null_mean": mu, "null_sd": sd, "z": (hk - mu) / sd if sd else 0.0,
            "p": (1 + le) / (nperm + 1), "null_min": min(null), "pairs": sum(cells.values())}


def shuffle_pages(pages, lang, drop, rnd):
    out = []
    for p, d in pages.items():
        if d["lang"] != lang or p in drop: continue
        flat = [w for ln in d["lines"] for w in ln]; rnd.shuffle(flat); i = 0
        for ln in d["lines"]:
            out.append(flat[i:i + len(ln)]); i += len(ln)
    return out


def planted(lines, g2i, L, marginal, pstar, q, rnd):
    """Streams with the real line shape; next word's entry = current + 1 or 2 places on pstar with prob q."""
    inv = {pstar[i]: i for i in range(L)}
    ent_glyph = {i: g for g, i in g2i.items()}
    syms, wts = zip(*marginal.items())
    out = []
    for ln in lines:
        s, prev = [], None
        for _ in ln:
            if prev is not None and prev != "x" and rnd.random() < q:
                tgt = inv[(pstar[prev] + rnd.choice((1, 2))) % L]
                cur = tgt if tgt in ent_glyph else "x"
            else:
                cur = rnd.choices(syms, wts)[0]
            s.append(cur); prev = cur
        out.append([ent_glyph[c] if c != "x" and c in ent_glyph else "other" for c in s])
    return out


def marginal_of(lines, g2i):
    c = Counter()
    for ln in lines:
        for w in ln: c[g2i.get(w, "x")] += 1
    return c


def controls(pages, orders, log):
    res = {"plant": {}, "wrong_order": {}, "iid": {}}
    for oname, ents in orders.items():
        g2i = glyph_map(ents); L = len(ents)
        for lang in "AB":
            lines = eval_lines(pages, lang, {KEYPAGE[oname]})
            marg = marginal_of(lines, g2i)
            real_cells, _ = cells_of(lines, g2i)
            idr = list(range(L))
            for q in (0.2, 0.4, 0.8):
                reps = 20; ps, wrong = [], []
                for r in range(reps):
                    rnd = random.Random(7600 + 97 * r + int(q * 10))
                    pstar = list(range(L)); rnd.shuffle(pstar)
                    # gen stream over entry indices; convert to glyph strings
                    ent_glyph = {i: g for g, i in g2i.items()}
                    pl = planted(lines, g2i, L, marg, pstar, q, rnd)
                    cells, _ = cells_of(pl, g2i)
                    t = test(cells, L, pstar, NPERM, 76000 + r)
                    ps.append(t["p"])
                    wrong.append(test(cells, L, idr, 200, 77000 + r)["p"])
                res["plant"][f"{oname}|{lang}|q={q}"] = {"p_list": ps, "found_p<.001": sum(p < .001 for p in ps), "reps": reps}
                res["wrong_order"][f"{oname}|{lang}|q={q}"] = {"share_p<.05": sum(p < .05 for p in wrong) / reps}
                log(f"control plant {oname} {lang} q={q}: found {sum(p < .001 for p in ps)}/{reps}; key order p<.05 {sum(p < .05 for p in wrong)}/{reps}")
            ps = []
            for r in range(100):
                rnd = random.Random(7800 + r)
                syms, wts = zip(*marg.items()); n_tot = sum(len(ln) for ln in lines)
                flat = rnd.choices(syms, wts, k=n_tot); i = 0; iid = []
                for ln in lines:
                    iid.append(flat[i:i + len(ln)]); i += len(ln)
                ent_glyph = {i: g for g, i in g2i.items()}
                iid = [[ent_glyph.get(c, "other") for c in ln] for ln in iid]
                cells, _ = cells_of(iid, g2i)
                ps.append(test(cells, L, idr, 200, 78000 + r)["p"])
            res["iid"][f"{oname}|{lang}"] = {"share_p<.05": sum(p < .05 for p in ps) / 100, "reps": 100}
            log(f"control iid {oname} {lang}: share p<.05 = {sum(p < .05 for p in ps) / 100:.2f}")
    return res


def main():
    t0 = time.time()
    logf = open(OUT / "run.log", "a")
    def log(*a):
        s = f"[{time.time() - t0:6.0f}s] " + " ".join(map(str, a)); print(s, flush=True); logf.write(s + "\n"); logf.flush()
    pages = read_zl(); orders = build_orders(pages)
    (OUT / "orders.json").write_text(json.dumps(orders, indent=1, ensure_ascii=False))
    for k, v in orders.items(): log("order", k, len(v), v)
    nlines = {l: sum(len(d["lines"]) for d in pages.values() if d["lang"] == l) for l in "AB"}
    log("lines", nlines, "pages", {l: sum(d["lang"] == l and bool(d["lines"]) for d in pages.values()) for l in "AB"})

    c = controls(pages, orders, log)
    (OUT / "controls.json").write_text(json.dumps(c, indent=1))
    ok_orders = [o for o in orders if all(c["plant"][f"{o}|{l}|q=0.8"]["found_p<.001"] >= 19 for l in "AB")]
    ok = bool(ok_orders); iid_ok = None
    log("POSITIVE CONTROL per order:", {o: o in ok_orders for o in orders})
    for k, v in c["iid"].items(): log("iid share p<.05", k, v["share_p<.05"])
    if not ok:
        (OUT / "t476.json").write_text(json.dumps({"verdict": "control-failed", "controls": "controls.json"}, indent=1))
        log("control failed for every order; Voynich not scored"); return
    for o in orders:
        if o in ok_orders: continue
        L = len(orders[o]); g2i = glyph_map(orders[o])
        log("UNSCORED (control failed):", o, "L =", L, "equivalent orders under rotation+reflection =", 2 * L,
            "of", math.factorial(L), "->", round(2 * L / math.factorial(L), 5), "of random draws tie the key")

    R = {"primary": {}, "alt": {}, "explore": {}}
    for oname, ents in orders.items():
        if oname not in ok_orders: continue
        L = len(ents); drop = {KEYPAGE[oname]}; g2i = glyph_map(ents); idr = list(range(L))
        for lang in "AB":
            lines = eval_lines(pages, lang, drop)
            cells, npairs = cells_of(lines, g2i)
            t = test(cells, L, idr, NPERM, 476)
            t["all_pairs"] = npairs; t["coverage"] = t["pairs"] / npairs
            R["primary"][f"{oname}|{lang}"] = t
            log("PRIMARY", oname, lang, {k: round(v, 4) if isinstance(v, float) else v for k, v in t.items()})
            # alternative: shuffled pages
            rnd = random.Random(4760 + ord(lang)); zs = []
            for s in range(NSHUF):
                sl = shuffle_pages(pages, lang, drop, rnd)
                sc_, _ = cells_of(sl, g2i)
                zs.append(test(sc_, L, idr, NALT, 47600 + s)["z"])
            real_z = test(cells, L, idr, NALT, 47599)["z"]
            R["alt"][f"{oname}|{lang}"] = {"real_z": real_z, "shuf_z_min": min(zs), "shuf_z_mean": sum(zs) / len(zs),
                                           "shuf_z_sd": (sum((x - sum(zs) / len(zs)) ** 2 for x in zs) / len(zs)) ** .5,
                                           "p_below_shuffles": (1 + sum(z <= real_z for z in zs)) / (len(zs) + 1)}
            log("ALT", oname, lang, R["alt"][f"{oname}|{lang}"])
            ex = {}
            lines_in = eval_lines(pages, lang, set())
            ci, _ = cells_of(lines_in, g2i); ex["key_page_included"] = test(ci, L, idr, NPERM, 477)
            lin = test(cells, L, idr, NPERM, 478, linear=True); ex["linear"] = lin
            cr, _ = cells_of(eval_lines(pages, lang, drop, cross=True), g2i); ex["cross_line"] = test(cr, L, idr, NPERM, 479)
            if oname == "f57v ring":
                gm = glyph_map(ents, True); cm, _ = cells_of(lines, gm); ex["fp_merged"] = test(cm, L, idr, NPERM, 480)
            R["explore"][f"{oname}|{lang}"] = ex
            log("EXPLORE", oname, lang, {k: (round(v["p"], 4), round(v["z"], 2)) for k, v in ex.items() if isinstance(v, dict)})
    passed = [k for k, v in R["primary"].items() if v["p"] < .001]
    log("PASS<.001:", passed)
    for k in passed:
        oname, lang = k.split("|"); ents = orders[oname]; L = len(ents)
        cells, _ = cells_of(eval_lines(pages, lang, {KEYPAGE[oname]}), glyph_map(ents))
        R["primary"][k]["p_10000"] = test(cells, L, list(range(L)), 10000, 4760)["p"]
        log("10000-perm", k, R["primary"][k]["p_10000"])
    (OUT / "t476.json").write_text(json.dumps({"primary": R["primary"], "alt": R["alt"], "explore": R["explore"],
                                               "controls_ok_orders": ok_orders}, indent=1))
    log("done")

if __name__ == "__main__":
    main()
