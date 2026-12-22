"""T859: does word length follow mean context surprisal beyond frequency? Plan: results/t859/plan.md.
Usage: t859_surprisal.py REPO DL OUTDIR STEP [arg]
STEP: reader | nullsd | gates [cell index 0-3] | controls [k/n] | merge | score
reader, nullsd, gates and controls never compute the manuscript rho_c. score refuses unless plan.sha256 matches plan.md,
the gate, control and determinism files exist, and every gate and control passed."""
import csv, gzip, hashlib, html, random, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KEEP = HERE.parent / "results/t859"
SEED = 859
READINGS = ("IT2a", "ZL3b")
MINC = 5
PS, ZPS = .0025, 2.8070337683438042
REFBOUND, REFPLANT = .20, .0
BOOT, GBOOT, DRAWS, NULLD = 10000, 1000, 10000, 20
COPIES, PBAR, FBAR, REFCOPIES, REFNEED, CALCOPIES = 1000, 900, 30, 200, 160, 30
SIZES = {"A": 11200, "B": 23000}
FRACS = (.05, .25, .45, .65, .85)
NAT16 = ["Latin", "German", "Italian", "French", "Spanish", "English", "Portuguese", "Dutch", "Czech", "Polish", "Finnish",
         "Hungarian", "Romanian", "Swedish", "Croatian", "Lithuanian"]
NAT = sorted(NAT16 + ["Afrikaans", "Albanian", "Bulgarian"])
NSTRETCH, NSCR, NREV = 190, 10, 1000
CNEED, CFBAR = 152, 57
TOK = re.compile(r"ch|sh|[a-z]")


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))
def glyphs(w): return len(TOK.findall(w))
def lastg(w): return TOK.findall(w)[-1]
def lastc(w): return w[-1]


def parse(text):
    lang, words, starts = {}, {"A": [], "B": []}, {"A": [], "B": []}
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        words[lang[m[1]]] += ws; starts[lang[m[1]]] += [True] + [False] * (len(ws) - 1) if ws else []
    return {k: (words[k], starts[k]) for k in words}


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def cells(P): return {f"{r}-{L}": P[r][L] for r in READINGS for L in ("A", "B")}


def mid(v):
    u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
    return ((np.cumsum(cnt) - cnt) + (cnt + 1) / 2)[inv]


def unit(v):
    r = mid(v); b = r - r.mean(); nb = np.sqrt(b @ b)
    return b / nb if nb > 0 else np.zeros(len(v))


class Cell:
    """Tokens with their previous-word context; types are words with at least MINC tokens."""
    def __init__(s, words, starts, length, ctx="word", lastfn=None):
        s.N = len(words); V = sorted(set(words)); wi = {w: i for i, w in enumerate(V)}; s.V = len(V)
        s.wid = np.array([wi[w] for w in words]); cnt = np.bincount(s.wid, minlength=s.V)
        if ctx == "word": key = np.array([-1] + list(s.wid[:-1]))
        else:
            L = sorted({lastfn(w) for w in V}); li = {g: i for i, g in enumerate(L)}; lw = np.array([li[lastfn(w)] for w in V])
            key = np.array([-1] + list(lw[s.wid[:-1]]))
        key = np.where(np.array(starts), -1, key); key[0] = -1
        s.qid = np.where(key < 0, key.max() + 1, key).astype(np.int64); s.nq = int(s.qid.max()) + 1
        _, s.pid = np.unique(s.qid * s.V + s.wid, return_inverse=True); s.np_ = int(s.pid.max()) + 1
        ty = sorted((w for w in V if cnt[wi[w]] >= MINC), key=lambda w: (-cnt[wi[w]], w))
        s.types = ty; s.n = len(ty); s.tw = np.array([wi[w] for w in ty]); s.y = np.array([length(w) for w in ty], float)
        tmap = np.full(s.V, -1); tmap[s.tw] = np.arange(s.n); s.tid = tmap[s.wid]; s.keep = s.tid >= 0
        s.U0, s.I0 = s.vals(np.ones(s.N))

    def vals(s, w, U0=None, I0=None):
        cw = np.bincount(s.wid, w, s.V); cp = np.bincount(s.pid, w, s.np_); cq = np.bincount(s.qid, w, s.nq)
        k = s.keep & (w > 0); wk = w[k]; t = s.tid[k]
        sur = -np.log2((cp[s.pid[k]] - wk + cw[s.wid[k]] / s.N) / (cq[s.qid[k]] - wk + 1))
        num = np.bincount(t, wk * sur, s.n); den = np.bincount(t, wk, s.n)
        with np.errstate(invalid="ignore", divide="ignore"):
            I = num / den; ctw = cw[s.tw]; U = -np.log2(ctw / s.N)
        if U0 is not None: I = np.where(den > 0, I, I0); U = np.where(ctw > 0, U, U0)
        return U, I

    def point(s):
        return unit(s.U0), unit(s.I0)

    def bootstrap(s, rng, B=BOOT):
        """Token resample gives each draw's U and I; a type resample then draws the rows. Rows keep their lengths y[idx]."""
        AU, AI, IX = np.empty((B, s.n)), np.empty((B, s.n)), np.empty((B, s.n), np.int32); p = np.full(s.N, 1 / s.N)
        for i in range(0, B, 100):
            M = rng.multinomial(s.N, p, size=min(100, B - i)).astype(float)
            for j in range(len(M)):
                U, I = s.vals(M[j], s.U0, s.I0); ix = rng.integers(0, s.n, s.n); IX[i + j] = ix; AU[i + j] = unit(U[ix]); AI[i + j] = unit(I[ix])
        return AU, AI, IX, np.einsum("ij,ij->i", AU, AI)


