"""T843 (redesign of T834): does a longer paragraph hold shorter words? Plan: results/t843/plan.md. Fisher-z n-3 stratum weights.
Usage: t843_menzerath.py REPO DL OUTDIR STEP [k/n]
STEP: reader | gates | controls [k/n] | merge | score
(determinism.csv is written by run843.sh det, which reruns gates and controls under python -I and PYTHONHASHSEED=random)
reader, gates and controls never compute the manuscript rho. score refuses unless plan.sha256 matches plan.md,
the gate and control files exist, and every gate and control passed."""
import csv, gzip, hashlib, random, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, DRAWS, BOOT, COPIES = 843, 10000, 10000, 1000
CDRAWS = 1000
BAR, RBAR, MINW, MINSTRAT = .15, .075, 10, 8
PLANT = .30
PBAR, FBAR, REFBAND, REFCOPIES, REFBOOT, REFNEED = 900, 30, .20, 200, 1000, 100
READINGS = ("ZL3b", "IT2a")
KEEP = HERE.parent / "results/t843"
TOK = re.compile(r"ch|sh|[a-z]")


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    """Paragraphs: dict(I, L, lines=[[word glyph-length lists]]). A paragraph starts at @ or * or the first P line of a page."""
    hdr, pages, order = {}, defaultdict(list), []
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if ws: pages[m[1]].append((m[3], ws))
    out = []
    for p in order:
        cur = None
        for pre, ws in pages.get(p, []):
            if cur is None or pre in ("@", "*"):
                cur = {"I": hdr[p].get("I"), "L": hdr[p].get("L"), "page": p, "lines": []}; out.append(cur)
            cur["lines"].append(ws)
    return out


def glyphs(w): return len(TOK.findall(w))


def units(paras, mode="paragraph"):
    """Rows: x words, y mean glyph length, n, m (words of 2+ glyphs), stratum, yr restricted y, letters y, page."""
    rows = []
    src = paras
    if mode == "page":
        by = defaultdict(list)
        for p in paras: by[p["page"]].append(p)
        src = [{"I": v[0]["I"], "L": v[0]["L"], "lines": [l for p in v for l in p["lines"]], "page": k} for k, v in by.items()]
    for p in src:
        ws = [w for l in p["lines"] for w in l]; n = len(ws)
        if n < MINW: continue
        g = np.array([glyphs(w) for w in ws]); mid = [w for l in p["lines"][1:-1] for w in l] if len(p["lines"]) >= 3 else []
        rows.append({"x": n, "y": g.mean(), "n": n, "m": int((g >= 2).sum()), "s": f"{p['I']}|{p['L']}",
                     "ymid": float(np.mean([glyphs(w) for w in mid])) if len(mid) >= MINW else None,
                     "yl": float(np.mean([len(w) for w in ws]))})
    return rows


def arr(rows, key="y"):
    keep = [r for r in rows if r.get(key) is not None]
    return (np.array([r["x"] for r in keep], float), np.array([r[key] for r in keep], float), np.array([r["s"] for r in keep]),
            np.array([r["n"] for r in keep], float), np.array([r["m"] for r in keep], float))


def avg_rank(a):
    u, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]


def blocks(s):
    return [np.nonzero(s == k)[0] for k in sorted(set(s.tolist())) if (s == k).sum() >= MINSTRAT]


def ranked(x, y, bl):
    out = []
    for idx in bl:
        a, b = avg_rank(x[idx]), avg_rank(y[idx]); a = a - a.mean(); b = b - b.mean()
        out.append((a, b, float(np.sqrt((a * a).sum() * (b * b).sum())), len(idx)))
    return out


def combine(rs, ws):
    z = np.arctanh(np.clip(np.asarray(rs), -.999999, .999999))
    w = np.asarray(ws, float).reshape((-1,) + (1,) * (z.ndim - 1))
    return np.tanh((w * z).sum(0) / w.sum())


