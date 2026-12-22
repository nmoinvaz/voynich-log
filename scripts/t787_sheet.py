"""T787 sheet size: do the four pages of one sheet match in P-line count? Plan: results/t787/plan.md.
Usage: t787_sheet.py IVTFF_DIR OUTDIR PHASE    PHASE: selftest | gate | score
gate writes counts.json and gate_BASE_CELL.json; it never computes the observed S.
score refuses unless plan.sha256 matches plan.md and every gate file exists."""
import collections, hashlib, json, random, re, statistics, sys
from pathlib import Path

SEED, NRUN, W, NEED = 787, 20, .25, 16
EXPECT = (26, 104, 1808)
CELLS = {"pooled": lambda s: True, "A": lambda s: s["L"] == "A", "B": lambda s: s["L"] == "B"}
LEAF, CROSS = ((0, 1), (2, 3)), ((0, 2), (0, 3), (1, 2), (1, 3))


def load(path):
    pages, hdr = collections.OrderedDict(), {}
    for ln in open(path):
        m = re.match(r"<(f[0-9a-z]+)>\s+<!(.*)>", ln)
        if m:
            cur = m.group(1); pages[cur] = 0
            hdr[cur] = dict(kv.split("=", 1) for kv in m.group(2).split() if "=" in kv)
            continue
        m = re.match(r"<(f[0-9a-z]+)\.(\d+),[@+*=&-](P\w?)>", ln)
        if m and m.group(1) in pages: pages[m.group(1)] += 1
    return pages, hdr


def sheets(pages, hdr):
    order = list(pages); g = collections.defaultdict(dict)
    for p, n in pages.items():
        h = hdr[p]
        if h.get("$Q") in (None, "T") or "$B" not in h or h.get("$L") not in ("A", "B") or h.get("$H") not in list("12345") or n < 1: continue
        half = 0 if h.get("$F", "?") in "abcdef" else 1 if h.get("$F", "?") in "uvwxyz" else None
        if half is not None: g[(h["$Q"], h["$B"])][(half, p[-1])] = p
    out = []
    for (q, b), d in g.items():
        if set(d) != {(0, "r"), (0, "v"), (1, "r"), (1, "v")}: continue
        ps = [d[(0, "r")], d[(0, "v")], d[(1, "r")], d[(1, "v")]]
        if len({hdr[p]["$L"] for p in ps}) != 1: continue
        if order.index(ps[2]) - order.index(ps[1]) == 1: continue
        h = hdr[ps[0]]
        out.append(dict(id=(q, b), pages=ps, sizes=[pages[p] for p in ps], L=h["$L"], H=h["$H"], I=h.get("$I"), pos=min(int(b), 3)))
    return out


def key(sh, mode):
    return (sh["id"][0], sh["H"], sh["L"], sh["I"]) if mode == 1 else (sh["L"], sh["pos"])


def pairsum(v, prs): return sum(abs(v[i] - v[j]) for i, j in prs)
def stats(shs, sizes):
    v = [sizes[s["id"]] for s in shs]
    return sum(pairsum(x, LEAF + CROSS) for x in v), sum(pairsum(x, LEAF) for x in v), sum(pairsum(x, CROSS) for x in v)


def base(shs, mode, rng):
    pool = collections.defaultdict(list)
    for s in shs: pool[key(s, mode)] += s["sizes"]
    for k in sorted(pool): rng.shuffle(pool[k])
    it = {k: iter(v) for k, v in pool.items()}
    return {s["id"]: [next(it[key(s, mode)]) for _ in s["sizes"]] for s in shs}


def plant(sizes, w):
    out = {}
    for k, v in sizes.items():
        m = sum(v) / len(v); out[k] = [round(x + w * (m - x)) for x in v]
    return out


def pct5(v):
    s = sorted(v); x = .05 * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def counts(shs):
    out = {}
    for cell, sel in CELLS.items():
        c = [s for s in shs if sel(s)]
        d = dict(sheets=len(c), pages=4 * len(c), lines=sum(sum(s["sizes"]) for s in c), positions=dict(collections.Counter(s["pos"] for s in c)))
        for mode in (1, 2):
            g = collections.Counter(key(s, mode) for s in c)
            d[f"base{mode}_pools"] = len(g); d[f"base{mode}_sheets_alone"] = sum(1 for s in c if g[key(s, mode)] == 1)
        out[cell] = d
    return out


