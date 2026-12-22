"""T848: does the Voynich follow Zipf's law of abbreviation? Plan: results/t848/plan.md.
Usage: t848_brevity.py REPO DL OUTDIR STEP [k/n]
STEP: reader | nullsd | gates [k/n] | controls [k/n] | merge | score
reader, nullsd, gates and controls never compute the manuscript rho. score refuses unless plan.sha256 matches plan.md,
the gate, control and determinism files exist, and every gate and control passed."""
import csv, gzip, hashlib, html, random, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KEEP = HERE.parent / "results/t848"
SEED = 848
READINGS = ("IT2a", "ZL3b")
MINC, TOPSKIP = 3, 50
BAR, PVAL = .15, .05
DRAWS, BOOT, CDRAWS = 10000, 10000, 1000
COPIES, PBAR, FBAR, REFCOPIES, REFBOOT, REFNEED = 1000, 900, 30, 200, 1000, 160
PLANT, CMAX = .25, 3.0
SIZES = {"A": 11200, "B": 23000}
FRACS = (.05, .25, .45, .65, .85)
NAT16 = ["Latin", "German", "Italian", "French", "Spanish", "English", "Portuguese", "Dutch", "Czech", "Polish", "Finnish",
         "Hungarian", "Romanian", "Swedish", "Croatian", "Lithuanian"]
NAT = sorted(NAT16 + ["Afrikaans", "Albanian", "Bulgarian"])
NSTRETCH, NSCR, NREV = 190, 10, 1000
CNEED, CFBAR = 180, 57
TOK = re.compile(r"ch|sh|[a-z]")


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def glyphs(w): return len(TOK.findall(w))


def parse(text):
    lang, words = {}, {"A": [], "B": []}
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L"); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        words[lang[m[1]]] += [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
    return words


def load(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: parse((dat / f"{r}-n.txt").read_text(encoding="utf-8")) for r in READINGS}


def cells(P): return {f"{r}-{L}": P[r][L] for r in READINGS for L in ("A", "B")}


def types(ws, length, skip=0):
    c = Counter(ws); t = sorted(((w, n) for w, n in c.items() if n >= MINC), key=lambda a: (-a[1], a[0]))[skip:]
    return np.array([n for _, n in t], float), np.array([length(w) for w, _ in t], float)


def mid(v):
    u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
    return ((np.cumsum(cnt) - cnt) + (cnt + 1) / 2)[inv]


class X:
    def __init__(s, x):
        s.n = len(x); r = mid(x); s.f = r / s.n; a = r - r.mean(); s.a = a / np.sqrt(a @ a)
        u, s.cx = np.unique(x, return_inverse=True); s.Ox = np.zeros((s.n, len(u))); s.Ox[np.arange(s.n), s.cx] = 1


def unit(y):
    r = mid(y); b = r - r.mean(); nb = np.sqrt(b @ b)
    return b / nb if nb > 0 else np.zeros(len(y))


def rho_y(Xo, y): return float(Xo.a @ unit(y))


def nulls(Xo, b, rng, D):
    out = np.empty(D)
    for i in range(0, D, 1000):
        k = min(1000, D - i); T = np.tile(b, (k, 1)); rng.permuted(T, axis=1, out=T); out[i:i + k] = T @ Xo.a
    return out


def test(Xo, y, rng, D):
    b = unit(y); rho = float(Xo.a @ b); nl = nulls(Xo, b, rng, D)
    return {"rho": rho, "p_neg": (1 + np.sum(nl <= rho + 1e-12)) / (D + 1), "p_pos": (1 + np.sum(nl >= rho - 1e-12)) / (D + 1), "n": Xo.n}