def partial(b, au, ai):
    r = ai @ au; c = au @ b; a = ai @ b
    d = np.sqrt((1 - c * c) * (1 - r * r)); return float((a - r * c) / d) if d > 0 else 0.0


def nulls(cell, b, rng, D):
    au, ai = cell.point(); r = ai @ au; out = np.empty(D)
    for i in range(0, D, 1000):
        k = min(1000, D - i); T = np.tile(b, (k, 1)); rng.permuted(T, axis=1, out=T); c = T @ au; a = T @ ai
        out[i:i + k] = (a - r * c) / np.sqrt((1 - c * c) * (1 - r * r))
    return out


def boot_ci(bs, y, B=None):
    AU, AI, IX, R = bs; B = B or len(IX); out = np.empty(B)
    for d in range(B):
        b = unit(y[IX[d]]); c = AU[d] @ b; a = AI[d] @ b; out[d] = (a - R[d] * c) / np.sqrt((1 - c * c) * (1 - R[d] ** 2))
    out = out[~np.isnan(out)]; return float(np.quantile(out, .025)), float(np.quantile(out, .975)), float(out.std())


def test(cell, y, rng, D=DRAWS, bs=None, B=None):
    au, ai = cell.point(); b = unit(y); rho = partial(b, au, ai); nl = nulls(cell, b, rng, D)
    t = {"rho": rho, "p_pos": (1 + np.sum(nl >= rho - 1e-12)) / (D + 1), "p_neg": (1 + np.sum(nl <= rho + 1e-12)) / (D + 1), "null_sd": float(nl.std()),
         "bar": float(np.quantile(nl, 1 - PS)), "lo": float("nan"), "hi": float("nan"), "bsd": float("nan")}
    if bs is not None: t["lo"], t["hi"], t["bsd"] = boot_ci(bs, y, B)
    return t


def call(t):
    if t["rho"] > 0 and t["p_pos"] <= PS: return "supported"
    if t["rho"] < 0 and t["p_neg"] <= PS: return "reversed"
    if t["hi"] < REFBOUND: return "refuted"
    return "undecided"


def plant_key(cell, sign, z, m):
    au, ai = cell.point(); e = ai - (ai @ au) * au; e = e / np.sqrt(e @ e) * np.sqrt(cell.n)
    return np.sqrt(1 - m) * z + np.sqrt(m) * sign * e


def plant(cell, y, sign, z, m):
    order = np.argsort(plant_key(cell, sign, z, m), kind="stable"); yp = np.empty_like(y); yp[order] = np.sort(y); return yp