def gate(shs, mode, sel):
    c = [s for s in shs if sel(s)]; rng = random.Random(SEED)
    neg = [stats(c, base(c, mode, rng)) for _ in range(NRUN)]
    bar = pct5([x[0] for x in neg])
    pl = [stats(c, plant(base(c, mode, rng), W))[0] for _ in range(NRUN)]
    det = sum(v < bar for v in pl)
    return dict(sheets=len(c), bar=bar, neg=[x[0] for x in neg], bar_leaf=pct5([x[1] for x in neg]), neg_leaf=[x[1] for x in neg],
                bar_cross=pct5([x[2] for x in neg]), neg_cross=[x[2] for x in neg], planted=pl, detected=det, gate=det >= NEED)


def need_gate(out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"{b}/{c}" for b in (1, 2) for c in CELLS if not (out / f"gate_{b}_{c}.json").exists()]
    if miss: raise SystemExit(f"gate files missing: {miss}")


def score(shs, out):
    res = {}
    sizes = {s["id"]: s["sizes"] for s in shs}
    for c, sel in CELLS.items():
        cell = [s for s in shs if sel(s)]; S, Sl, Sc = stats(cell, sizes)
        res[c] = dict(sheets=len(cell), S=S, S_leaf=Sl, S_cross=Sc)
        for b in (1, 2):
            g = json.loads((out / f"gate_{b}_{c}.json").read_text())
            res[c][f"base{b}"] = dict(bar=g["bar"], null_mean=statistics.mean(g["neg"]), gate=g["gate"], detected=g["detected"], below=S < g["bar"],
                                      bar_leaf=g["bar_leaf"], null_mean_leaf=statistics.mean(g["neg_leaf"]), leaf_below=Sl < g["bar_leaf"],
                                      bar_cross=g["bar_cross"], null_mean_cross=statistics.mean(g["neg_cross"]), cross_below=Sc < g["bar_cross"])
    return res, call(res)


def call(res):
    p = res["pooled"]
    if not p["base1"]["gate"]: return "untestable"
    if not p["base1"]["below"]: return "absent"
    if p["base2"]["gate"] and p["base2"]["below"]: return "sheet"
    return "sheet or position"


