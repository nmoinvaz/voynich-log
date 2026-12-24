"""T1725: independent recount of T966 (two-pass letter scramble and the one-edit trait).
Usage: t1725_recount.py REPO BIBLES WORK DL OUT MODE [SHARD NSHARD]
MODE: gate | arms | report. Run from REPO as in the archive's run pattern."""
import csv, html, itertools, json, math, random, re, statistics, sys, unicodedata
from collections import Counter
from pathlib import Path

REPO, BIB, WORK, DL, OUT, MODE = sys.argv[1:7]
SHARD, NSHARD = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (0, 1)
sys.path.insert(0, WORK)
import mx, vx  # noqa: E402
import scorecard as sc  # noqa: E402
mx.setup(REPO, DL)
OUT = Path(OUT); OUT.mkdir(parents=True, exist_ok=True)
SEEDS = range(10)
BIBLES = ["Latin", "Italian", "German"]
CELLS = [(t, L) for t in BIBLES for L in "AB"]
CORE = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types"]
ALL13 = CORE + ["linestart", "firstline", "shorten", "fill"]
TARGET = json.load(open(Path(WORK).parent / "results/scorecard_targets.json"))
TARGET = {L: {k: (tuple(v) if isinstance(v, list) else v) for k, v in d.items()} for L, d in TARGET.items()}