def boot(Xo, y, rng, B):
    n = Xo.n; u, cy = np.unique(y, return_inverse=True); Oy = np.zeros((n, len(u))); Oy[np.arange(n), cy] = 1; out = []
    for i in range(0, B, 500):
        k = min(500, B - i); M = rng.multinomial(n, np.full(n, 1 / n), size=k).astype(float)
        def rk(O, c):
            W = M @ O; return (np.cumsum(W, 1) - W + (W + 1) / 2)[:, c]
        Rx, Ry = rk(Xo.Ox, Xo.cx), rk(Oy, cy)
        dx = Rx - ((M * Rx).sum(1) / n)[:, None]; dy = Ry - ((M * Ry).sum(1) / n)[:, None]
        with np.errstate(invalid="ignore", divide="ignore"):
            out.append((M * dx * dy).sum(1) / np.sqrt((M * dx * dx).sum(1) * (M * dy * dy).sum(1)))
    r = np.concatenate(out); return float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))


def plant(Xo, y, c, sign, U):
    ymax = int(y.max()); p = np.minimum(1.0, c * Xo.f)
    k = ((U[:, :ymax] < p[:, None]) & (np.arange(ymax) < y[:, None])).sum(1)
    return np.maximum(1, y - k) if sign < 0 else y + k


def calibrate(Xo, y, sign, label):
    rng = nrng(f"cal:{label}:{sign}"); ymax = int(y.max()); cp = []
    for _ in range(30): cp.append((rng.permutation(y), rng.random((Xo.n, ymax))))
    def mean_rho(c): return float(np.mean([rho_y(Xo, plant(Xo, yp, c, sign, U)) for yp, U in cp]))
    target = sign * PLANT; far = mean_rho(CMAX)
    if (far > target) if sign < 0 else (far < target): return CMAX, far
    lo, hi = 0.0, CMAX
    for _ in range(24):
        c = (lo + hi) / 2; r = mean_rho(c)
        if (r > target) if sign < 0 else (r < target): lo = c
        else: hi = c
    c = (lo + hi) / 2; return c, mean_rho(c)


def call(t, ci=None):
    if t["rho"] <= -BAR and t["p_neg"] <= PVAL: return "supported"
    if t["rho"] >= BAR and t["p_pos"] <= PVAL: return "reversed"
    if ci and ci[0] > -BAR and ci[1] < BAR: return "refuted"
    return "undecided"


def cell_arrays(P):
    out = {}
    for name, ws in sorted(cells(P).items()):
        x, y = types(ws, glyphs); out[name] = (x, y, ws)
    return out


def part(arg):
    if not arg: return 0, 1
    k, n = arg.split("/"); return int(k), int(n)


def cmd_reader(P, out, repo, dl):
    print("reader check (counts only, no rho)")
    for name, (x, y, ws) in cell_arrays(P).items(): print(f"{name}: tokens {len(ws)}, types >= {MINC} tokens {len(x)}, glyph lengths {int(y.min())} to {int(y.max())}")
    L = stretch_list(dl); print("stretches", len(L), Counter((a, b) for a, b, *_ in L).most_common(3))
    nb = naibbe(repo); print("naibbe tokens", len(nb)); print("timm texts", len(timm()))