def rho_obs(x, y, s):
    rk = ranked(x, y, blocks(s))
    return float(combine([(a @ b) / nm for a, b, nm, L in rk], [L - 3 for *_, L in rk]))


def test(x, y, s, rng, draws=DRAWS):
    rk = ranked(x, y, blocks(s)); r = float(combine([(a @ b) / nm for a, b, nm, L in rk], [L - 3 for *_, L in rk])); nl = []
    for a, b, nm, L in rk:
        nl.append((rng.permuted(np.broadcast_to(a, (draws, L)).copy(), axis=1) @ b) / nm)
    nl = combine(nl, [L - 3 for *_, L in rk])
    return {"n": sum(L for *_, L in rk), "strata": len(rk), "rho": r, "p_neg": (1 + int(np.sum(nl <= r))) / (draws + 1), "p_pos": (1 + int(np.sum(nl >= r))) / (draws + 1)}


def rule_call(t):
    return "supported" if t["rho"] <= -BAR and t["p_neg"] <= .05 else "reversed" if t["rho"] >= BAR and t["p_pos"] <= .05 else ""


def boot_ci(x, y, s, rng, draws=BOOT):
    bl = blocks(s); out = np.empty(draws)
    for d in range(draws):
        i = np.concatenate([idx[rng.integers(0, len(idx), len(idx))] for idx in bl])
        sizes = np.cumsum([0] + [len(idx) for idx in bl]); rk = []
        for j in range(len(bl)):
            sl = i[sizes[j]:sizes[j + 1]]; a, b = avg_rank(x[sl]), avg_rank(y[sl]); a = a - a.mean(); b = b - b.mean()
            rk.append(float((a @ b) / np.sqrt((a * a).sum() * (b * b).sum())))
        out[d] = combine(rk, [len(idx) - 3 for idx in bl])
    return np.percentile(out, [2.5, 97.5])


def permute_within(x, s, rng):
    xp = x.copy()
    for k in sorted(set(s.tolist())):
        idx = np.nonzero(s == k)[0]; xp[idx] = x[rng.permutation(idx)]
    return xp


def rank_frac(xp, s):
    frac = np.zeros(len(xp))
    for k in sorted(set(s.tolist())):
        idx = np.nonzero(s == k)[0]; r = avg_rank(xp[idx]); frac[idx] = (r - 1) / max(len(idx) - 1, 1)
    return frac


def plant_copy(x, y, n, m, s, c, sign, rng):
    xp = permute_within(x, s, rng); q = c * rank_frac(xp, s)
    yp = y - rng.binomial(m.astype(int), q) / n if sign < 0 else y + rng.binomial(n.astype(int), q) / n
    return xp, yp


def calibrate(x, y, n, m, s, sign, label, target=PLANT):
    rng = nrng(f"calib:{label}"); lo, hi = 0.0, 1.0
    for _ in range(14):
        c = (lo + hi) / 2; r = float(np.mean([rho_obs(*plant_copy(x, y, n, m, s, c, sign, rng)[:2], s) for _ in range(30)]))
        if (r > -target) if sign < 0 else (r < target): lo = c
        else: hi = c
    return (lo + hi) / 2


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def cmd_reader(P, out, repo, dl):
    print("reader check (counts only, no rho)")
    for r in READINGS:
        paras = P[r]; u = units(paras); a = arr(u); strata = {str(k): int((a[2] == k).sum()) for k in sorted(set(a[2].tolist()))}
        used = {k: v for k, v in strata.items() if v >= MINSTRAT}
        mid = [x for x in u if x["ymid"] is not None]
        pg = units(paras, "page")
        print(f"{r}: paragraphs {len(paras)}, with >= {MINW} words {len(u)}; strata used {len(used)} holding {sum(used.values())} (dropped {len(u) - sum(used.values())}); restricted set {len(mid)}; pages {len(pg)}")
        print("   strata", used)
    print("controls: dioscorides", len(dios(dl)), "apicius", len(apicius(dl)), "latin words", len(latin_words(dl)))