# ---------- loader and layout ----------
def bible(name):
    raw = (Path(BIB) / f"{name}.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM": cur.append(ch)
            elif cur: words.append(tuple(cur)); cur = []
        if cur: words.append(tuple(cur))
        if len(words) >= 60000: break
    return words


def mean_len(ws): return sum(map(len, ws)) / len(ws)


def wrap(stream, skel, scale):
    """Own greedy wrap of a stream into the skeleton's paragraphs."""
    T, i = [], 0
    for sk in skel:
        if i + sum(n for n, _ in sk) > len(stream): break
        page = []
        for n, width in sk:
            lines, cur, used = [], [], 0
            for w in stream[i:i + n]:
                if cur and used + len(w) > width * scale: lines.append(cur); cur, used = [], 0
                cur.append(w); used += len(w)
            lines.append(cur); page.append(lines); i += n
        T.append(page)
    return T


_CACHE = {}


def voy(L):
    if L not in _CACHE:
        V = sc.structure(L); _CACHE[L] = (sc.skeleton(V), mean_len(sc.words(V)), V)
    return _CACHE[L]


_BIBLE = {}


def stream(text, L):
    if text not in _BIBLE:
        _BIBLE[text] = [tuple(vx.glyphs(w)) for w in vx.timm()] if text == "Timm" else bible(text)
    s = _BIBLE[text]
    s = s[30000:] if (L == "B" and text != "Timm") else s
    return s


def layout(text, L):
    sk, vm, _ = voy(L); s = stream(text, L)
    return wrap(s, sk, mean_len(s[:20000]) / vm)


def alphabet(text): return sorted({c for w in _BIBLE[text] for c in w})


# ---------- keys and passes ----------
def make_keys(kind, level, n, alpha, rnd):
    def perm():
        p = alpha[:]; rnd.shuffle(p); return dict(zip(alpha, p))
    if kind == "disk":
        A = [perm() for _ in range(4)]; return [("sub", A[rnd.randrange(4)]) for _ in range(n)]
    if kind == "swap":
        cur = perm(); out = [("sub", cur)]
        for _ in range(n - 1):
            cur = dict(cur); a, b = rnd.sample(alpha, 2); cur[a], cur[b] = cur[b], cur[a]; out.append(("sub", cur))
        return out
    if kind == "full": return [("sub", perm()) for _ in range(n)]
    if kind == "fixed": p = perm(); return [("sub", p)] * n
    if kind == "sort": return [("sort", perm()) for _ in range(n)]
    if kind == "fixedsort": p = perm(); return [("sort", p)] * n
    if kind == "turn": return [("rot", rnd.randint(1, 3)) for _ in range(n)]
    raise ValueError(kind)


def key_rng(level, kind, text, L, seed): return random.Random(f"1725:{level}:{kind}:{text}:{L}:{seed}")


def apply(key, w):
    t, d = key
    if t == "sub": return tuple(d[c] for c in w)
    if t == "sort": return tuple(sorted(w, key=d.__getitem__))
    k = d % len(w) if w else 0
    return w[k:] + w[:k]


def n_lines(T): return sum(len(para) for pg in T for para in pg)


def line_pass(T, keys):
    it = iter(keys)
    return [[[[apply(k, w) for w in ln] for ln in para for k in [next(it)]] for para in pg] for pg in T]


def page_pass(T, keys):
    return [[[[apply(k, w) for w in ln] for ln in para] for para in pg] for pg, k in zip(T, keys)]


def build(T, text, L, seed, lk, pk):
    """T plain layout -> scrambled layout for line kind lk then page kind pk."""
    al = alphabet(text)
    if lk: T = line_pass(T, make_keys(lk, "line", n_lines(T), al, key_rng("line", lk, text, L, seed)))
    if pk: T = page_pass(T, make_keys(pk, "page", len(T), al, key_rng("page", pk, text, L, seed)))
    return T


ARMS = {"plain": (None, None), "line sort": ("sort", None), "line full": ("full", None), "page swap": (None, "swap"),
        "page disk": (None, "disk"), "disk+swap": ("disk", "swap"), "disk+disk": ("disk", "disk"),
        "disk+sort": ("disk", "sort"), "sort+swap": ("sort", "swap"), "sort+disk": ("sort", "disk"),
        "turn+swap": ("turn", "swap"), "turn+disk": ("turn", "disk"), "fixed key": ("fixed", None),
        "fixed sort": ("fixedsort", None)}
TWO = ["disk+swap", "disk+disk", "disk+sort", "sort+swap", "sort+disk", "turn+swap", "turn+disk"]
CLAIM = ["plain", "line sort", "page swap", "page disk", "line full", "sort+swap", "sort+disk"]


# ---------- traits ----------
def toks(T): return [w for pg in T for para in pg for ln in para for w in ln]


def oneedit(T):
    c = Counter(toks(T)[:10000]); types = list(c); S = set(types)
    sub, dele = {}, set()
    for u in types:
        for i in range(len(u)):
            sub.setdefault((u[:i], u[i + 1:]), []).append(u); dele.add(u[:i] + u[i + 1:])
    sharing = {u for v in sub.values() if len(v) >= 2 for u in v}
    def has(t):
        return t in sharing or t in dele or any(t[:i] + t[i + 1:] in S for i in range(len(t)))
    ts = [w for w in types if c[w] >= 2]
    return sum(has(w) for w in ts) / len(ts)


def oneedit_slow(T):
    c = Counter(toks(T)[:10000]); types = list(c); ts = [w for w in types if c[w] >= 2]
    def off(a, b):
        if a == b or abs(len(a) - len(b)) > 1: return False
        if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
        s, l = (a, b) if len(a) < len(b) else (b, a)
        return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
    return sum(any(off(w, u) for u in types) for w in ts) / len(ts)


_F = {}


def f(c, d):
    k = (c, d)
    if k not in _F: _F[k] = c * math.log2(2 * c / (c + d)) if d else float(c)
    return _F[k]


def midranks(x):
    o = sorted(range(len(x)), key=x.__getitem__); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    n = len(a); ma, mb = math.fsum(a) / n, math.fsum(b) / n
    num = math.fsum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(math.fsum((x - ma) ** 2 for x in a) * math.fsum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def drift_own(pages, reps=200):
    n = len(pages); C = [Counter(p) for p in pages]; tot = len(pages[0])
    assert all(len(p) == tot for p in pages)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]; d = []
    for i, j in pairs:
        a, b = C[i], C[j]
        if len(a) > len(b): a, b, sw = b, a, True
        else: sw = False
        terms, sa, sb = [], 0, 0
        for w, x in a.items():
            y = b.get(w)
            if y: terms.append(f(x, y) + f(y, x)); sa += x; sb += y
        terms.append(tot - sa); terms.append(tot - sb)
        d.append(math.fsum(terms) / (2 * tot))
    if len(set(d)) == 1: return 0.0, 1.0
    rd = midranks(d); N = len(pairs)
    def rho(dist):
        cnt = Counter(dist); cum = 0; mr = {}
        for v in sorted(cnt): mr[v] = cum + (cnt[v] + 1) / 2; cum += cnt[v]
        return pearson(rd, [mr[v] for v in dist])
    real = rho([j - i for i, j in pairs]); rnd = random.Random(6); hits = 0
    for _ in range(reps):
        perm = list(range(n)); rnd.shuffle(perm); hits += rho([abs(perm[j] - perm[i]) for i, j in pairs]) >= real
    return real, (1 + hits) / (reps + 1)


def drifts(v): return v[0] >= .1 and v[1] < .01


def types_(T):
    w = toks(T); return len(set(w[:10000])) * 10000 / min(10000, len(w))


def det_of(T):
    e = sc.edge(T)
    return {"edge": e, "R": e / sc.within(T), "oneedit": oneedit(T), "halves": sc.halves(T),
            "drift": drift_own(sc.equal_pages(T)), "types": types_(T)}


def score(T, seed, full=False, det=None):
    """Nine core traits (plus linestart when full). det: cached deterministic values."""
    rnd = random.Random(seed)
    if det is None: det = det_of(T)
    r = {"edge": det["edge"], "R": det["R"], "reset": sc.reset(T, rnd), "wordmi": sc.word_mi(T, rnd), "near": sc.near(T, rnd),
         "oneedit": det["oneedit"], "halves": det["halves"], "drift": det["drift"], "types": det["types"]}
    r["firstline"], r["shorten"], r["fill"] = sc.firstline(T), sc.shorten(T), sc.fill(T)
    if full: r["linestart"] = sc.linestart(T)
    return r


def match(k, v, t, edge):
    if k in ("R", "reset") and edge < .02: return False
    if k == "drift": return drifts(v) == drifts(t)
    return abs(v - t) <= max(.25 * abs(t), sc.FLOOR[k])


def band_lo(L): return TARGET[L]["oneedit"] - max(.25 * TARGET[L]["oneedit"], sc.FLOOR["oneedit"])


HEAD = ["arm", "text", "layout", "seed"] + ALL13 + ["driftp", "words", "m_" + "core_missed"] + ["m_" + k for k in ALL13]


def row(arm, text, L, seed, r, words):
    tg = TARGET[L]; ed = r["edge"]
    m = {k: int(match(k, r[k], tg[k], ed)) for k in ALL13 if k in r}
    d = r["drift"]
    miss = sum(1 - m[k] for k in CORE)
    return [arm, text, L, seed] + [(repr(d[0]) if k == "drift" else repr(r[k])) if k in r else "" for k in ALL13] + \
           [repr(d[1]), words, miss] + [m.get(k, "") for k in ALL13]


def write(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(HEAD); w.writerows(rows)


def cells_for_shard():
    return [c for i, c in enumerate(CELLS + [("Timm", "A"), ("Timm", "B")]) if i % NSHARD == SHARD]


def score_cell(text, L, arms, full_arms=()):
    rows, Tp = [], layout(text, L); words = len(toks(Tp)); detp = None
    for arm in arms:
        lk, pk = ARMS[arm]
        for seed in SEEDS:
            T = Tp if (arm == "plain" or text == "Timm") else build(Tp, text, L, seed, lk, pk)
            det = None
            if arm == "plain" or text == "Timm":
                if detp is None: detp = det_of(Tp)
                det = detp
            r = score(T, seed, full=arm in full_arms or text == "Timm", det=det)
            if "linestart" not in r and (arm == "plain" or text == "Timm"): r["linestart"] = sc.linestart(Tp)
            rows.append(row(arm if text != "Timm" else "Timm", text, L, seed, r, len(toks(T))))
    return rows


# ---------- modes ----------
def gate():
    out, checks = [], []
    def chk(name, result, ok): checks.append([name, result, int(ok)]); print(name, result, ok, flush=True)
    if SHARD:
        return gate_scores()
    # 1 loader: braces and word totals
    for t in BIBLES:
        raw = (Path(BIB) / f"{t}.xml").read_text(encoding="utf-8")
        segs = re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S)
        nb = sum(("{" in s) for s in segs); w = bible(t)
        chk(f"{t} stream words, segs with braces", f"{len(w)} words; {nb} of {len(segs)} segs", len(w) >= 53000)
    # 2 planted one-edit toy
    toy = [[[[("a", "b"), ("a", "b"), ("a", "c"), ("a", "c"), ("x", "y", "z"), ("x", "y", "z"), ("x", "y"), ("x", "y"), ("q",), ("q",),
              ("k", "k", "k"), ("k", "k", "k"), ("m", "n", "p"), ("m", "n", "p")]]]]
    # types >=2: ab,ac,xyz,xy,q,kkk,mnp; ab-ac yes; xyz-xy yes; q: no 1-edit neighbor among types? q vs ab (len2, no); kkk no; mnp no
    chk("planted one-edit toy (hand count 4 of 7)", f"{oneedit(toy):.6f}", abs(oneedit(toy) - 4 / 7) < 1e-12)
    # 3 fast one-edit equals brute force on real text
    Lp = layout("Latin", "A"); chk("oneedit equals brute force (Latin A plain)", f"{oneedit(Lp):.6f} {oneedit_slow(Lp):.6f}", oneedit(Lp) == oneedit_slow(Lp))
    # 4 Voynich one-edit
    for L in "AB":
        v = oneedit(voy(L)[2]); chk(f"Voynich {L} one-edit (published {TARGET[L]['oneedit']:.4f})", f"{v:.4f}", abs(v - TARGET[L]["oneedit"]) <= 5e-5)
    # 5 wrap equals scorecard.wrap_into
    for t in BIBLES + ["Timm"]:
        for L in "AB":
            sk, vm, _ = voy(L); s = stream(t, L); a = wrap(s, sk, mean_len(s[:20000]) / vm); b = sc.wrap_into(s, sk, mean_len(s[:20000]) / vm)
            chk(f"own wrap equals wrap_into {t} {L}", f"{len(toks(a))} words", a == b)
    tgt = {("Latin", "A"): 11194, ("Latin", "B"): 22996, ("Italian", "A"): 11194, ("Italian", "B"): 22996, ("German", "A"): 11194,
           ("German", "B"): 22996, ("Timm", "A"): 10777, ("Timm", "B"): 10495}
    got = {(t, L): len(toks(layout(t, L))) for t in BIBLES + ["Timm"] for L in "AB"}
    chk("words per layout equal T963 gate line", " ".join(f"{t} {L} {n}" for (t, L), n in got.items()), got == tgt)
    # identity checks on text
    ok2 = ok3 = n2 = n3 = 0
    for t in BIBLES:
        for L in "AB":
            Tp = layout(t, L); al = alphabet(t); nl = n_lines(Tp)
            for seed in SEEDS:
                for pk in ("disk", "swap"):
                    lk = make_keys("full", "line", nl, al, key_rng("line", "full", t, L, seed)); pkk = make_keys(pk, "page", len(Tp), al, key_rng("page", pk, t, L, seed))
                    two = page_pass(line_pass(Tp, lk), pkk)
                    it = iter(lk); comp = []
                    for pg, pkey in zip(Tp, pkk):
                        pg2 = []
                        for para in pg:
                            lines = []
                            for ln in para:
                                k = next(it)[1]; g = pkey[1]; cm = ("sub", {a: g[k[a]] for a in k}); lines.append([apply(cm, w) for w in ln])
                            pg2.append(lines)
                        comp.append(pg2)
                    n2 += 1; ok2 += two == comp
                a = build(Tp, t, L, seed, "turn", "sort"); b = build(Tp, t, L, seed, None, "sort"); n3 += 1; ok3 += a == b
    chk("full line key plus page key is the composed line key", f"{ok2} of {n2}", ok2 == n2)
    chk("line turn then page sort is page sort", f"{ok3} of {n3}", ok3 == n3)
    with open(OUT / "gate_checks_0.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(["check", "result", "pass"]); w.writerows(checks)
    gate_scores()


def gate_scores():
    rows = []
    for t, L in cells_for_shard():
        rows += score_cell(t, L, ["plain"] if t == "Timm" else ["plain", "fixed key"], full_arms=("plain", "fixed key"))
    write(OUT / f"gate_rows_{SHARD}.csv", rows)


def arms():
    rows = []
    for t, L in cells_for_shard():
        if t == "Timm": continue
        rows += score_cell(t, L, [a for a in ARMS if a not in ("plain", "fixed key")] + ["plain"], full_arms=tuple(ARMS))
        print("done", t, L, flush=True)
    write(OUT / f"arms_rows_{SHARD}.csv", rows)


if __name__ == "__main__":
    if MODE == "gate": gate()
    elif MODE == "arms": arms()
    else: raise SystemExit("mode: gate | arms")
