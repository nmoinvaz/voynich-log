"""T574: do the key-like lists order the step from a word's last glyph to the next word's first glyph?
Plan: results/t574/plan.md.
Usage: python3 -I -B t574_junction_order.py REPO BIBLES WORK DL OUT STAGE   (run from REPO, under nice)
STAGE: controls | score | score_all (ungated, exploratory). Controls are written first; score reads them and skips lists whose controls failed."""
import ctypes, json, math, random, subprocess, sys, time
from array import array
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t476_key_order as T  # noqa: E402
from song_check import TOK  # noqa: E402

OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
STAGE = sys.argv[6] if len(sys.argv) > 6 else "controls"
NPERM, NIID_PERM, NFILES, NIID, NORD = 2000, 500, 20, 200, 2000
LISTS = list(T.KEYPAGE)
LONG = ["f57v ring", "f49v column", "f66r column"]
LANGS = "AB"
SO = OUT / "t574_shuf.so"


def lib():
    if not SO.exists():
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(SO), str(HERE / "t574_shuf.c"), "-lm"], check=True)
    L = ctypes.CDLL(str(SO))
    L.shuffle_cells.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int,
                                ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.c_void_p]
    L.entropies.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    return L


def addr(a): return a.buffer_info()[0]


class Whole:
    @staticmethod
    def match(w): return (w,)


def load_pages():
    """T476's loader, run with whole words instead of first glyphs."""
    keep, T.TOK = T.TOK, Whole
    try: return T.read_zl()
    finally: T.TOK = keep


def last_glyph(w): return TOK.findall(w)[-1]


class File:
    """Words of one language as (first, last) codes; code L means off the list. Lines of < 2 words are dropped."""
    def __init__(self, F, La, off): self.F, self.La, self.off = F, La, off


def encode(lines, g2i, L):
    F, La, off = array("i"), array("i"), array("i", [0])
    for ln in lines:
        if len(ln) < 2: continue
        for w in ln:
            F.append(g2i.get(TOK.match(w)[0], L)); La.append(g2i.get(last_glyph(w), L))
        off.append(len(F))
    return File(F, La, off)


def cells_run(lb, f, L, nperm, seed, shuffle):
    out = array("i", bytes(4 * nperm * L * L))
    lb.shuffle_cells(len(f.F), addr(f.F), addr(f.La), len(f.off) - 1, addr(f.off), L, nperm, seed, int(shuffle), addr(out))
    return out


def dmat(ranks, L, linear=False):
    """ranks: list of rank vectors (entry -> position). Returns flat bin array and bin count."""
    D = array("i")
    for r in ranks:
        for i in range(L):
            for j in range(L):
                D.append((r[j] - r[i]) + (L - 1) if linear else (r[j] - r[i]) % L)
    return D, (2 * L - 1 if linear else L)


def entropies(lb, cells, N, L, ranks, linear=False):
    D, nb = dmat(ranks, L, linear)
    out = array("d", bytes(8 * N * len(ranks)))
    lb.entropies(addr(cells), N, L, addr(D), len(ranks), nb, addr(out))
    return [list(out[o * N:(o + 1) * N]) for o in range(len(ranks))]


def pval(h, null): return (1 + sum(x <= h + 1e-12 for x in null)) / (len(null) + 1)


def test(lb, f, L, nperm, seed, key=None, linear=False):
    key = key or list(range(L))
    real = cells_run(lb, f, L, 1, 0, False)
    null = cells_run(lb, f, L, nperm, seed, True)
    hk = entropies(lb, real, 1, L, [key], linear)[0][0]
    hn = entropies(lb, null, nperm, L, [key], linear)[0]
    mu = sum(hn) / nperm; sd = (sum((x - mu) ** 2 for x in hn) / nperm) ** .5
    return {"H": hk, "null_mean": mu, "null_sd": sd, "z": (hk - mu) / sd if sd else 0.0, "p": pval(hk, hn),
            "pairs": sum(real)}, real, null


class Unit:
    def __init__(self, oname, lang, pages=None, orders=None):
        pages = pages or load_pages(); orders = orders or T.build_orders(pages)
        self.oname, self.lang = oname, lang
        self.ents = orders[oname]; self.L = len(self.ents); self.g2i = T.glyph_map(self.ents)
        self.valid = set(self.g2i.values())
        self.lines = T.eval_lines(pages, lang, {T.KEYPAGE[oname]})
        self.f = encode(self.lines, self.g2i, self.L)
        self.pool = list(zip(self.f.F, self.f.La))
        self.by_first = {}
        for a, b in self.pool: self.by_first.setdefault(a, []).append(b)

    def file_like(self, F, La): return File(F, La, self.f.off)

    def iid(self, rnd):
        w = rnd.choices(self.pool, k=len(self.f.F))
        return self.file_like(array("i", [a for a, _ in w]), array("i", [b for _, b in w]))

    def planted(self, rnd, q, rank):
        L = self.L; inv = {rank[i]: i for i in range(L)}; F, La = array("i"), array("i")
        off = self.f.off
        for li in range(len(off) - 1):
            prev = L
            for _ in range(off[li], off[li + 1]):
                t = inv[(rank[prev] + rnd.choice((1, 2))) % L] if prev < L and rnd.random() < q else None
                if t is not None and t in self.valid and t in self.by_first:
                    a, b = t, rnd.choice(self.by_first[t])
                else:
                    a, b = rnd.choice(self.pool)
                F.append(a); La.append(b); prev = b
        return self.file_like(F, La)