def cmd_gates(P, out, repo, dl):
    rows = []; sw = swap_ok(P)
    rows.append(("all", "swap", "", int(sw), 1, 1, "pass" if sw else "FAIL")); print(*rows[-1])
    for r in READINGS:
        x, y, s, n, m = arr(units(P[r])); N = len(x)
        for sign, name in ((-1, "plant-short"), (1, "plant-long")):
            c = calibrate(x, y, n, m, s, sign, f"{r}:{name}"); rnd = nrng(f"{name}:{r}"); rn = nrng(f"{name}null:{r}"); hit = 0
            for _ in range(COPIES):
                xp, yp = plant_copy(x, y, n, m, s, c, sign, rnd); hit += rule_call(test(xp, yp, s, rn)) == ("supported" if sign < 0 else "reversed")
            rows.append((r, name, N, hit, COPIES, PBAR, "pass" if hit >= PBAR else "FAIL")); print(*rows[-1], "c", round(c, 3))
        rnd, rn = nrng(f"scramble:{r}"), nrng(f"scramblenull:{r}"); neg = pos = 0
        for _ in range(COPIES):
            c_ = rule_call(test(permute_within(x, s, rnd), y, s, rn)); neg += c_ == "supported"; pos += c_ == "reversed"
        rows.append((r, "scramble-supported", N, neg, COPIES, FBAR, "pass" if neg <= FBAR else "FAIL")); print(*rows[-1])
        rows.append((r, "scramble-reversed", N, pos, COPIES, FBAR, "pass" if pos <= FBAR else "FAIL")); print(*rows[-1])
        rnd, rb = nrng(f"refuted:{r}"), nrng(f"refutedboot:{r}"); inside = 0
        for _ in range(REFCOPIES):
            lo, hi = boot_ci(permute_within(x, s, rnd), y, s, rb, REFBOOT); inside += (lo > -REFBAND) and (hi < REFBAND)
        rows.append((r, "refuted-reachable", N, inside, REFCOPIES, REFNEED, "pass" if inside >= REFNEED else "FAIL")); print(*rows[-1])
    with open(out / "gates.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["reading", "gate", "units", "calls", "copies", "bar", "result"]); w.writerows(rows)


def swap_ok(P):
    ok = True
    for r in READINGS:
        x, y, s, n, m = arr(units(P[r])); a, b = rho_obs(x, y, s), rho_obs(-x, y, s); ok &= abs(a + b) < 1e-12 and a != 0
    return bool(ok)


def pages_of_words(path): return path.read_text(encoding="utf-8")


def latin_words(dl):
    import html
    raw = (Path(dl) / "bible/Latin.xml").read_text(encoding="utf-8"); book = defaultdict(list); seen = []
    for b, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        if b not in book: seen.append(b)
        book[b] += re.findall(r"[a-z]+", html.unescape(seg).lower())
    out, n = [], 0
    for b in seen:
        ws = book[b]; paras = [ws[i:i + 40] for i in range(0, len(ws) - 39, 40)]
        for k in range(0, len(paras) - 4, 5):
            for para in paras[k:k + 5]: out += para
            n += 1
        if n >= 400: break
    return out[:38000]


def letters(t): return re.findall(r"[^\W\d_]+", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)))


def dios(dl):
    t = (Path(dl) / "dioscorides/dioscorides.xml").read_text(encoding="utf-8"); body = t[t.find("<text"):]; out = []; book = "0"
    for m in re.finditer(r'subtype="book" n="(\w+)"|<p>(.*?)</p>', body, flags=re.S):
        if m[1]: book = m[1]; continue
        w = letters(re.sub(r"<[^>]+>", " ", m[2]))
        if len(w) >= MINW: out.append((f"book{book}", w))
    return out


