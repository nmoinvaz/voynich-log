"""T974: does the Voynich rank-frequency curve bend as natural ones do? Plan: results/t974/plan.md.
Usage: t974_zipfshape.py REPO DL OUTDIR MEDDL STEP [arg]
STEP: natural i | dry i | gates i | merge | det DIR NAME.. | score | beside
C = slope of log frequency on log rank over ranks 11 to 300 minus the slope over ranks 1 to 10 (head flatter than body: C < 0).
natural, dry and gates use natural text and plants built on natural text only and never compute C on a manuscript cell.
score refuses unless plan.sha256 matches plan.md and the natural, gate and determinism files exist."""
import csv, hashlib, os, random, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t942_medieval as M

SEED = 974
READINGS = ("IT2a", "ZL3b")
HEAD, BODY, TOP = (1, 10), (11, 300), 300
BOOT, COPIES = 1000, 1000
G_LOWO, G_PLANT_CALL, G_PLANT_NL = 2, 900, 100
FLAT_B, FLAT_G, STEEP_B = 1.0, .25, -1.0
G_FLAT_CALL = 827
TOK = re.compile(r"ch|sh|[a-z]")




def prand(label): return random.Random(f"{SEED}:{os.environ.get('T974_TAG', '')}{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    lang, pages = {}, {"A": {}, "B": {}}
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        pages[lang[m[1]]].setdefault(m[1], []).extend(x for x in t.split(".") if re.fullmatch(r"[a-z]+", x))
    return {L: [pages[L][p] for p in sorted(pages[L])] for L in pages}


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def cell_pages(P): return {f"{r}-{L}": [pg for pg in P[r][L] if pg] for r in READINGS for L in ("A", "B")}


def bible_words(dl, name):
    t = (Path(dl) / "bible" / f"{name}.xml").read_text(encoding="utf-8"); t = t[t.find("<text"):] if "<text" in t else t
    return re.findall(r"[^\W\d_]+", re.sub(r"<[^>]+>", " ", t).lower())


def pliny_words(dl):
    t = (Path(dl) / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8"); t = t[t.find("<text"):]
    return re.findall(r"[^\W\d_]+", re.sub(r"<[^>]+>", " ", t).lower())


def natural_texts(dl, med):
    """{name: word list}, sorted by name: 19 Bibles, Pliny, every T652 witness (those under the cell size drop out in stretch)."""
    out = {f"bible:{p.stem}": bible_words(dl, p.stem) for p in sorted((Path(dl) / "bible").glob("*.xml"))}
    out["pliny"] = pliny_words(dl); wit, _ = M.witnesses(Path(med))
    for k in sorted(wit): out[f"med:{k}"] = [w.lower() for b in wit[k] for l in b for w in l[0]]
    return out


def stretch(ws, n): return ws[int(.45 * (len(ws) - n)):int(.45 * (len(ws) - n)) + n] if len(ws) >= n else None


def derive(ws, kind):
    """kind: word (as is), core (first and last glyph stripped, words of 3+ glyphs), glyph (one token per glyph)."""
    if kind == "word": return ws
    if kind == "core": return [w[1:-1] for w in ws if len(w) >= 3]
    return [g for w in ws for g in (TOK.findall(w) if w.isascii() else list(w))]


class Text:
    """Tokens as type ids in order, cut into blocks (pages) for the bootstrap."""
    def __init__(self, blocks):
        flat = [w for b in blocks for w in b]; self.types = {w: i for i, w in enumerate(sorted(set(flat)))}
        self.ids = np.array([self.types[w] for w in flat]); self.n = len(flat); self.V = len(self.types)
        self.bid = np.repeat(np.arange(len(blocks)), [len(b) for b in blocks]); self.nb = len(blocks)

    @staticmethod
    def of(ws, bs): return Text([ws[i:i + bs] for i in range(0, len(ws), bs)])

    def matrix(self, ids=None):
        M_ = np.zeros((self.nb, self.V), np.float64); np.add.at(M_, (self.bid, self.ids if ids is None else ids), 1); return M_


def slope_rows(Y, a, b):
    x = np.log(np.arange(a, b + 1)); xc = x - x.mean(); return (Y[:, a - 1:b] - Y[:, a - 1:b].mean(1, keepdims=True)) @ xc / (xc @ xc)


def curve(counts, head=HEAD, body=BODY):
    k = body[1]; c = np.atleast_2d(counts)
    if c.shape[1] < k: raise SystemExit("fewer types than rank limit")
    top = -np.sort(np.partition(-c, k - 1, axis=1)[:, :k], axis=1); Y = np.log(np.maximum(top, 1))
    return slope_rows(Y, *body) - slope_rows(Y, *head)


def point(t, head=HEAD, body=BODY): return float(curve(np.bincount(t.ids, minlength=t.V)[None, :].astype(float), head, body)[0])


def band(t, rng, head=HEAD, body=BODY, M_=None):
    M_ = t.matrix() if M_ is None else M_; W = rng.multinomial(t.nb, np.full(t.nb, 1 / t.nb), size=BOOT).astype(np.float64)
    c = curve(W @ M_, head, body); return float(np.percentile(c, 2.5)), float(np.percentile(c, 97.5))


def call(c, bl, bh, lo, hi):
    if bh < lo: return "below natural"
    if bl > hi: return "above natural"
    return "natural-like" if lo <= c <= hi else "undecided"


def plant(t, b, rng, g=0.0):
    """Reweight a text of type ids. Type of rank r <= 10 gets count x (r/10)^b; type of rank 11 to 300 gets count x (300/r)^g.
    A thinned head token becomes a token of the same block drawn from ranks above 10. Extra head tokens, and extra body tokens,
    overwrite random tokens of rank above 10 and rank above 300. Length and blocks stay."""
    ids = t.ids.copy(); cnt = np.bincount(ids, minlength=t.V); order = np.lexsort((np.arange(t.V), -cnt)); rank = np.empty(t.V, int); rank[order] = np.arange(1, t.V + 1)
    tr = rank[ids]; body_pos = np.flatnonzero(tr > 10); tail_pos = np.flatnonzero(tr > TOP)
    bb = t.bid[body_pos]; st = np.searchsorted(bb, np.arange(t.nb)); en = np.searchsorted(bb, np.arange(t.nb), side="right")
    free = rng.permutation(body_pos).tolist()
    for r, ty in enumerate(order[:10], 1):
        w = (r / 10) ** b; pos = np.flatnonzero(ids == ty)
        if w < 1:
            drop = pos[rng.random(len(pos)) > w]; blk = t.bid[drop]; ok = en[blk] > st[blk]; drop, blk = drop[ok], blk[ok]
            ids[drop] = ids[body_pos[st[blk] + (rng.random(len(blk)) * (en[blk] - st[blk])).astype(int)]]
        elif w > 1:
            extra = int(len(pos) * (w - 1) + rng.random()); take, free = free[:extra], free[extra:]; ids[take] = ty
    if g:
        ftail = rng.permutation(tail_pos).tolist()
        for r in range(11, TOP):
            extra = int((ids == order[r - 1]).sum() * ((TOP / r) ** g - 1) + rng.random()); take, ftail = ftail[:extra], ftail[extra:]; ids[take] = order[r - 1]
    return ids


def with_ids(t, ids): u = Text.__new__(Text); u.__dict__.update(t.__dict__); u.ids = ids; u.V = int(ids.max()) + 1; return u


def make_texts(P, dl, med, name, kind="word"):
    """Natural stretches cut to the cell's token count (the cell's own count of the same kind), blocks of the cell's mean page size."""
    pages = cell_pages(P)[name]; ntok = sum(len(p) for p in pages); bs = max(1, round(ntok / len(pages)))
    out = {}
    for k, ws in natural_texts(dl, med).items():
        s = stretch(ws, ntok)
        if s is None: continue
        out[k] = Text.of(derive(s, kind), bs)
    return out, ntok, bs


def cell_text(P, name, kind="word"): return Text([derive(p, kind) for p in cell_pages(P)[name]])


def natural_rows(texts, label):
    rows = []
    for k, t in texts.items():
        c = point(t); bl, bh = band(t, nrng(f"{label}:nat:{k}")); rows.append([k, t.n, t.V, f"{c:.5f}", f"{bl:.5f}", f"{bh:.5f}"])
    return rows


def natural_read(out, name):
    rows = list(csv.DictReader(open(out / f"natural_{name}.csv"))); return rows, min(float(r["C"]) for r in rows), max(float(r["C"]) for r in rows)


def cmd_natural(P, out, dl, med, arg):
    name = sorted(cell_pages(P))[int(arg)]; texts, ntok, bs = make_texts(P, dl, med, name)
    rows = [["text", "tokens", "types", "C", "band_lo", "band_hi"]] + natural_rows(texts, name)
    with (out / f"natural_{name}.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    Cs = [float(r[3]) for r in rows[1:]]; print(name, "tokens", ntok, "block", bs, "texts", len(Cs), "natural min / max", round(min(Cs), 4), round(max(Cs), 4))


def lowo_calls(rows, label=None):
    """Call each text's band against the min to max of the other texts' points."""
    out = []
    for i, r in enumerate(rows):
        oth = [float(x["C"]) for j, x in enumerate(rows) if j != i]; lo, hi = min(oth), max(oth)
        out.append(call(float(r["C"]), float(r["band_lo"]), float(r["band_hi"]), lo, hi))
    return out


def gate_rows(P, dl, med, name, copies, cls, out):
    texts, ntok, bs = make_texts(P, dl, med, name); nat, _, _ = natural_read(out, name); keys = list(texts); n = len(keys); k = copies / 1000
    def row(g, c, of, bar, ok): return [name, g, c, of, bar, "pass" if ok else ("FAIL" if cls == "B" else "info-FAIL")]
    rows = []; lc = lowo_calls(nat); no = sum(c in ("below natural", "above natural") for c in lc)
    rows.append(row("natural texts (bootstrapped) called outside their leave-one-text-out range", no, n, G_LOWO, no <= G_LOWO))
    sh = []
    for i, kk in enumerate(keys):
        t = texts[kk]; r = nrng(f"{name}:shuf:{kk}"); u = with_ids(t, r.permutation(t.ids)); sh.append({"C": f"{point(u):.5f}", "band_lo": 0, "band_hi": 0})
        sh[-1]["band_lo"], sh[-1]["band_hi"] = band(u, r)
    sc = lowo_calls(sh); so = sum(c in ("below natural", "above natural") for c in sc)
    rows.append(row("word-shuffled natural copies called outside their leave-one-text-out range", so, n, G_LOWO, so <= G_LOWO))
    info = [[name, "info: natural min / max / tokens / block", f"{min(float(r['C']) for r in nat):.4f}/{max(float(r['C']) for r in nat):.4f}/{ntok}/{bs}", n, "", "info"]]
    cnt = {}
    for kind, b, g, want in (("flatten", FLAT_B, FLAT_G, "below natural"), ("steepen", STEEP_B, 0.0, "above natural")):
        cl, cs = [], []
        for j in range(copies):
            i = j % n; r = nrng(f"{name}:{kind}:{j}"); oth = [float(x["C"]) for q, x in enumerate(nat) if q != i]
            u = with_ids(texts[keys[i]], plant(texts[keys[i]], b, r, g)); c = point(u); bl, bh = band(u, r)
            cl.append(call(c, bl, bh, min(oth), max(oth))); cs.append(c)
        bar = (G_FLAT_CALL if kind == "flatten" else G_PLANT_CALL) * k
        rows.append(row(f"{kind} plant (ranks 1-10 x (r/10)^{b:+g}; ranks 11-300 x (300/r)^{g:g}) called {want}", cl.count(want), copies, round(bar), cl.count(want) >= bar))
        rows.append(row(f"{kind} plant called natural-like", cl.count("natural-like"), copies, round(G_PLANT_NL * k), cl.count("natural-like") <= G_PLANT_NL * k))
        info.append([name, f"info: {kind} plant C mean / min / max", f"{np.mean(cs):.4f}/{min(cs):.4f}/{max(cs):.4f}", copies, "", "info"]); cnt[kind] = (cl.count(want), cl.count("natural-like"))
    print(name, "lowo", no, "shuf", so, cnt, flush=True)
    return rows + info


def cmd_gates(P, out, dl, med, arg, copies=COPIES, quiet=False):
    name = sorted(cell_pages(P))[int(arg)]; rows = gate_rows(P, dl, med, name, copies, name[-1], out)
    if quiet:
        for r in rows: print(",".join(map(str, r)))
        return
    with (out / f"gates_{name}.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)


def merge(out):
    rows = [r for p in sorted(out.glob("gates_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as fh: w = csv.writer(fh); w.writerow(["cell", "gate", "count", "of", "bar", "result"]); w.writerows(rows)
    print(len(rows), "gate rows,", sum(r[-1] == "FAIL" for r in rows), "B FAIL,", sum(r[-1] == "info-FAIL" for r in rows), "A info-FAIL"); [print(r) for r in rows if r[-1] in ("FAIL", "info-FAIL")]


def cmd_det(out, args):
    import filecmp
    rows = [["file", "identical"]] + [[nm, filecmp.cmp(out / nm, Path(args[0]) / nm, shallow=False)] for nm in args[1:]]
    with (out / "determinism.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    for r in rows: print(r)


def score_one(P, dl, med, out, name, kind="word", head=HEAD, body=BODY):
    texts, ntok, bs = make_texts(P, dl, med, name, kind)
    rows = natural_rows_kind(texts, head, body) if (kind, head) != ("word", HEAD) else natural_read(out, name)[0]
    Cs = [float(r["C"] if isinstance(r, dict) else r[3]) for r in rows]; lo, hi = min(Cs), max(Cs)
    t = cell_text(P, name, kind); c = float(curve(np.bincount(t.ids, minlength=t.V)[None, :].astype(float), head, body)[0]); bl, bh = band(t, nrng(f"score:{name}:{kind}:{head}"), head, body)
    return t, c, bl, bh, lo, hi, call(c, bl, bh, lo, hi), len(Cs)


def natural_rows_kind(texts, head, body):
    return [[k, t.n, t.V, f"{point(t, head, body):.5f}"] for k, t in texts.items()]


def cmd_score(P, out, dl, med):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    names = sorted(cell_pages(P))
    for need in ["gates.csv", "determinism.csv"] + [f"natural_{n}.csv" for n in names]:
        if not (out / need).exists(): sys.exit(f"missing {need}")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] == "FAIL"] + [r for r in csv.DictReader(open(out / "determinism.csv")) if r["identical"] != "True"]
    rows, calls = [["cell", "tokens", "types", "C", "band_lo", "band_hi", "natural_min", "natural_max", "natural_texts", "call"]], {}
    for name in names:
        t, c, bl, bh, lo, hi, cl, n = score_one(P, dl, med, out, name); calls[name] = cl
        rows.append([name, t.n, t.V, f"{c:.4f}", f"{bl:.4f}", f"{bh:.4f}", f"{lo:.4f}", f"{hi:.4f}", n, cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "scores.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)
    b = [calls[f"{r}-B"] for r in READINGS]
    v = "supported" if len(set(b)) == 1 and b[0] in ("below natural", "above natural") else ("refuted" if all(c == "natural-like" for c in b) else "undecided")
    if bad: v = f"control-failed (descriptive and outside the verdict: {v})"
    print("verdict", v, b); (out / "verdict.txt").write_text(f"{v}\n{calls}\n")


def cmd_beside(P, out, dl, med):
    rows = [["part", "cell", "C", "band_lo", "band_hi", "natural_min", "natural_max", "texts", "call_vs_this_range"]]
    parts = (("ranks 1 to 5 as head", "word", (1, 5), BODY), ("glyph curve (ranks 6 to 20 minus 1 to 5)", "glyph", (1, 5), (6, 20)), ("types merged to cores", "core", HEAD, BODY))
    for part, kind, head, body in parts:
        for name in sorted(cell_pages(P)):
            t, c, bl, bh, lo, hi, cl, n = score_one(P, dl, med, out, name, kind, head, body)
            rows.append([part, name, f"{c:.4f}", f"{bl:.4f}", f"{bh:.4f}", f"{lo:.4f}", f"{hi:.4f}", n, cl]); print(",".join(map(str, rows[-1])), flush=True)
    with (out / "beside.csv").open("w", newline="") as fh: csv.writer(fh).writerows(rows)


def main():
    repo, dl, out, med, step = sys.argv[1:6]; arg = sys.argv[6] if len(sys.argv) > 6 else None; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "merge": return merge(out)
    if step == "det": return cmd_det(out, sys.argv[6:])
    P = load(repo)
    {"natural": lambda: cmd_natural(P, out, dl, med, arg), "dry": lambda: cmd_gates(P, out, dl, med, arg, int(os.environ.get("T974_COPIES", 200)), True), "gates": lambda: cmd_gates(P, out, dl, med, arg),
     "score": lambda: cmd_score(P, out, dl, med), "beside": lambda: cmd_beside(P, out, dl, med)}[step]()


if __name__ == "__main__": main()