def calibrate(cell, y, sign, target, label):
    rng = nrng(f"cal:{label}:{sign}:{target:.4f}"); au, ai = cell.point(); zs = [(rng.permutation(y), rng.standard_normal(cell.n)) for _ in range(CALCOPIES)]
    def mean_rho(m): return float(np.mean([partial(unit(plant(cell, yp, sign, z, m)), au, ai) for yp, z in zs]))
    far = mean_rho(1.0)
    if (far < target) if sign > 0 else (far > target): return 1.0, far
    lo, hi = 0.0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2; r = mean_rho(m)
        if (r < target) if sign > 0 else (r > target): lo = m
        else: hi = m
    m = (lo + hi) / 2; return m, mean_rho(m)


def cell_objs(P, ctx="word"):
    return {n: Cell(w, s, glyphs, ctx, lastg) for n, (w, s) in sorted(cells(P).items())}


def cmd_reader(P, out, repo, dl):
    print("reader check (counts only, no rho_c)")
    for name, c in cell_objs(P).items(): print(f"{name}: tokens {c.N}, types >= {MINC} tokens {c.n}, glyph lengths {int(c.y.min())} to {int(c.y.max())}, bigram types {c.np_}")
    L = stretch_list(dl); print("stretches", len(L)); print("naibbe tokens", sum(len(l) for l in naibbe(repo)), "timm texts", len(timm()))


