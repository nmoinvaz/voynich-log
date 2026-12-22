"""T790 phrase memory: do three-word strings recur across pages beyond what each page's word pairs make? Plan: results/t790/plan.md.
Usage: t790_phrase.py IVTFF_DIR DL_DIR OUTDIR PHASE [READING]    PHASE: selftest | gate | control | score    READING: ZL3b | IT2a
gate writes counts_READING.json and gate_READING_CELL.json; it never computes the observed X.
control pours Latin Bible and Pliny into the page layouts and writes control_READING_TEXT_CELL.json.
score refuses unless plan.sha256 matches plan.md and every gate and control file of both readings exists."""
import collections, hashlib, html, json, random, re, sys, tempfile
from pathlib import Path

SEED, NRUN, RATE, NEED, K, MINW = 790, 20, .005, 16, 15, 40
FILE = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
READINGS, CELLS, TEXTS = ("ZL3b", "IT2a"), ("pooled", "A", "B"), ("bible", "pliny")


def load(path):
    lang, pages = {}, collections.OrderedDict()
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f[0-9a-z]+)>\s+<!(.*)>", raw)
        if h:
            d = dict(re.findall(r"\$(\w)=(\w+)", h[2])); lang[h[1]] = (d.get("L"), d.get("Q")); continue
        m = re.match(r"<(f[0-9a-z]+)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: pages.setdefault(m[1], []).append(w)
    return [(p, lang[p][0], ls) for p, ls in pages.items()
            if lang[p][0] in ("A", "B") and lang[p][1] != "T" and sum(map(len, ls)) >= MINW]


def above(x, bar): return x > bar


def cell(pages, c): return [p for p in pages if c == "pooled" or p[1] == c]


def stream(ls):
    s = []
    for i, l in enumerate(ls):
        if i: s.append("|")
        s += l
    return s


def euler(s, rng):
    out_e = collections.defaultdict(list)
    for a, b in zip(s, s[1:]): out_e[a].append(b)
    end = s[-1]; tree = {end: None}
    for v0 in sorted(out_e.keys() | {end}):
        if v0 in tree: continue
        nxt, v = {}, v0
        while v not in tree:
            u = rng.choice(out_e[v]); nxt[v] = u; v = u
        v = v0
        while v not in tree: tree[v] = nxt[v]; v = nxt[v]
    order = {}
    for v, lst in out_e.items():
        lst = lst[:]; rng.shuffle(lst)
        if v != end: lst.remove(tree[v]); lst.append(tree[v])
        order[v] = lst
    ptr = dict.fromkeys(order, 0); cur = s[0]; res = [cur]
    while cur in order and ptr[cur] < len(order[cur]):
        n = order[cur][ptr[cur]]; ptr[cur] += 1; res.append(n); cur = n
    assert len(res) == len(s) and res[-1] == end
    return res


def grams(s): return [tuple(s[i:i + 3]) for i in range(len(s) - 2) if "|" not in s[i:i + 3]]


def stat(streams):
    seen = collections.defaultdict(set)
    for i, s in enumerate(streams):
        for g in grams(s): seen[g].add(i)
    cross = sum(1 for s in streams for g in grams(s) if len(seen[g]) > 1)
    within = sum(v - 1 for s in streams for v in collections.Counter(grams(s)).values() if v > 1)
    return cross, within


def plant(streams, rate, rng):
    pool = [g for s in streams for g in grams(s)]; forms = rng.sample(pool, min(K, len(pool))); out = []
    for s in streams:
        s = s[:]; i = 0
        while i + 2 < len(s):
            if "|" not in s[i:i + 3] and rng.random() < rate: s[i:i + 3] = list(rng.choice(forms)); i += 3
            else: i += 1
        out.append(s)
    return out


def pct95(v):
    s = sorted(v); x = .95 * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def bases(streams, rng):
    neg = [stat([euler(s, rng) for s in streams]) for _ in range(NRUN)]
    return [n[0] for n in neg], [n[1] for n in neg]


def counts(pages):
    out = {}
    for c in CELLS:
        st = [stream(p[2]) for p in cell(pages, c)]
        out[c] = dict(pages=len(st), words=sum(len(x) - x.count("|") for x in st), slots=sum(len(grams(x)) for x in st))
    return out


def gate(pages, c):
    st = [stream(p[2]) for p in cell(pages, c)]; rng = random.Random(SEED)
    neg, neg_w = bases(st, rng); bar = pct95(neg)
    pl = [stat(plant([euler(s, rng) for s in st], RATE, rng))[0] for _ in range(NRUN)]
    det = sum(above(v, bar) for v in pl)
    return dict(bar=bar, bar_within=pct95(neg_w), neg=neg, neg_within=neg_w, planted=pl, detected=det, gate=det >= NEED)


def bible_words(dl):
    raw = (Path(dl) / "bible/Latin.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    return out


def pliny_words(dl, books=range(20, 28)):
    s = (Path(dl) / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8"); out = []
    for n, body in re.findall(r'<div type="textpart" subtype="book" n="(\d+)">(.*?)(?=<div type="textpart" subtype="book"|</body>)', s, re.S):
        if int(n) not in books: continue
        t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
        out += re.findall(r"[a-z]+", html.unescape(re.sub(r"<[^>]+>", " ", t)).lower().replace("j", "i").replace("v", "u"))
    return out


def pour(pages, words, start):
    """Each page's lines get the next words of the text, in page order from start, wrapping at the end."""
    out, k = [], start
    for p, l, ls in pages:
        lines = []
        for x in ls:
            lines.append([words[(k + j) % len(words)] for j in range(len(x))]); k += len(x)
        out.append((p, l, lines))
    return out


def control(pages, words, c):
    rng = random.Random(SEED); start = rng.randrange(len(words)); poured = pour(cell(pages, c), words, start)
    st = [stream(p[2]) for p in poured]; neg, neg_w = bases(st, rng); bar = pct95(neg); x, w = stat(st)
    return dict(start=start, words=sum(len(s) - s.count("|") for s in st), X=x, within=w, bar=bar, bar_within=pct95(neg_w), neg=neg, present=above(x, bar))


def need_files(out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"gate_{r}_{c}" for r in READINGS for c in CELLS if not (out / f"gate_{r}_{c}.json").exists()]
    miss += [f"control_{r}_{t}_{c}" for r in READINGS for t in TEXTS for c in CELLS if not (out / f"control_{r}_{t}_{c}.json").exists()]
    if miss: raise SystemExit(f"files missing: {miss}")


def score(pages, out, reading):
    res = {}
    for c in CELLS:
        st = [stream(p[2]) for p in cell(pages, c)]; x, w = stat(st)
        g = json.loads((out / f"gate_{reading}_{c}.json").read_text())
        res[c] = dict(X=x, within=w, bar=g["bar"], null_mean=sum(g["neg"]) / NRUN, bar_within=g["bar_within"], within_null_mean=sum(g["neg_within"]) / NRUN,
                      gate=g["gate"], detected=g["detected"], present=above(x, g["bar"]), within_present=above(w, g["bar_within"]))
    return res


def call(res, ctl):
    """res[reading][cell] and ctl[reading][text] (pooled controls) as dicts with gate/present flags."""
    if not all(res[r]["pooled"]["gate"] for r in READINGS): return "untestable"
    if not all(ctl[r][t] for r in READINGS for t in TEXTS): return "control-failed"
    if not res["ZL3b"]["pooled"]["present"]: return "absent"
    if not res["IT2a"]["pooled"]["present"]: return "mixed"
    held = [c for c in ("A", "B") if all(res[r][c]["gate"] and res[r][c]["present"] for r in READINGS)]
    return "phrase memory" if len(held) == 2 else "one language's" if len(held) == 1 else "mixed"


def selftest():
    s = ["a", "b", "a", "b", "|", "a", "a", "c", "a", "|", "d", "a", "b", "a", "a", "c"]
    seen = set()
    for seed in range(200):
        e = euler(s, random.Random(seed))
        assert collections.Counter(zip(s, s[1:])) == collections.Counter(zip(e, e[1:])) and e[0] == s[0] and e[-1] == s[-1]
        seen.add(tuple(e))
    assert len(seen) > 5, "draws vary"
    assert grams(["a", "b", "|", "c", "d"]) == [] and grams(["a", "b", "c", "d"]) == [("a", "b", "c"), ("b", "c", "d")]
    assert stat([list("abcd"), list("xabcy"), list("abc")]) == (3, 0) and stat([list("abcabc")]) == (0, 1)
    assert stat([list("abc"), list("abd")]) == (0, 0)
    r = random.Random(0)
    full = plant([list("abcdef"), ["a", "b", "|", "c", "d", "e"]], 1.0, r)
    assert [len(x) for x in full] == [6, 6] and full[1][2] == "|"
    assert plant([list("abcdef")], 0.0, random.Random(0)) == [list("abcdef")]
    big = plant([[f"w{i}" for i in range(450)]], 1.0, random.Random(0))[0]
    assert len({tuple(big[i:i + 3]) for i in range(0, 450, 3)}) == K
    assert pct95(list(range(21))) == 19 and above(5, 4) and not above(4, 4) and not above(3, 4)
    lay = [("p", "A", [["a", "b"], ["c"]]), ("q", "B", [["d", "e", "f"]])]
    po = pour(lay, list("uvwxy"), 3)
    assert po == [("p", "A", [["x", "y"], ["u"]]), ("q", "B", [["v", "w", "x"]])]
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "t.txt"; w = lambda n, t="": " ".join(f"x{chr(97 + i % 20)}{t}" for i in range(n)).replace("x", "k")
        f.write_text("\n".join([
            "<f1r> <! $Q=A $L=A>", f"<f1r.1,@P0> {'<%>' + w(20).replace(' ', '.')}", "<f1r.2,+P0> k[a:b]b.{cd}.ef<->gh,ij.<$>" + ".kx" * 18, "<f1r.3,@Lc> zz.zz.zz",
            "<f2r> <! $Q=T $L=A>", f"<f2r.1,@P0> {w(50).replace(' ', '.')}", "<f3r> <! $Q=A>", f"<f3r.1,@P0> {w(50).replace(' ', '.')}",
            "<f4r> <! $Q=A $L=B>", f"<f4r.1,@P0> {w(10).replace(' ', '.')}", "<f5r> <! $Q=B $L=B>", f"<f5r.1,@P0> {w(45).replace(' ', '.')}", ""]))
        got = load(f); assert [(p, l, [len(x) for x in ls]) for p, l, ls in got] == [("f1r", "A", [20, 23]), ("f5r", "B", [45])], got
        assert got[0][2][1][:6] == ["kab", "cd", "ef", "gh", "ij", "kx"], got[0][2][1][:6]
        assert [x["pages"] for x in counts(got).values()] == [2, 1, 1]
    ok = lambda **k: dict(gate=True, present=True, **k)
    res = {r: {c: ok() for c in CELLS} for r in READINGS}; ctl = {r: {t: True for t in TEXTS} for r in READINGS}
    def mk(path, v, c=None):
        rr = json.loads(json.dumps(res)); cc = json.loads(json.dumps(ctl)); rd, cl, f = path
        (rr if c is None else cc)[rd][cl][f] = v; return rr, cc
    assert call(res, ctl) == "phrase memory"
    assert call(*mk(("IT2a", "pooled", "gate"), False)) == "untestable"
    assert call(res, {**ctl, "ZL3b": {"bible": False, "pliny": True}}) == "control-failed"
    bad = json.loads(json.dumps(res)); bad["ZL3b"]["pooled"]["present"] = False
    assert call(bad, ctl) == "absent" and call(bad, {**ctl, "IT2a": {"bible": True, "pliny": False}}) == "control-failed"
    bad = json.loads(json.dumps(res)); bad["IT2a"]["pooled"]["present"] = False; assert call(bad, ctl) == "mixed"
    bad = json.loads(json.dumps(res)); bad["IT2a"]["A"]["present"] = False; assert call(bad, ctl) == "one language's"
    bad["ZL3b"]["B"]["gate"] = False; assert call(bad, ctl) == "mixed"
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[4] == "selftest": selftest(); raise SystemExit
    ivtff, dl, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "score":
        need_files(out); sc = {}; ctl = {}
        for rd in READINGS:
            sc[rd] = score(load(ivtff / FILE[rd]), out, rd)
            ctl[rd] = {t: json.loads((out / f"control_{rd}_{t}_pooled.json").read_text())["present"] for t in TEXTS}
        cl = call(sc, ctl); (out / "score.json").write_text(json.dumps(dict(cells=sc, controls=ctl, call=cl), indent=1)); print(cl, json.dumps(sc))
        raise SystemExit
    reading = sys.argv[5]; pages = load(ivtff / FILE[reading])
    if phase == "gate":
        cn = counts(pages); (out / f"counts_{reading}.json").write_text(json.dumps(cn, indent=1)); print(reading, json.dumps(cn))
        for c in CELLS:
            g = gate(pages, c); (out / f"gate_{reading}_{c}.json").write_text(json.dumps(g, indent=1))
            print(reading, c, "bar", round(g["bar"], 1), "detected", g["detected"], "gate", g["gate"], flush=True)
    elif phase == "control":
        W = dict(bible=bible_words(dl), pliny=pliny_words(dl))
        for t in TEXTS:
            for c in CELLS:
                x = control(pages, W[t], c); (out / f"control_{reading}_{t}_{c}.json").write_text(json.dumps(x, indent=1))
                print(reading, t, c, "words", x["words"], "X", x["X"], "bar", round(x["bar"], 1), "present", x["present"], flush=True)