def selftest():
    def mk(i, q, b, L, sizes, H="1", I="H"): return dict(id=(q, b), pages=[f"{i}{x}" for x in "abcd"], sizes=sizes, L=L, H=H, I=I, pos=min(int(b), 3))
    import tempfile
    def page(n, side, q, b, f, L="A", H="1", lines=3):
        t = f"<f{n}{side}>  <! $Q={q} $P=A $F={f} $B={b} $I=H $L={L} $H={H}>\n"
        return t + "".join(f"<f{n}{side}.{i},@P0>  <%>a.b<$>\n" for i in range(1, lines + 1)) + f"<f{n}{side}.9,@Lz>  c\n"
    txt = ""
    for n, b, f in ((1, 1, "a"), (2, 2, "b"), (3, 3, "c"), (4, 4, "d"), (5, 4, "w"), (6, 3, "x"), (7, 2, "y"), (8, 1, "z")):
        for side in "rv": txt += page(n, side, "A", b, f, lines=n)
    for n, b, f in ((9, 1, "a"), (10, 1, "z")):
        for side in "rv": txt += page(n, side, "T", b, f)
    with tempfile.TemporaryDirectory() as d:
        fn = Path(d) / "toy.txt"; fn.write_text(txt); pg, hd = load(fn); got = sheets(pg, hd)
    assert pg["f3r"] == 3 and pg["f3v"] == 3, "only P loci are counted"
    assert [(s["id"], s["pos"], s["sizes"]) for s in got] == [(("A", "1"), 1, [1, 1, 8, 8]), (("A", "2"), 2, [2, 2, 7, 7]), (("A", "3"), 3, [3, 3, 6, 6])], got
    shs = [mk(0, "A", "1", "A", [5, 5, 5, 5]), mk(1, "A", "2", "A", [10, 12, 9, 11]), mk(2, "B", "1", "A", [7, 7, 8, 8]),
           mk(3, "B", "4", "B", [20, 3, 15, 9]), mk(4, "C", "2", "B", [4, 4, 4, 4], I="T")]
    assert [s["pos"] for s in shs] == [1, 2, 1, 3, 2]
    assert key(shs[0], 1) == ("A", "1", "A", "H") and key(shs[0], 2) == ("A", 1) and key(shs[2], 2) == ("A", 1) and key(shs[1], 2) == ("A", 2)
    assert len({key(s, 1) for s in shs}) == 4 and len({key(s, 2) for s in shs}) == 4
    for mode in (1, 2):
        for seed in range(30):
            b = base(shs, mode, random.Random(seed))
            assert [len(b[s["id"]]) for s in shs] == [4] * 5
            held, drawn = collections.defaultdict(list), collections.defaultdict(list)
            for s in shs: held[key(s, mode)] += s["sizes"]; drawn[key(s, mode)] += b[s["id"]]
            assert all(sorted(held[g]) == sorted(drawn[g]) for g in held), "sizes stay in their pool"
    sz = {s["id"]: s["sizes"] for s in shs}
    assert stats(shs[:1], sz) == (0, 0, 0)
    assert stats(shs[2:3], sz) == (4, 0, 4), stats(shs[2:3], sz)
    assert stats(shs[1:2], sz) == (10, 4, 6), stats(shs[1:2], sz)
    assert plant({"a": [0, 10, 0, 10]}, .25) == {"a": [1, 9, 1, 9]} and plant({"a": [3, 8]}, 0) == {"a": [3, 8]} and plant({"a": [3, 8]}, 1) == {"a": [6, 6]}
    assert pct5(list(range(21))) == 1
    c = counts(shs); assert c["pooled"]["sheets"] == 5 and c["A"]["sheets"] == 3 and c["B"]["lines"] == 20 + 3 + 15 + 9 + 16
    assert c["pooled"]["base2_pools"] == 4 and c["pooled"]["base2_sheets_alone"] == 3 and c["pooled"]["base1_sheets_alone"] == 3
    ok = {c: dict(base1=dict(gate=True, below=True), base2=dict(gate=True, below=True)) for c in CELLS}
    def ch(**kw):
        r = json.loads(json.dumps(ok))
        for path, v in kw.items(): b, f = path.split("_"); r["pooled"][b][f] = v
        return r
    assert call(ok) == "sheet"
    assert call(ch(base1_gate=False)) == "untestable" and call(ch(base1_gate=False, base1_below=False)) == "untestable"
    assert call(ch(base1_below=False)) == "absent" and call(ch(base1_below=False, base2_below=False)) == "absent"
    assert call(ch(base2_below=False)) == "sheet or position" and call(ch(base2_gate=False)) == "sheet or position"
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[3] == "selftest": selftest(); raise SystemExit
    ivtff, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    pages, hdr = load(ivtff / "ZL3b-n.txt"); shs = sheets(pages, hdr)
    if phase == "gate":
        cn = counts(shs); (out / "counts.json").write_text(json.dumps(cn, indent=1)); print(json.dumps(cn))
        got = (cn["pooled"]["sheets"], cn["pooled"]["pages"], cn["pooled"]["lines"])
        if got != EXPECT: raise SystemExit(f"counts {got} differ from the issue's {EXPECT}")
        for b in (2, 1):
            for c, sel in CELLS.items():
                g = gate(shs, b, sel); (out / f"gate_{b}_{c}.json").write_text(json.dumps(g, indent=1))
                print("base", b, c, "sheets", g["sheets"], "bar", round(g["bar"], 2), "detected", g["detected"], "gate", g["gate"], flush=True)
    elif phase == "score":
        need_gate(out); res, cl = score(shs, out)
        (out / "score.json").write_text(json.dumps(dict(cells=res, call=cl), indent=1)); print(cl, json.dumps(res))