def apicius(dl):
    out = []
    for f in sorted((Path(dl) / "apicius").glob("apicius*.shtml")):
        for p in re.findall(r"<p>(.*?)</p>", f.read_text(encoding="latin-1"), flags=re.S | re.I):
            w = letters(re.sub(r"<[^>]+>", " ", p))
            if len(w) >= MINW: out.append((f.stem, w))
    return out


def random_cut(words, rnd, tok):
    out, i = [], 0
    while True:
        n = rnd.randint(10, 120)
        if i + n > len(words): break
        ws = words[i:i + n]; i += n; g = np.array([tok(w) for w in ws]); out.append((n, g.mean(), int((g >= 2).sum())))
    a = np.array(out, float); return a[:, 0], a[:, 1], a[:, 0].copy(), a[:, 2], np.full(len(a), "all")


def tl(w): return len(w)


def cmd_controls(P, out, repo, dl, part):
    k, nparts = (int(v) for v in part.split("/")) if part else (0, 1)
    rows = []
    timm = [(f.name[:-7], gzip.open(f, "rt").read().split()) for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz"))]
    for i, name in enumerate(["latin", "timm", "latin-plant", "dios", "apicius"]):
        if i % nparts != k: continue
        if name == "latin-plant":
            words = latin_words(dl); x, y, n, m, s = random_cut(words, prand("ctlcalib"), tl); c = calibrate(x, y, n, m, s, -1, "latin")
            rnd, rn, rg = prand("ctl:latinplant"), nrng("ctl:latinplantnull"), nrng("ctl:latinplantrng"); hit = 0
            for _ in range(CDRAWS):
                x, y, n, m, s = random_cut(words, rnd, tl); xp, yp = plant_copy(x, y, n, m, s, c, -1, rg)
                hit += rule_call(test(xp, yp, s, rn, 1000)) == "supported"
            rows.append((name, CDRAWS, hit, PBAR, "pass" if hit >= PBAR else "FAIL")); print(*rows[-1])
        elif name in ("latin", "timm"):
            rnd, rn = prand(f"ctl:{name}"), nrng(f"ctl:{name}null"); neg = pos = 0; words = latin_words(dl); tok = tl if name == "latin" else glyphs
            for d in range(CDRAWS):
                if name == "timm": words = timm[d % len(timm)][1]
                x, y, n, m, s = random_cut(words, rnd, tok); c_ = rule_call(test(x, y, s, rn, 1000)); neg += c_ == "supported"; pos += c_ == "reversed"
            rows.append((name + "-supported", CDRAWS, neg, FBAR, "pass" if neg <= FBAR else "FAIL")); print(*rows[-1])
            rows.append((name + "-reversed", CDRAWS, pos, FBAR, "pass" if pos <= FBAR else "FAIL")); print(*rows[-1])
        else:
            data = dios(dl) if name == "dios" else apicius(dl); x = np.array([len(w) for _, w in data], float)
            y = np.array([np.mean([len(v) for v in w]) for _, w in data]); s = np.array([b for b, _ in data]); t = test(x, y, s, nrng(f"ctl:{name}"))
            rows.append((name, len(x), f"{t['rho']:.4f}", f"{t['p_neg']:.4f}", "info")); print(*rows[-1])
    with open(out / f"controls_part{k}of{nparts}.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_merge(out):
    rows = []
    for f in sorted(out.glob("controls_part*.csv")): rows += list(csv.reader(open(f)))
    pos = [r for r in rows if r[0] in ("dios", "apicius")]; rest = [r for r in rows if r[0] not in ("dios", "apicius")]
    res = [["control", "units", "calls_or_rho", "bar_or_p", "result"]]
    for r in rest: res.append(r)
    ok = any(float(r[2]) <= -BAR and float(r[3]) <= .05 for r in pos)
    for r in pos: res.append(r[:4] + ["info"])
    res.append(["positive-control", "", "", "one of dios or apicius rho <= -.15 and p <= .05", "pass" if ok else "FAIL"])
    with open(out / "controls.csv", "w", newline="") as f: csv.writer(f).writerows(res)
    print(*[",".join(r) for r in res], sep="\n")


def cmd_score(P, out, repo, dl):
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): raise SystemExit(f"{need} missing")
    if [r for r in csv.DictReader(open(out / "determinism.csv")) if r["result"] != "pass"]: raise SystemExit("determinism check failed")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] != "pass"] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] not in ("pass", "info")]
    if bad: raise SystemExit(f"gates or controls failed, no manuscript rho computed: {bad}")
    rows, beside = [], []
    for r in READINGS:
        paras = P[r]; u = units(paras); x, y, s, *_ = arr(u); t = test(x, y, s, nrng(f"score:{r}")); lo, hi = boot_ci(x, y, s, nrng(f"boot:{r}"))
        xm, ym, sm, *_ = arr(u, "ymid"); rm = rho_obs(xm, ym, sm)
        t.update({"reading": r, "ci_lo": lo, "ci_hi": hi, "rho_restricted": rm, "n_restricted": len(xm)}); rows.append(t)
        xl, yl, sl, *_ = arr(u, "yl"); tl_ = test(xl, yl, sl, nrng(f"letters:{r}")); beside.append({"set": f"{r}-letters", "n": tl_["n"], "rho": tl_["rho"], "p": tl_["p_neg"]})
        xp, yp, sp, *_ = arr(units(paras, "page")); tp = test(xp, yp, sp, nrng(f"pages:{r}")); beside.append({"set": f"{r}-pages", "n": tp["n"], "rho": tp["rho"], "p": tp["p_neg"]})
        for L in ("A", "B"):
            k = np.array([v.endswith("|" + L) for v in s])
            if k.sum() >= 30:
                beside.append({"set": f"{r}-lang{L}", "n": int(k.sum()), "rho": rho_obs(x[k], y[k], s[k]) if len(blocks(s[k])) else float("nan"), "p": ""})
    cols = ["reading", "n", "strata", "rho", "p_neg", "p_pos", "ci_lo", "ci_hi", "rho_restricted", "n_restricted"]
    def fm(v): return f"{v:.4f}" if isinstance(v, float) else v
    with open(out / "scores.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); [w.writerow([fm(t[c]) for c in cols]) for t in rows]
    with open(out / "beside.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["set", "n", "rho", "p"]); [w.writerow([fm(b[c]) for c in ("set", "n", "rho", "p")]) for b in beside]
    calls = [rule_call(t) for t in rows]
    v = ("supported" if all(c == "supported" for c in calls) and all(t["rho_restricted"] <= -RBAR for t in rows) else
         "reversed" if all(c == "reversed" for c in calls) else
         "refuted" if all(-REFBAND < t["ci_lo"] and t["ci_hi"] < REFBAND for t in rows) else "undecided")
    with open(out / "verdicts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["finding", "verdict", "zl_rho", "zl_p", "it_rho", "it_p"])
        w.writerow(["T843 Menzerath", v, f"{rows[0]['rho']:.4f}", f"{rows[0]['p_neg']:.4f}", f"{rows[1]['rho']:.4f}", f"{rows[1]['p_neg']:.4f}"])
    print(v); [print({k: fm(x) for k, x in t.items()}) for t in rows + beside]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    if step == "merge": cmd_merge(out); raise SystemExit
    P = load(repo)
    if step == "controls": cmd_controls(P, out, repo, dl, sys.argv[5] if len(sys.argv) > 5 else ""); raise SystemExit
    {"reader": lambda: cmd_reader(P, out, repo, dl), "gates": lambda: cmd_gates(P, out, repo, dl), "score": lambda: cmd_score(P, out, repo, dl)}[step]()