def cmd_nullsd(P, out, repo, dl):
    rows = [["cell", "tokens", "types", "null_sd", "null_q05", "null_q95", "bar_in_sd"]]
    for name, (x, y, ws) in cell_arrays(P).items():
        Xo = X(x); nl = nulls(Xo, unit(y), nrng(f"nullsd:{name}"), DRAWS); sd = float(nl.std())
        rows.append([name, len(ws), len(x), f"{sd:.4f}", f"{np.quantile(nl, .05):.4f}", f"{np.quantile(nl, .95):.4f}", f"{BAR / sd:.1f}"]); print(*rows[-1])
    with open(out / "nullsd.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


GATES = ("law", "rev", "scr", "ref")
NUNITS = {"law": COPIES, "rev": COPIES, "scr": COPIES, "ref": REFCOPIES}


def cmd_gates(P, out, repo, dl, arg):
    k, n = part(arg); rows = []; idx = 0; cal = {}
    for name, (x, y, ws) in cell_arrays(P).items():
        Xo = X(x); ymax = int(y.max())
        for g in GATES:
            for i in range(NUNITS[g]):
                idx += 1
                if (idx - 1) % n != k: continue
                rnd = nrng(f"{name}:{g}:{i}"); yp = rnd.permutation(y); c = ""
                if g in ("law", "rev"):
                    sign = -1 if g == "law" else 1
                    if (name, g) not in cal: cal[name, g] = calibrate(Xo, y, sign, name)
                    c = cal[name, g][0]; yp = plant(Xo, yp, c, sign, rnd.random((Xo.n, ymax)))
                if g == "ref":
                    lo, hi = boot(Xo, yp, rnd, REFBOOT); rows.append([name, g, i, f"{rho_y(Xo, yp):.6f}", "", "", f"{lo:.6f}", f"{hi:.6f}", ""])
                else:
                    t = test(Xo, yp, rnd, DRAWS); rows.append([name, g, i, f"{t['rho']:.6f}", f"{t['p_neg']:.6f}", f"{t['p_pos']:.6f}", "", "", c if c == "" else f"{c:.5f}"])
        print("done", name, len(rows), flush=True)
    with open(out / f"gates_part{k}of{n}.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def swap_rows(P):
    res = []
    for name, (x, y, ws) in cell_arrays(P).items():
        Xo = X(x); yp = nrng(f"swap:{name}").permutation(y); t1 = test(Xo, yp, nrng(f"swapnull:{name}"), 2000); t2 = test(Xo, -yp, nrng(f"swapnull:{name}"), 2000)
        ok = abs(t1["rho"] + t2["rho"]) < 1e-12 and t1["rho"] != 0 and abs(t1["p_neg"] - t2["p_pos"]) < 1e-12 and abs(t1["p_pos"] - t2["p_neg"]) < 1e-12
        res.append([name, "swap", len(x), int(ok), 1, 1, "pass" if ok else "FAIL"])
    return res


def merge_gates(P, out):
    rows = []
    for f in sorted(out.glob("gates_part*.csv")): rows += list(csv.reader(open(f)))
    res = [["cell", "gate", "units", "calls", "copies", "bar", "result"]]; CA = cell_arrays(P)
    for name in sorted(cells(P)):
        sub = [r for r in rows if r[0] == name]
        for g in GATES:
            s = [r for r in sub if r[1] == g]; N = NUNITS[g]; got = len({int(r[2]) for r in s}); n = len(CA[name][0])
            if got != N: res.append([name, g, n, got, N, "", "FAIL incomplete"]); continue
            if g == "law": h = sum(float(r[3]) <= -BAR and float(r[4]) <= PVAL for r in s); res.append([name, "plant-law", n, h, N, PBAR, "pass" if h >= PBAR else "FAIL"])
            if g == "rev": h = sum(float(r[3]) >= BAR and float(r[5]) <= PVAL for r in s); res.append([name, "plant-reverse", n, h, N, PBAR, "pass" if h >= PBAR else "FAIL"])
            if g == "scr":
                a = sum(float(r[3]) <= -BAR and float(r[4]) <= PVAL for r in s); b = sum(float(r[3]) >= BAR and float(r[5]) <= PVAL for r in s)
                res.append([name, "scramble-supported", n, a, N, FBAR, "pass" if a <= FBAR else "FAIL"]); res.append([name, "scramble-reversed", n, b, N, FBAR, "pass" if b <= FBAR else "FAIL"])
            if g == "ref": h = sum(float(r[6]) > -BAR and float(r[7]) < BAR for r in s); res.append([name, "refuted-reachable", n, h, N, REFNEED, "pass" if h >= REFNEED else "FAIL"])
        for g in ("law", "rev"):
            cs = {r[8] for r in sub if r[1] == g}
            if cs: res.append([name, f"c-{g}", "", ";".join(sorted(cs)), "", "", "info"])
    res += swap_rows(P)
    with open(out / "gates.csv", "w", newline="") as f: csv.writer(f).writerows(res)
    print(*[",".join(map(str, r)) for r in res], sep="\n")


def bible_words(dl, lang):
    raw = (Path(dl) / f"bible-corpus/bibles/{lang}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    return [w.replace("j", "i").replace("v", "u") for w in out] if lang == "Latin" else out


def stretches(ws, n):
    return [ws[int(f * len(ws)):int(f * len(ws)) + n] for f in FRACS if int(f * len(ws)) + n <= len(ws)] or ([ws[:n]] if len(ws) >= .9 * n else [])


def stretch_list(dl):
    out = []
    for lang in NAT:
        ws = bible_words(dl, lang)
        for size in ("A", "B"):
            for i, st in enumerate(stretches(ws, SIZES[size])): out.append((lang, size, i, st))
    return out


def cmd_controls(P, out, repo, dl, arg):
    k, n = part(arg); L = stretch_list(dl); rows = []
    for s, (lang, size, i, st) in enumerate(L):
        if s % n != k: continue
        x, y = types(st, len); Xo = X(x); lab = f"{lang}:{size}:{i}"; ymax = int(y.max())
        t = test(Xo, y, nrng(f"nat:{lab}"), CDRAWS); rows.append(["nat", lang, size, i, 0, f"{t['rho']:.6f}", f"{t['p_neg']:.6f}", f"{t['p_pos']:.6f}", len(x)])
        for j in range(NSCR):
            rnd = nrng(f"scr:{lab}:{j}"); t = test(Xo, rnd.permutation(y), rnd, CDRAWS); rows.append(["scr", lang, size, i, j, f"{t['rho']:.6f}", f"{t['p_neg']:.6f}", f"{t['p_pos']:.6f}", len(x)])
        c, _ = calibrate(Xo, y, 1, lab)
        for j in range(s, NREV, NSTRETCH):
            rnd = nrng(f"rev:{lab}:{j}"); yp = plant(Xo, rnd.permutation(y), c, 1, rnd.random((Xo.n, ymax))); t = test(Xo, yp, rnd, CDRAWS)
            rows.append(["rev", lang, size, i, j, f"{t['rho']:.6f}", f"{t['p_neg']:.6f}", f"{t['p_pos']:.6f}", f"{c:.5f}"])
        print("done", lab, flush=True)
    with open(out / f"controls_part{k}of{n}.csv", "w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out, dl):
    rows = []
    for f in sorted(out.glob("controls_part*.csv")): rows += list(csv.reader(open(f)))
    res = [["control", "units", "calls", "bar", "result"]]
    nat = [r for r in rows if r[0] == "nat"]; scr = [r for r in rows if r[0] == "scr"]; rev = [r for r in rows if r[0] == "rev"]
    if len(nat) != NSTRETCH or len(scr) != NSTRETCH * NSCR or len(rev) != NREV:
        res.append(["incomplete", f"{len(nat)}/{len(scr)}/{len(rev)}", "", f"{NSTRETCH}/{NSTRETCH * NSCR}/{NREV}", "FAIL"])
    h = sum(float(r[5]) <= -BAR and float(r[6]) <= PVAL for r in nat); res.append(["natural-called-supported", len(nat), h, CNEED, "pass" if h >= CNEED else "FAIL"])
    a = sum(float(r[5]) <= -BAR and float(r[6]) <= PVAL for r in scr); b = sum(float(r[5]) >= BAR and float(r[7]) <= PVAL for r in scr)
    res.append(["permuted-supported", len(scr), a, CFBAR, "pass" if a <= CFBAR else "FAIL"]); res.append(["permuted-reversed", len(scr), b, CFBAR, "pass" if b <= CFBAR else "FAIL"])
    h = sum(float(r[5]) >= BAR and float(r[7]) <= PVAL for r in rev); res.append(["permuted-plus-reverse-plant", len(rev), h, PBAR, "pass" if h >= PBAR else "FAIL"])
    with open(out / "controls.csv", "w", newline="") as f: csv.writer(f).writerows(res)
    print(*[",".join(map(str, r)) for r in res], sep="\n")


def naibbe(repo):
    return [w for w in (Path(repo) / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if re.fullmatch(r"[a-z]+", w)]


def timm():
    return [gzip.open(f, "rt").read().split() for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz"))]


def token_rho(ws, length):
    c = Counter(ws); a = mid(np.array([c[w] for w in ws], float)); b = mid(np.array([length(w) for w in ws], float))
    a, b = a - a.mean(), b - b.mean(); return float(a @ b / np.sqrt((a @ a) * (b @ b)))


def rho_pair(ws, length):
    xa, ya = types(ws, length); xc, yc = types(ws, length, TOPSKIP)
    return rho_y(X(xa), ya), rho_y(X(xc), yc)


def cmd_score(P, out, repo, dl):
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for need in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / need).exists(): raise SystemExit(f"{need} missing")
    if [r for r in csv.DictReader(open(out / "determinism.csv")) if r["result"] != "pass"]: raise SystemExit("determinism check failed")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] not in ("pass", "info")] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] != "pass"]
    if bad: raise SystemExit(f"gates or controls failed, no manuscript rho computed: {bad}")
    rows, beside, calls = [], [], []
    for name, (x, y, ws) in cell_arrays(P).items():
        Xo = X(x); t = test(Xo, y, nrng(f"score:{name}"), DRAWS); lo, hi = boot(Xo, y, nrng(f"boot:{name}"), BOOT)
        nl = nulls(Xo, unit(y), nrng(f"scoresd:{name}"), 2000)
        c = call(t, (lo, hi)); calls.append(c)
        rows.append([name, len(ws), t["n"], f"{t['rho']:.4f}", f"{t['p_neg']:.4f}", f"{t['p_pos']:.4f}", f"{lo:.4f}", f"{hi:.4f}", c])
        rc = rho_pair(ws, glyphs)[1]; tk = token_rho(ws, glyphs); xl, yl = types(ws, len); rl = rho_y(X(xl), yl)
        beside.append([name, "voynich", len(ws), f"{t['rho']:.4f}", f"{rc:.4f}", f"{tk:.4f}", f"{rl:.4f}", f"{nl.std():.4f}"])
    for size in ("A", "B"):
        for lbl, group in (("bible", [st for lang, s, i, st in stretch_list(dl) if s == size]),
                           ("naibbe", stretches(naibbe(repo), SIZES[size])), ("timm", [st for ws in timm() for st in stretches(ws, SIZES[size])])):
            if not group: continue
            r = np.array([rho_pair(st, glyphs if lbl != "bible" else len) for st in group])
            for j, nm in enumerate(("rho_all", "rho_content")):
                beside.append([f"{lbl}-{size}", nm, len(group), f"{r[:, j].min():.4f}", f"{r[:, j].mean():.4f}", f"{r[:, j].max():.4f}", "", ""])
    v = ("supported" if all(c == "supported" for c in calls) else "reversed" if all(c == "reversed" for c in calls) else
         "refuted" if all(c == "refuted" for c in calls) else "undecided")
    with open(out / "scores.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cell", "tokens", "types", "rho", "p_neg", "p_pos", "ci_lo", "ci_hi", "call"]); w.writerows(rows)
    with open(out / "beside.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["set", "kind_or_stat", "n", "a", "b", "c", "d", "e"]); w.writerows(beside)
    with open(out / "verdicts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["finding", "verdict", "direction"] + [r[0] for r in rows])
        w.writerow(["T848 abbreviation", v, "frequent types longer" if v == "reversed" else "", *[r[3] for r in rows]])
    print(v); [print(*r) for r in rows + beside]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True); arg = sys.argv[5] if len(sys.argv) > 5 else ""
    P = load(repo)
    {"reader": lambda: cmd_reader(P, out, repo, dl), "nullsd": lambda: cmd_nullsd(P, out, repo, dl), "gates": lambda: cmd_gates(P, out, repo, dl, arg),
     "controls": lambda: cmd_controls(P, out, repo, dl, arg), "merge": lambda: ((merge_gates(P, out) if list(out.glob("gates_part*.csv")) else None), (merge_controls(out, dl) if list(out.glob("controls_part*.csv")) else None)), "score": lambda: cmd_score(P, out, repo, dl)}[step]()