def nullsd_rows(P, out):
    rows = [["cell", "tokens", "types", "perm_null_sd", "boot_sd", "bar_rho", "target_rho"]]
    for name, c in cell_objs(P).items():
        rng = nrng(f"nullsd:{name}"); t = test(c, rng.permutation(c.y), rng, DRAWS)
        bs = c.bootstrap(nrng(f"nullboot:{name}"), GBOOT); bsd = float(np.mean([boot_ci(bs, rng.permutation(c.y))[2] for _ in range(NULLD)]))
        rows.append([name, c.N, c.n, f"{t['null_sd']:.4f}", f"{bsd:.4f}", f"{t['bar']:.4f}", f"{t['bar'] + 2 * t['null_sd']:.4f}"]); print(*rows[-1], flush=True)
    with open(out / "nullsd.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def targets(out): return {r["cell"]: float(r["target_rho"]) for r in csv.DictReader(open(out / "nullsd.csv"))}


GATES = ("law", "rev", "scr", "ref")
NUNITS = {"law": COPIES, "rev": COPIES, "scr": COPIES, "ref": REFCOPIES}


def cmd_gates(P, out, repo, dl, arg):
    only = arg.split(":")[1] if ":" in arg else None; k = int(arg.split(":")[0] or 0)
    name = sorted(cells(P))[k]; w, s = cells(P)[name]; c = Cell(w, s, glyphs); T = targets(out)[name]
    bs = c.bootstrap(nrng(f"boot:{name}"), GBOOT); rows = []; cal = {}
    for g in (GATES if not only else (only,)):
        for i in range(NUNITS[g]):
            rnd = nrng(f"{name}:{g}:{i}"); yp = rnd.permutation(c.y); m = ""
            if g != "scr":
                sign, tgt = {"law": (1, T), "rev": (-1, -T), "ref": (1, REFPLANT)}[g]
                if g not in cal: cal[g] = calibrate(c, c.y, sign, tgt, name)
                m = cal[g][0]; yp = plant(c, yp, sign, rnd.standard_normal(c.n), m)
            t = test(c, yp, rnd, DRAWS, bs if g == "ref" else None)
            rows.append([name, g, i, f"{t['rho']:.6f}", f"{t['p_pos']:.6f}", f"{t['p_neg']:.6f}", f"{t['hi']:.6f}", m if m == "" else f"{m:.5f}"])
        print("done", name, g, len(rows), flush=True)
    if only: rows = [r for r in csv.reader(open(out / f"gates_{name}.csv")) if r[1] != only] + rows
    with open(out / f"gates_{name}.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def swap_rows(P):
    res = []
    for name, (w, s) in sorted(cells(P).items()):
        c = Cell(w, s, glyphs); yp = nrng(f"swap:{name}").permutation(c.y)
        t1 = test(c, yp, nrng(f"swapnull:{name}"), 2000); t2 = test(c, -yp, nrng(f"swapnull:{name}"), 2000)
        ok = abs(t1["rho"] + t2["rho"]) < 1e-12 and t1["rho"] != 0 and abs(t1["p_pos"] - t2["p_neg"]) < 1e-12 and abs(t1["p_neg"] - t2["p_pos"]) < 1e-12
        res.append([name, "swap", c.n, int(ok), 1, 1, "pass" if ok else "FAIL"])
    return res


def merge_gates(P, out):
    res = [["cell", "gate", "types", "calls", "copies", "bar", "result"]]
    for name in sorted(cells(P)):
        f = out / f"gates_{name}.csv"
        if not f.exists(): res.append([name, "all", "", 0, "", "", "FAIL incomplete"]); continue
        sub = list(csv.reader(open(f))); n = ""
        for g in GATES:
            s = [r for r in sub if r[1] == g]; N = NUNITS[g]
            if len(s) != N: res.append([name, g, n, len(s), N, "", "FAIL incomplete"]); continue
            if g == "law": h = sum(float(r[3]) > 0 and float(r[4]) <= PS for r in s); res.append([name, "plant-law", n, h, N, PBAR, "pass" if h >= PBAR else "FAIL"])
            if g == "rev": h = sum(float(r[3]) < 0 and float(r[5]) <= PS for r in s); res.append([name, "plant-reverse", n, h, N, PBAR, "pass" if h >= PBAR else "FAIL"])
            if g == "scr":
                a = sum(float(r[3]) > 0 and float(r[4]) <= PS for r in s); b = sum(float(r[3]) < 0 and float(r[5]) <= PS for r in s)
                res.append([name, "scramble-supported", n, a, N, FBAR, "pass" if a <= FBAR else "FAIL"]); res.append([name, "scramble-reversed", n, b, N, FBAR, "pass" if b <= FBAR else "FAIL"])
            if g == "ref": h = sum(float(r[6]) < REFBOUND for r in s); res.append([name, "refuted-reachable", n, h, N, REFNEED, "pass" if h >= REFNEED else "FAIL"])
        for g in ("law", "rev", "ref"):
            cs = {r[7] for r in sub if r[1] == g}
            if cs: res.append([name, f"m-{g}", "", ";".join(sorted(cs)), "", "", "info"])
    res += swap_rows(P)
    with open(out / "gates.csv", "w", newline="") as f: csv.writer(f).writerows(res)
    print(*[",".join(map(str, r)) for r in res], sep="\n")


def bible_tokens(dl, lang):
    raw = (Path(dl) / f"bible-corpus/bibles/{lang}.xml").read_text(encoding="utf-8"); ws, st = [], []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        v = re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
        if lang == "Latin": v = [x.replace("j", "i").replace("v", "u") for x in v]
        ws += v; st += [True] + [False] * (len(v) - 1) if v else []
    return ws, st


def stretches(ws, st, n):
    out = [(ws[a:a + n], [True] + st[a + 1:a + n]) for a in (int(f * len(ws)) for f in FRACS) if a + n <= len(ws)]
    return out or ([(ws[:n], st[:n])] if len(ws) >= .9 * n else [])


def stretch_list(dl):
    out = []
    for lang in NAT:
        ws, st = bible_tokens(dl, lang)
        for size in ("A", "B"):
            for i, (a, b) in enumerate(stretches(ws, st, SIZES[size])): out.append((lang, size, i, a, b))
    return out


def part(arg):
    if not arg: return 0, 1
    k, n = arg.split("/"); return int(k), int(n)


def cmd_controls(P, out, repo, dl, arg):
    k, n = part(arg); L = stretch_list(dl); rows = []
    for s, (lang, size, i, ws, st) in enumerate(L):
        if s % n != k: continue
        c = Cell(ws, st, len); lab = f"{lang}:{size}:{i}"
        t = test(c, c.y, nrng(f"nat:{lab}")); rows.append(["nat", lang, size, i, 0, f"{t['rho']:.6f}", f"{t['p_pos']:.6f}", f"{t['p_neg']:.6f}", c.n])
        for j in range(NSCR):
            rnd = nrng(f"scr:{lab}:{j}"); t2 = test(c, rnd.permutation(c.y), rnd)
            rows.append(["scr", lang, size, i, j, f"{t2['rho']:.6f}", f"{t2['p_pos']:.6f}", f"{t2['p_neg']:.6f}", c.n])
        T = t["bar"] + 2 * t["null_sd"]; m, _ = calibrate(c, c.y, -1, -T, lab)
        for j in range(s, NREV, NSTRETCH):
            rnd = nrng(f"rev:{lab}:{j}"); yp = plant(c, rnd.permutation(c.y), -1, rnd.standard_normal(c.n), m); t3 = test(c, yp, rnd)
            rows.append(["rev", lang, size, i, j, f"{t3['rho']:.6f}", f"{t3['p_pos']:.6f}", f"{t3['p_neg']:.6f}", f"{m:.5f}"])
        print("done", lab, flush=True)
    with open(out / f"controls_part{k}of{n}.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out, dl):
    rows = []
    for f in sorted(out.glob("controls_part*.csv")): rows += list(csv.reader(open(f)))
    res = [["control", "units", "calls", "bar", "result"]]
    nat = [r for r in rows if r[0] == "nat"]; scr = [r for r in rows if r[0] == "scr"]; rev = [r for r in rows if r[0] == "rev"]
    if len(nat) != NSTRETCH or len(scr) != NSTRETCH * NSCR or len(rev) != NREV:
        res.append(["incomplete", f"{len(nat)}/{len(scr)}/{len(rev)}", "", f"{NSTRETCH}/{NSTRETCH * NSCR}/{NREV}", "FAIL"])
    h = sum(float(r[5]) > 0 and float(r[6]) <= PS for r in nat); res.append(["natural-called-supported", len(nat), h, CNEED, "pass" if h >= CNEED else "FAIL"])
    a = sum(float(r[5]) > 0 and float(r[6]) <= PS for r in scr); b = sum(float(r[5]) < 0 and float(r[7]) <= PS for r in scr)
    res.append(["permuted-supported", len(scr), a, CFBAR, "pass" if a <= CFBAR else "FAIL"]); res.append(["permuted-reversed", len(scr), b, CFBAR, "pass" if b <= CFBAR else "FAIL"])
    h = sum(float(r[5]) < 0 and float(r[7]) <= PS for r in rev); res.append(["permuted-plus-reverse-plant", len(rev), h, PBAR, "pass" if h >= PBAR else "FAIL"])
    res.append(["bible-median-rho_c", len(nat), f"{float(np.median([float(r[5]) for r in nat])):.4f}" if nat else "", REFBOUND, "info"])
    with open(out / "controls.csv", "w", newline="") as f: csv.writer(f).writerows(res)
    print(*[",".join(map(str, r)) for r in res], sep="\n")


def flat(lines):
    return [w for l in lines for w in l], [x for l in lines for x in ([True] + [False] * (len(l) - 1))]


def naibbe(repo):
    return [[w for w in l.split() if re.fullmatch(r"[a-z]+", w)] for l in (Path(repo) / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split("\n")]


def timm():
    return [[[w for w in l.split() if re.fullmatch(r"[a-z]+", w)] for l in gzip.open(f, "rt").read().split("\n")] for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz"))]


def cut(lines, n):
    ws, st = flat([l for l in lines if l]); return stretches(ws, st, n)


def rho_pair(ws, st, length, lastfn):
    r = []
    for ctx in ("word", "glyph"):
        c = Cell(ws, st, length, ctx, lastfn); au, ai = c.point(); r.append(partial(unit(c.y), au, ai))
    return r


def cmd_score(P, out, repo, dl):
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): raise SystemExit(f"{need} missing")
    if [r for r in csv.DictReader(open(out / "determinism.csv")) if r["result"] != "pass"]: raise SystemExit("determinism check failed")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] not in ("pass", "info")] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] not in ("pass", "info")]
    if bad: raise SystemExit(f"gates or controls failed, no manuscript rho_c computed: {bad}")
    rows, beside, calls = [], [], []
    for name, (w, s) in sorted(cells(P).items()):
        c = Cell(w, s, glyphs); bs = c.bootstrap(nrng(f"boot:{name}")); t = test(c, c.y, nrng(f"score:{name}"), DRAWS, bs); ct = call(t); calls.append(ct)
        au, ai = c.point(); r_lu, r_li = float(unit(c.y) @ au), float(unit(c.y) @ ai)
        rows.append([name, c.N, c.n, f"{t['rho']:.4f}", f"{t['p_pos']:.4f}", f"{t['p_neg']:.4f}", f"{t['lo']:.4f}", f"{t['hi']:.4f}", ct])
        g = Cell(w, s, glyphs, "glyph", lastg); gb = g.bootstrap(nrng(f"gboot:{name}")); tg = test(g, g.y, nrng(f"gscore:{name}"), DRAWS, gb)
        beside.append([name, "voynich", c.N, f"{t['rho']:.4f}", f"{r_lu:.4f}", f"{r_li:.4f}", f"{float(au @ ai):.4f}", f"{tg['rho']:.4f}", f"{tg['p_pos']:.4f}", f"{tg['hi']:.4f}"])
    for size in ("A", "B"):
        groups = (("bible", [(a, b, len, lastc) for lang, sz, i, a, b in stretch_list(dl) if sz == size]),
                  ("naibbe", [(a, b, glyphs, lastg) for a, b in cut(naibbe(repo), SIZES[size])]),
                  ("timm", [(a, b, glyphs, lastg) for ls in timm() for a, b in cut(ls, SIZES[size])]))
        for lbl, grp in groups:
            if not grp: continue
            r = np.array([rho_pair(a, b, ln, lf) for a, b, ln, lf in grp])
            for j, nm in enumerate(("rho_c_word", "rho_c_lastglyph")):
                beside.append([f"{lbl}-{size}", nm, len(grp), f"{r[:, j].min():.4f}", f"{r[:, j].mean():.4f}", f"{r[:, j].max():.4f}", "", "", "", ""])
    med = float([r for r in csv.DictReader(open(out / "controls.csv")) if r["control"] == "bible-median-rho_c"][0]["calls"]); refuted_ok = med >= REFBOUND
    v = ("supported" if all(x == "supported" for x in calls) else "refuted" if refuted_ok and all(x in ("reversed", "refuted") for x in calls) else "undecided")
    print(f"Bible median rho_c {med:.4f} against the refuted bound {REFBOUND}: refuted {'available' if refuted_ok else 'not available'}")
    direction = "longer words carry less information" if all(x == "reversed" for x in calls) else ""
    with open(out / "scores.csv", "w", newline="") as f:
        w_ = csv.writer(f); w_.writerow(["cell", "tokens", "types", "rho_c", "p_pos", "p_neg", "ci_lo", "ci_hi", "call"]); w_.writerows(rows)
    with open(out / "beside.csv", "w", newline="") as f:
        w_ = csv.writer(f); w_.writerow(["set", "kind", "n", "a", "b", "c", "d", "e", "f", "g"]); w_.writerows(beside)
    with open(out / "verdicts.csv", "w", newline="") as f:
        w_ = csv.writer(f); w_.writerow(["finding", "verdict", "direction"] + [r[0] for r in rows]); w_.writerow(["T859 length vs surprisal", v, direction if v == "refuted" else "", *[r[3] for r in rows]])
    print(v); [print(*r) for r in rows + beside]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True); arg = sys.argv[5] if len(sys.argv) > 5 else ""
    P = load(repo)
    {"reader": lambda: cmd_reader(P, out, repo, dl), "nullsd": lambda: nullsd_rows(P, out), "gates": lambda: cmd_gates(P, out, repo, dl, arg),
     "controls": lambda: cmd_controls(P, out, repo, dl, arg), "merge": lambda: ((merge_gates(P, out) if list(out.glob("gates_*.csv")) else None), (merge_controls(out, dl) if list(out.glob("controls_part*.csv")) else None)), "score": lambda: cmd_score(P, out, repo, dl)}[step]()