def seed_of(*a): return int.from_bytes(__import__("hashlib").sha256(repr(a).encode()).digest()[:6], "big")


def controls_unit(args):
    oname, lang = args
    lb = lib(); u = Unit(oname, lang); L = u.L; key = list(range(L)); res = {"plant": {}, "wrong": {}, "iid": {}}
    t0 = time.time()
    for q in (0.2, 0.4, 0.8):
        ps = []
        for r in range(NFILES):
            rnd = random.Random(seed_of("plant", oname, lang, q, r))
            ps.append(test(lb, u.planted(rnd, q, key), L, NPERM, seed_of("pn", oname, lang, q, r))[0]["p"])
        res["plant"][str(q)] = {"p": ps, "found": sum(p < .001 for p in ps)}
    ps = []
    for r in range(NFILES):
        rnd = random.Random(seed_of("wrong", oname, lang, r)); pstar = list(range(L)); rnd.shuffle(pstar)
        ps.append(test(lb, u.planted(rnd, .4, pstar), L, NPERM, seed_of("wn", oname, lang, r))[0]["p"])
    res["wrong"] = {"p": ps, "share_p<.001": sum(p < .001 for p in ps) / NFILES, "share_p<.05": sum(p < .05 for p in ps) / NFILES}
    ps = []
    for r in range(NIID):
        rnd = random.Random(seed_of("iid", oname, lang, r))
        ps.append(test(lb, u.iid(rnd), L, NIID_PERM, seed_of("in", oname, lang, r))[0]["p"])
    res["iid"] = {"share_p<.05": sum(p < .05 for p in ps) / NIID, "n_p<.05": sum(p < .05 for p in ps), "files": NIID}
    res["secs"] = time.time() - t0
    return oname, lang, res


def iid_more(args):
    oname, lang = args
    lb = lib(); u = Unit(oname, lang); ps = []
    for r in range(1000):
        rnd = random.Random(seed_of("iid2", oname, lang, r))
        ps.append(test(lb, u.iid(rnd), u.L, NIID_PERM, seed_of("in2", oname, lang, r))[0]["p"])
    return oname, lang, {"share_p<.05": sum(p < .05 for p in ps) / 1000, "files": 1000}


def score_unit(args):
    oname, lang = args
    lb = lib(); pages = load_pages(); orders = T.build_orders(pages); u = Unit(oname, lang, pages, orders)
    L = u.L; key = list(range(L)); R = {}
    allp = sum(max(len(ln) - 1, 0) for ln in T.eval_lines(pages, lang, {T.KEYPAGE[oname]}))
    t, real, null = test(lb, u.f, L, NPERM, seed_of("score", oname, lang))
    R["primary"] = t; R["primary"]["all_inline_pairs"] = allp; R["primary"]["coverage"] = t["pairs"] / allp
    # order check on the real text: key vs random orders of the same entries
    rnd = random.Random(seed_of("ord", oname, lang))
    if L <= 7:
        import itertools
        ranks = [list(r) for r in itertools.permutations(range(L))]
    else:
        ranks = []
        for _ in range(NORD):
            r = list(range(L)); rnd.shuffle(r); ranks.append(r)
    hr = [h[0] for h in entropies(lb, real, 1, L, ranks)]
    hk = t["H"]
    R["order"] = {"orders": len(ranks), "p_order": (1 + sum(h <= hk + 1e-12 for h in hr)) / (len(ranks) + 1) if L > 7 else sum(h <= hk + 1e-12 for h in hr) / len(ranks),
                  "tied_with_key": sum(abs(h - hk) < 1e-12 for h in hr), "min_H": min(hr), "mean_H": sum(hr) / len(hr)}
    # share of random orders that also pass the within-line rule
    sub = ranks[:200] if L > 7 else ranks
    hn = entropies(lb, null, NPERM, L, sub)
    pr = [pval(h, n) for h, n in zip([x[0] for x in entropies(lb, real, 1, L, sub)], hn)]
    R["order"]["rule_pass_share_p<.001"] = sum(p < .001 for p in pr) / len(pr)
    R["order"]["rule_pass_share_p<.05"] = sum(p < .05 for p in pr) / len(pr)
    R["order"]["rule_orders"] = len(pr)
    # exploratory
    ex = {}
    ui = Unit.__new__(Unit); ui.__dict__.update(u.__dict__)
    ui.lines = T.eval_lines(pages, lang, set()); ui.f = encode(ui.lines, u.g2i, L)
    ex["key_page_included"] = test(lb, ui.f, L, NPERM, seed_of("ex1", oname, lang))[0]
    ex["linear"] = test(lb, u.f, L, NPERM, seed_of("ex2", oname, lang), linear=True)[0]
    if oname == "f57v ring":
        gm = T.glyph_map(u.ents, True); ex["fp_merged"] = test(lb, encode(u.lines, gm, L), L, NPERM, seed_of("ex3", lang))[0]
    R["explore"] = ex
    return oname, lang, R


