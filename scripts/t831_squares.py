"""T831: do Voynich words contain immediate chunk repeats (abab) beyond a glyph-chain null? Plan: results/t831/plan.md.
Usage: t831_squares.py REPO DL OUTDIR STEP [k/n]
STEP: reader | gates | controls [k/n] | merge | score
reader, gates and controls never compute the manuscript S. score refuses unless plan.sha256 matches plan.md,
the gate and control files exist, and every gate and control passed."""
import csv, gzip, hashlib, math, random, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, SIMS, PLANTQ, TAIL = 831, 1000, 1.25, 10
READINGS = ("ZL3b", "IT2a")
KEEP = HERE.parent / "results/t831"
TOK = re.compile(r"ch|sh|[a-z]")


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))


def parse(text):
    hdr, order, words = {}, [], defaultdict(list)
    for raw in text.split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        words[m[1]] += [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
    return [(w, hdr[p].get("I"), hdr[p].get("L")) for p in order for w in words.get(p, [])]


class Data:
    """Tokens sorted by group, then longest first. seqs: glyph id lists; grp: group id; tags: dict name -> array."""
    def __init__(self, toks, tok=TOK.findall):
        gl = [(tok(w), g, l) for w, g, l in toks]
        gl = [x for x in gl if x[0]]
        self.vocab = sorted({g for s, _, _ in gl for g in s}); self.G = len(self.vocab); ix = {g: i for i, g in enumerate(self.vocab)}
        gname = sorted({str(g) for _, g, _ in gl}); order = sorted(range(len(gl)), key=lambda i: (str(gl[i][1]), -len(gl[i][0]), i))
        self.words = ["".join(gl[i][0]) for i in order]
        self.seqs = [[ix[g] for g in gl[i][0]] for i in order]
        self.grp = np.array([str(gl[i][1]) for i in order]); self.lang = np.array([str(gl[i][2]) for i in order])
        self.lens = np.array([len(s) for s in self.seqs]); self.N = len(order); self.L = int(self.lens.max())
        self.slices = {}
        for g in gname:
            idx = np.nonzero(self.grp == g)[0]; self.slices[g] = (int(idx[0]), int(idx[-1]) + 1)
        first = {}; self.first = np.zeros(self.N, bool)
        for i, w in enumerate(self.words):
            if w not in first: first[w] = i; self.first[i] = True
        self.X = self.matrix(self.seqs)

    def matrix(self, seqs):
        X = np.full((len(seqs), self.L + 6), -1, np.int8)
        for i, s in enumerate(seqs): X[i, :len(s)] = s
        return X


def squares(X, lens):
    ind = np.zeros(len(X), bool)
    for i in range(X.shape[1] - 3):
        ok = (lens > i + 3) & (X[:, i] == X[:, i + 2]) & (X[:, i + 1] == X[:, i + 3]) & (X[:, i] != X[:, i + 1]); ind |= ok
    for i in range(X.shape[1] - 5):
        ok = ((lens > i + 5) & (X[:, i] == X[:, i + 3]) & (X[:, i + 1] == X[:, i + 4]) & (X[:, i + 2] == X[:, i + 5])
              & ~((X[:, i] == X[:, i + 1]) & (X[:, i + 1] == X[:, i + 2]))); ind |= ok
    return ind


def has_square(s):
    n = len(s)
    for c in (2, 3):
        for i in range(n - 2 * c + 1):
            if s[i:i + c] == s[i + c:i + 2 * c] and len(set(s[i:i + c])) > 1: return True
    return False


class Chain:
    def __init__(self, seqs, G, order=1):
        self.G, self.k = G, order; self.R = (G + 1) ** order
        self.init = self.R - 1 if order == 1 else G * (G + 1) + G
        nx = self.nxt(np.arange(self.R)[:, None], np.arange(G)[None, :]); cnt = np.zeros((self.R, G)); ends = np.zeros(self.R)
        for s in seqs:
            st = self.init
            for g in s: cnt[st, g] += 1; st = int(self.nxt(st, g))
            ends[st] += 1
        den = ends + cnt.sum(1); pend = np.where(den > 0, ends / np.maximum(den, 1), 0.0)
        freq = np.bincount(np.concatenate([np.asarray(s) for s in seqs]), minlength=G).astype(float); freq /= freq.sum()
        last = cnt * pend[nx]
        for W in (cnt, last):
            dead = W.sum(1) == 0; W[dead] = freq
        self.mid, self.last = self.cum(cnt), self.cum(last)

    def nxt(self, st, g): return g if self.k == 1 else (st % (self.G + 1)) * (self.G + 1) + g

    def cum(self, W):
        c = np.cumsum(W / W.sum(1, keepdims=True), 1); c[:, -1] = 1.0
        return (c + np.arange(self.R)[:, None]).ravel()


def pick(flat, G, state, u):
    j = np.searchsorted(flat, state + u, side="right") - state * G
    return np.minimum(j, G - 1)


def simulate(D, chains, rng):
    X = np.full((D.N, D.L + 6), -1, np.int8)
    for g, (lo, hi) in D.slices.items():
        ch = chains[g]; lens = D.lens[lo:hi]; n = hi - lo; st = np.full(n, ch.init, np.int64)
        nt = [int(np.sum(lens > t)) for t in range(D.L + 2)]
        for t in range(int(lens.max())):
            a, b = nt[t], nt[t + 1]
            u = rng.random(a); gl = np.empty(a, np.int64)
            if b: gl[:b] = pick(ch.mid, ch.G, st[:b], u[:b])
            if a > b: gl[b:] = pick(ch.last, ch.G, st[b:a], u[b:])
            X[lo:lo + a, t] = gl; st[:a] = gl if ch.k == 1 else (st[:a] % (ch.G + 1)) * (ch.G + 1) + gl
    return X


def fit(D, order=1):
    out = {}
    for g, (lo, hi) in D.slices.items(): out[g] = Chain(D.seqs[lo:hi], D.G, order)
    return out


def null_S(D, chains, label, subsets=()):
    rng = nrng(label); S = np.empty(SIMS); sub = np.empty((SIMS, len(subsets)))
    for j in range(SIMS):
        ind = squares(simulate(D, chains, rng), D.lens); S[j] = ind.mean()
        for k, m in enumerate(subsets): sub[j, k] = ind[m].mean()
    return S, sub


def plant(seqs, ind, k, rnd):
    """Double a random chunk in k random square-free tokens; returns the changed seqs and the number planted."""
    free = [i for i in range(len(seqs)) if not ind[i] and len(seqs[i]) >= 2]; rnd.shuffle(free); done = 0; out = {}
    for i in free:
        if done >= k: break
        s = seqs[i]
        for _ in range(20):
            c = rnd.choice((2, 3))
            if len(s) < c: continue
            a = rnd.randrange(len(s) - c + 1); x = s[a:a + c]
            if len(set(x)) > 1:
                out[i] = s[:a + c] + x + s[a + c:]; done += 1; break
    return out, done


def target_count(S0, N): return math.ceil(PLANTQ * S0 * N - 1e-9)


def called(S, S0, nullS): return S / S0 >= PLANTQ and int(np.sum(nullS >= S)) <= TAIL


def load_ms(repo):
    dat = Path(repo) / "voynich_20261028/data"
    return {r: Data(parse((dat / f"{r}-n.txt").read_text(encoding="utf-8"))) for r in READINGS}


SELF = [("abab", True), ("ababab", True), ("abcabc", True), ("eeee", False), ("aa", False), ("abcab", False), ("xababy", True), ("eee", False)]


def selftest():
    X = np.full((len(SELF), 12), -1, np.int8); lens = np.array([len(w) for w, _ in SELF])
    for i, (w, _) in enumerate(SELF): X[i, :len(w)] = [ord(c) for c in w]
    got = squares(X, lens); return all(bool(g) == e for g, (_, e) in zip(got, SELF)) and all(has_square(list(w)) == e for w, e in SELF)


def cmd_reader(M, out, repo):
    print("reader check (counts only, no S)")
    print("self-test", "pass" if selftest() else "FAIL")
    print("tokenizer", TOK.findall("shckhedy qokeedy chol"))
    for r, D in M.items():
        print(r, "tokens", D.N, "glyphs", D.G, "max glyph length", D.L, "groups", {g: hi - lo for g, (lo, hi) in D.slices.items()},
              "lang", {l: int(np.sum(D.lang == l)) for l in sorted(set(D.lang))})
    nb = naibbe(repo); print("naibbe tokens", nb.N, "glyphs", nb.G)


def naibbe(repo):
    p = Path(repo) / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    return Data([(w, "all", None) for w in re.findall(r"[a-z]+", p.read_text())])


def cmd_gates(M, out, repo):
    rows = []; st = selftest(); rows.append(("all", "selftest", "", "", int(st), 1, 1, "pass" if st else "FAIL")); print(*rows[-1])
    for r, D in M.items():
        ch = fit(D); S, _ = null_S(D, ch, f"null:{r}"); S0 = float(S.mean()); tgt = target_count(S0, D.N)
        print(r, "null S0", f"{S0:.5f}", "sd", f"{S.std():.5f}", "tokens", D.N, "target count", tgt)
        rnd = prand(f"plant:{r}"); rng = nrng(f"null:{r}"); call = info = tailonly = 0; k25 = math.ceil(.25 * S0 * D.N)
        for j in range(SIMS):
            X = simulate(D, ch, rng); ind = squares(X, D.lens); cnt = int(ind.sum())
            seqs = [list(X[i, :D.lens[i]]) for i in range(D.N)] if j == 0 else None
            if j == 0:
                rev = squares(np.array([np.pad(r_[::-1], (0, X.shape[1] - len(r_)), constant_values=-1) for r_ in seqs], np.int8), D.lens)
                revok = bool(np.array_equal(rev, ind))
            k = max(0, tgt - cnt)
            sq = [None] * D.N; _, done = plant_count(X, D, ind, k, rnd); call += called((cnt + done) / D.N, S0, S)
            _, d2 = plant_count(X, D, ind, k25, rnd); info += called((cnt + d2) / D.N, S0, S)
            tailonly += int(np.sum(np.delete(S, j) >= S[j])) <= TAIL
        sc = sum(called(S[j], S0, np.delete(S, j)) for j in range(SIMS)); tail_rate = tailonly
        realrev = reversal_real(D)
        rows += [(r, "plant", D.N, PLANTQ, call, SIMS, 800, "pass" if call >= 800 else "FAIL"),
                 (r, "scramble", D.N, PLANTQ, sc, SIMS, 20, "pass" if sc <= 20 else "FAIL"),
                 (r, "reversal-sim", D.N, "", int(revok), 1, 1, "pass" if revok else "FAIL"),
                 (r, "reversal-ms", D.N, "", int(realrev), 1, 1, "pass" if realrev else "FAIL"),
                 (r, "plant-add25-info", D.N, PLANTQ, info, SIMS, "", "info"), (r, "tail-only-info", D.N, "", tail_rate, SIMS, "", "info"),
                 (r, "null-S0", D.N, "", f"{S0:.6f}", SIMS, "", "info"), (r, "null-sd", D.N, "", f"{S.std():.6f}", SIMS, "", "info")]
        for row in rows[-8:]: print(*row)
    with open(out / "gates.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["reading", "gate", "tokens", "bar_Q", "calls", "copies", "bar", "result"]); w.writerows(rows)


def plant_count(X, D, ind, k, rnd):
    """Count-only plant: choose k square-free tokens that can take a distinct-glyph chunk and verify the doubled token has a square."""
    free = [i for i in range(D.N) if not ind[i] and D.lens[i] >= 2]; rnd.shuffle(free); done = 0
    for i in free:
        if done >= k: break
        s = list(X[i, :D.lens[i]])
        for _ in range(20):
            c = rnd.choice((2, 3))
            if len(s) < c: continue
            a = rnd.randrange(len(s) - c + 1); x = s[a:a + c]
            if len(set(x)) > 1:
                assert has_square(s[:a + c] + x + s[a + c:]); done += 1; break
    return None, done


def reversal_real(D):
    rev = np.array([np.pad(np.array(s[::-1]), (0, D.X.shape[1] - len(s)), constant_values=-1) for s in D.seqs], np.int8)
    return bool(np.array_equal(squares(rev, D.lens), squares(D.X, D.lens)))


def timm_texts():
    return [(f.name[:-7], gzip.open(f, "rt").read().split()) for f in sorted((HERE.parent / "results/t795/texts").glob("seed*.txt.gz"))]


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


def control_one(name, words, tok, plantcopies):
    D = Data([(w, "all", None) for w in words], tok); ch = fit(D); S, _ = null_S(D, ch, f"ctl:{name}"); S0 = float(S.mean())
    real = float(squares(D.X, D.lens).mean()); c = called(real, S0, S)
    row = {"control": name, "tokens": D.N, "S": f"{real:.5f}", "S0": f"{S0:.5f}", "Q": f"{real / S0:.3f}", "tail": int(np.sum(S >= real)), "called": int(c)}
    if plantcopies:
        ind = squares(D.X, D.lens); cnt = int(ind.sum()); tgt = target_count(S0, D.N); rnd = prand(f"ctlplant:{name}"); calls = 0
        for _ in range(SIMS):
            _, done = plant_count(D.X, D, ind, max(0, tgt - cnt), rnd); calls += called((cnt + done) / D.N, S0, S)
        row["plant_calls"] = calls
    return row


def cmd_controls(M, out, repo, dl, part):
    k, n = (int(x) for x in part.split("/")) if part else (0, 1)
    items = [("timm:" + nm, ws, TOK.findall, False) for nm, ws in timm_texts()] + [("latin", latin_words(dl), list, True)]
    rows = [control_one(nm, ws, tok, pl) for i, (nm, ws, tok, pl) in enumerate(items) if i % n == k]
    for r in rows: print(r)
    with open(out / f"controls_part{k}of{n}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["control", "tokens", "S", "S0", "Q", "tail", "called", "plant_calls"]); w.writeheader(); w.writerows(rows)


def cmd_merge(out):
    rows = []
    for f in sorted(out.glob("controls_part*.csv")): rows += list(csv.DictReader(open(f)))
    res = []
    for r in rows:
        if r["control"].startswith("timm:"): res.append((r["control"], r["tokens"], r["S"], r["S0"], r["Q"], r["tail"], "pass" if r["called"] == "0" else "FAIL"))
        else:
            res.append(("latin", r["tokens"], r["S"], r["S0"], r["Q"], r["tail"], "pass" if r["called"] == "0" else "FAIL"))
            res.append(("latin-plant", r["tokens"], "", "", "", r["plant_calls"], "pass" if int(r["plant_calls"]) >= 800 else "FAIL"))
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["control", "tokens", "S", "S0", "Q", "tail_or_calls", "result"]); w.writerows(res)
    print(len(res), "rows;", "all pass" if all(r[-1] == "pass" for r in res) else "FAIL", [r[0] for r in res if r[-1] != "pass"])


def cmd_score(M, out, repo):
    if (KEEP / "plan.sha256").read_text().split()[0] != hashlib.sha256((KEEP / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for need in ("gates.csv", "controls.csv"):
        if not (out / need).exists(): raise SystemExit(f"{need} missing")
    bad = [r for r in csv.DictReader(open(out / "gates.csv")) if r["result"] not in ("pass", "info")] + [r for r in csv.DictReader(open(out / "controls.csv")) if r["result"] != "pass"]
    if bad: raise SystemExit(f"gates or controls failed, no manuscript S computed: {bad}")
    rows, beside = [], []
    def one(label, D, order=1, tags=True):
        ch = fit(D, order); subs = [D.lang == "A", D.lang == "B"] if tags else []
        S, sub = null_S(D, ch, f"null:{label}:{order}" if order == 2 or label not in READINGS else f"null:{label}", subs)
        ind = squares(D.X, D.lens); real = float(ind.mean()); S0 = float(S.mean()); res = {"set": label if order == 1 else f"{label}-order2", "tokens": D.N, "S": real, "S0": S0, "Q": real / S0, "tail": int(np.sum(S >= real)), "called": int(called(real, S0, S))}
        extra = []
        if tags:
            for k, nm in enumerate("AB"):
                m = subs[k]; extra.append({"set": f"{label}-lang{nm}" if order == 1 else f"{label}-order2-lang{nm}", "tokens": int(m.sum()), "S": float(ind[m].mean()), "S0": float(sub[:, k].mean()), "Q": float(ind[m].mean() / sub[:, k].mean()), "tail": int(np.sum(sub[:, k] >= ind[m].mean())), "called": ""})
        return res, extra, ind, ch
    for r, D in M.items():
        res, extra, ind, ch = one(r, D); rows.append(res); beside += extra
        rng = nrng(f"types:{r}"); f = D.first; st = []
        rng2 = nrng(f"null:{r}")
        for j in range(SIMS): st.append(squares(simulate(D, ch, rng2), D.lens)[f].mean())
        st = np.array(st); beside.append({"set": f"{r}-types", "tokens": int(f.sum()), "S": float(ind[f].mean()), "S0": float(st.mean()), "Q": float(ind[f].mean() / st.mean()), "tail": int(np.sum(st >= ind[f].mean())), "called": ""})
        res2, extra2, *_ = one(r, D, 2); beside += [res2] + extra2
    nb = naibbe(repo); res, _, *_ = one("naibbe", nb, tags=False); beside.append(res)
    cols = ["set", "tokens", "S", "S0", "Q", "tail", "called"]
    def fmt(v): return f"{v:.5f}" if isinstance(v, float) else v
    for fn, rs in (("scores.csv", rows), ("beside.csv", beside)):
        with open(out / fn, "w", newline="") as f:
            w = csv.writer(f); w.writerow(cols); [w.writerow([fmt(r[c]) for c in cols]) for r in rs]
    zl, it = rows
    v = ("supported" if zl["called"] and it["called"] else "refuted" if all(.90 <= t["Q"] <= 1.10 for t in rows) else "undecided")
    with open(out / "verdicts.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["finding", "verdict", "zl_Q", "zl_tail", "it_Q", "it_tail"])
        w.writerow(["T831 squares", v, f"{zl['Q']:.3f}", zl["tail"], f"{it['Q']:.3f}", it["tail"]])
    print(v); [print({k: fmt(x) for k, x in t.items()}) for t in rows + beside]


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    if step == "merge": cmd_merge(out); raise SystemExit
    if step == "controls":
        cmd_controls(None, out, repo, dl, sys.argv[5] if len(sys.argv) > 5 else ""); raise SystemExit
    M = load_ms(repo)
    {"reader": lambda: cmd_reader(M, out, repo), "gates": lambda: cmd_gates(M, out, repo), "score": lambda: cmd_score(M, out, repo)}[step]()