def main():
    t0 = time.time()
    logf = open(OUT / "run.log", "a")
    def log(*a):
        s = f"[{time.time() - t0:6.0f}s] " + " ".join(map(str, a)); print(s, flush=True); logf.write(s + "\n"); logf.flush()
    lib()
    pages = load_pages(); orders = T.build_orders(pages)
    ref = json.loads((HERE.parent / "results/t476/orders.json").read_text())
    assert orders == ref, "orders differ from T476"
    (OUT / "orders.json").write_text(json.dumps(orders, indent=1, ensure_ascii=False))
    units = [(o, l) for o in LISTS for l in LANGS]
    if STAGE == "controls":
        with Pool(4) as p: rs = p.map(controls_unit, units, chunksize=1)
        C = {}
        for o, l, r in rs:
            C[f"{o}|{l}"] = r
            log("control", o, l, "plant found at q .2/.4/.8:", [r["plant"][q]["found"] for q in ("0.2", "0.4", "0.8")],
                "| wrong-order share p<.001:", r["wrong"]["share_p<.001"], "| iid share p<.05:", r["iid"]["share_p<.05"], f"({r['secs']:.0f}s)")
        gate = {}
        for o in LISTS:
            ok = True
            for l in LANGS:
                r = C[f"{o}|{l}"]
                good = r["plant"]["0.4"]["found"] >= 18 and .03 <= r["iid"]["share_p<.05"] <= .08
                log("gate", o, l, "plant>=18:", r["plant"]["0.4"]["found"] >= 18, "iid in 3-8%:", .03 <= r["iid"]["share_p<.05"] <= .08)
                ok &= good
            gate[o] = ok
        log("CONTROL PASS per list:", gate)
        (OUT / "controls.json").write_text(json.dumps({"units": C, "pass": gate}, indent=1))
        return
    if STAGE == "iid_more":
        with Pool(4) as p: rs = p.map(iid_more, [("f49v column", "B"), ("f76r column", "B"), ("f49v column", "A"), ("f76r column", "A")], chunksize=1)
        for o, l, r in rs: log("iid_more (exploratory, 1000 new files)", o, l, r)
        (OUT / "iid_more.json").write_text(json.dumps({f"{o}|{l}": r for o, l, r in rs}, indent=1)); return
    ctl = json.loads((OUT / "controls.json").read_text())
    tag = "_all" if STAGE == "score_all" else ""
    lists = LISTS if tag else [o for o in LISTS if ctl["pass"][o]]
    log(STAGE, "lists scored:", lists, "| unscored:", [o for o in LISTS if o not in lists])
    if not lists:
        (OUT / f"t574{tag}.json").write_text(json.dumps({"verdict": "control-failed"}, indent=1)); return
    with Pool(4) as p: rs = p.map(score_unit, [(o, l) for o in lists for l in LANGS], chunksize=1)
    R = {f"{o}|{l}": r for o, l, r in rs}
    for k, r in R.items():
        log("PRIMARY", k, {a: round(b, 4) if isinstance(b, float) else b for a, b in r["primary"].items()})
        log("ORDER", k, r["order"])
        log("EXPLORE", k, {a: (round(b["p"], 4), round(b["z"], 2)) for a, b in r["explore"].items()})
    long_ok = [o for o in LONG if o in lists]
    rule = {o: all(R[f"{o}|{l}"]["primary"]["p"] < .001 for l in LANGS) for o in long_ok}
    spec = {o: all(R[f"{o}|{l}"]["order"]["p_order"] < .001 for l in LANGS) for o in long_ok}
    allp = [R[f"{o}|{l}"]["primary"]["p"] for o in long_ok for l in LANGS]
    if any(rule.values()): verdict = "favored (rule met)" if any(rule[o] and spec[o] for o in long_ok) else "undecided (rule met, junction without order)"
    elif allp and all(p > .05 for p in allp): verdict = "refuted"
    else: verdict = "undecided"
    log("RULE per long list:", rule, "ORDER CHECK:", spec, "VERDICT:", verdict)
    (OUT / f"t574{tag}.json").write_text(json.dumps({"units": R, "rule": rule, "order_check": spec, "verdict": verdict,
                                              "long_lists_scored": long_ok}, indent=1))
    log("done")


if __name__ == "__main__":
    main()
