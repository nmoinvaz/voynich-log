"""T1165: independent recount of T575 (topic breaks at B's paragraph starts). Standard library only.
Usage: t1165_recount.py DL OUT STAGE   with STAGE in layout | judged | reps | toggles | explore
Writes OUT/<stage>.json. Does not import or run any T575/T556 script."""
import html, json, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
N = 30
NULL_DRAWS, NULL_SEED = 10000, 453
SEEDS, SEED0 = 20, 575
MERGE = str.maketrans("kyz", "cis")

DEFAULT = dict(comma=True, gap="split", brk="first", brace="keep", at_start=True, words="az",
               marker="@+*=~&", log="2", p="plus1", stream="sample", norm="jv", scale=True)


def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def conv_of(**kw):
    c = dict(DEFAULT); c.update(kw); return c


def read_zl(path, c):
    """pages (name, attrs, [paragraph [line [word glyph-tuple]]]) for $L=B pages."""
    attrs, order, rows = {}, [], []
    mk = "[" + re.escape(c["marker"]) + "]?"
    locus = re.compile(r"<(f\d+[rv]\d?)\.(\d+)," + mk + r"P\w?>\s*(.*)")
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            attrs[h[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", raw)); continue
        m = locus.match(raw)
        if not m: continue
        mark = re.match(r"<f\d+[rv]\d?\.\d+,(.)", raw)[1]
        t = m[3]
        if c["brk"] == "first": t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        else: t = re.sub(r"\[([^:\]]*):([^\]]*)\]", r"\2", t)
        t = t.replace("<->", "." if c["gap"] == "split" else "")
        start = "<%>" in t or (c["at_start"] and mark == "@")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if c["brace"] == "keep" else "", t)
        if c["comma"]: t = t.replace(",", ".")
        pat = r"[a-z]+" if c["words"] == "az" else r"[^\s]+"
        w = [tuple(TOK.findall(x)) if c["words"] == "az" else tuple(x) for x in t.split(".") if re.fullmatch(pat, x)]
        if w and attrs.get(m[1], {}).get("L") == "B":
            rows.append((m[1], w, start))
    pages, last = [], None
    for pg, w, st in rows:
        if pg != last: pages.append((pg, attrs[pg], [])); last = pg
        paras = pages[-1][2]
        if st or not paras: paras.append([])
        paras[-1].append(w)
    return pages


def mean_len(ws): return sum(map(len, ws)) / len(ws)


def skeleton(T):
    out = []
    for paras in T:
        sk = []
        for para in paras:
            body = para[:-1] if len(para) > 1 else para
            sk.append((sum(len(l) for l in para), sum(sum(map(len, l)) for l in body) / len(body)))
        out.append(sk)
    return out


def wrap_into(stream, skel, scale):
    T, i = [], 0
    for sk in skel:
        if i + sum(n for n, _ in sk) > len(stream): break
        pg = []
        for n, w in sk:
            lines, cur, cl = [], [], 0
            for x in stream[i:i + n]:
                if cur and cl + len(x) > w * scale: lines.append(cur); cur, cl = [], 0
                cur.append(x); cl += len(x)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T


def jsd(a, b, log="2"):
    na, nb, d = sum(a.values()), sum(b.values()), 0.0
    lg = math.log2 if log == "2" else math.log
    for k in sorted(a.keys() | b.keys()):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * lg(p / m) if p else 0) + (q * lg(q / m) if q else 0)
    return d / 2


def flat(lines): return [g for ln in lines for w in ln for g in w]


def pairs(T, c=None):
    """[(page index, 'across'|'within', JSD)]"""
    lg = (c or DEFAULT)["log"]; out = []
    def add(pg, kind, left, right):
        if len(left) >= N and len(right) >= N:
            out.append((pg, kind, jsd(Counter(left[-N:]), Counter(right[:N]), lg)))
    for pg, paras in enumerate(T):
        for i, p in enumerate(paras):
            if len(p) < 3: continue
            if i and len(paras[i - 1]) >= 3: add(pg, "across", flat(paras[i - 1][1:]), flat(p[1:]))
            for a in range(1, len(p) - 2): add(pg, "within", flat(p[1:a + 1]), flat(p[a + 2:]))
    return out


def effect(rows):
    ac = [d for _, k, d in rows if k == "across"]; wi = [d for _, k, d in rows if k == "within"]
    return {"across": len(ac), "within": len(wi), "m": sum(ac) / len(ac), "o": sum(wi) / len(wi),
            "diff": sum(ac) / len(ac) - sum(wi) / len(wi)}


def null_p(rows, draws=NULL_DRAWS, seed=NULL_SEED, c=None):
    """Labels shuffled within page; one-sided share of draws with across-minus-within at or above observed."""
    c = c or DEFAULT
    e = effect(rows); k, n = e["across"], len(rows)
    groups = {}
    for i, (pg, _, _) in enumerate(rows): groups.setdefault(pg, []).append(i)
    mixed, fixed = [], 0.0
    for g in groups.values():
        v = [rows[i][2] for i in g]; cnt = sum(rows[i][1] == "across" for i in g)
        if cnt == len(v): fixed += sum(v)
        elif cnt: mixed.append((v, cnt))
    obs = sum(d for _, kind, d in rows if kind == "across"); rnd = random.Random(seed); hit = 0
    if c["stream"] == "sample":
        for _ in range(draws):
            if fixed + sum(sum(rnd.sample(v, cnt)) for v, cnt in mixed) >= obs - 1e-12: hit += 1
    else:
        for _ in range(draws):
            s = fixed
            for v, cnt in mixed:
                w = v[:]; rnd.shuffle(w); s += sum(w[:cnt])
            if s >= obs - 1e-12: hit += 1
    e["p"] = (1 + hit) / (draws + 1) if c["p"] == "plus1" else hit / draws
    e["hit"] = hit
    return e


def score(T, draws=NULL_DRAWS, c=None):
    r = null_p(pairs(T, c), draws, NULL_SEED, c) if draws else effect(pairs(T, c))
    return r


class Latin:
    def __init__(self, xml, c):
        t = Path(xml).read_text(encoding="utf-8")
        ms = list(re.finditer(r"<div id='([^']+)' type='chapter'>", t))
        self.books = len(re.findall(r"type='book'", t))
        self.verses = len(re.findall(r"<seg(?:\s[^>]*)?type='verse'", t)) or len(re.findall(r"<seg[ >]", t))
        self.c = c; chap = []
        for i, m in enumerate(ms):
            piece = t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)]
            ws = []
            for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", piece, flags=re.S): ws += self.words(seg)
            chap.append((m[1], ws))
        fileorder = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", t, flags=re.S):
            fileorder += self.words(seg)
            if len(fileorder) >= 60000: break
        allw = [w for _, ws in chap for w in ws]
        self.parse_ok = allw[:60000] == fileorder[:60000]
        self.latin = self.clean(allw[:60000])
        self.C = [(cid, self.clean(ws)) for cid, ws in chap]
        self.book = [cid.split(".")[1] for cid, _ in self.C]

    @staticmethod
    def words(seg):
        ws, cur = [], []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM": cur.append(ch)
            elif cur: ws.append("".join(cur)); cur = []
        if cur: ws.append("".join(cur))
        return ws

    def norm(self, w):
        w = w.lower()
        if self.c["norm"] == "jv": w = w.replace("j", "i").replace("v", "u")
        return re.sub(r"[^a-z]", "", w)

    def clean(self, ws):
        return [tuple(w) for w in (self.norm(x).translate(MERGE) for x in ws) if w]


class Ctx:
    def __init__(self, dl, c=None):
        self.c = c or DEFAULT
        self.pages = read_zl(Path(dl) / "ivtff/ZL3b-n.txt", self.c)
        self.T = [p[2] for p in self.pages]
        self.sk = skeleton(self.T)
        self.names = [p[0] for p in self.pages]
        self.need = sum(n for pg in self.sk for n, _ in pg)
        self.L = Latin(Path(dl) / "bible/Latin.xml", self.c)
        wl = [w for pg in self.T for para in pg for ln in para for w in ln]
        self.scale = mean_len(self.L.latin[:20000]) / mean_len(wl) if self.c["scale"] else 1.0

    def layout(self, stream): return wrap_into(stream, self.sk, self.scale)

    def stream_a(self, s, rep=0):
        o = 30000 if s == 0 and rep == 0 else random.Random(SEED0 + s + 1000 * rep).randrange(0, len(self.L.latin) - self.need + 1)
        return self.L.latin[o:o + self.need], {"offset": o}

    def stream_b(self, s, rep=0):
        rnd = random.Random(SEED0 + s + 1000 * rep); C = self.L.C
        paras = [(i, j, n) for i, pg in enumerate(self.sk) for j, (n, _) in enumerate(pg)]
        free = set(range(len(C))); pick = {}
        for i, j, n in sorted(paras, key=lambda x: (-x[2], x[0], x[1])):
            ok = sorted(k for k in free if len(C[k][1]) >= n)
            k = rnd.choice(ok); free.discard(k); pick[i, j] = k
        out = [w for i, pg in enumerate(self.sk) for j, (n, _) in enumerate(pg) for w in C[pick[i, j]][1][:n]]
        return out, {"books": len({self.L.book[k] for k in pick.values()})}

    def stream_b2(self, s, rep=0):
        rnd = random.Random(SEED0 + 1000 + s + 1000 * rep); C = self.L.C; book = self.L.book
        books = sorted(set(book)); free = set(range(len(C))); pick = {}; fall = 0
        for i, pg in enumerate(self.sk):
            cand = [b for b in books if sum(1 for q in free if book[q] == b) >= len(pg)]
            b = rnd.choice(cand) if cand else None
            for j, (n, _) in sorted(enumerate(pg), key=lambda x: -x[1][0]):
                ok = sorted(q for q in free if book[q] == b and len(C[q][1]) >= n) if b else []
                if not ok: ok = sorted(q for q in free if len(C[q][1]) >= n); fall += 1
                q = rnd.choice(ok); free.discard(q); pick[i, j] = q
        out = [w for i, pg in enumerate(self.sk) for j, (n, _) in enumerate(pg) for w in C[pick[i, j]][1][:n]]
        return out, {"fallback": fall}

    def arm(self, name, s, rep=0, draws=NULL_DRAWS):
        st, info = getattr(self, "stream_" + name)(s, rep)
        r = score(self.layout(st), draws, self.c); r.update(info); r["seed"] = s; r["arm"] = name
        return r


def pct(xs, q):
    v = sorted(xs); k = (len(v) - 1) * q; f = int(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def layout_facts(x):
    sizes = [sum(len(l) for l in para) for pg in x.T for para in pg]
    s = sorted(sizes); n = len(s)
    return {"pages": len(x.T), "paragraphs": n, "tokens": sum(sizes), "median": (s[(n - 1) // 2] + s[n // 2]) / 2, "max": s[-1],
            "need": x.need, "chapters": len(x.L.C), "books": x.L.books, "verses": x.L.verses, "latin_words": len(x.L.latin),
            "parse_ok": x.L.parse_ok, "scale": x.scale}


def main():
    lower_priority()
    dl, out, stage = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    x = Ctx(dl); res = {"stage": stage}
    if stage == "layout":
        res["layout"] = layout_facts(x)
        res["voynich"] = score(x.T)
        res["pages"] = x.names
        res["sections"] = {}
        for sec in sorted({p[1].get("I") for p in x.pages}):
            idx = [i for i, p in enumerate(x.pages) if p[1].get("I") == sec]
            T = [x.T[i] for i in idx]
            res["sections"][sec] = dict(score(T), pages=len(idx))
    elif stage == "judged":
        res["arms"] = {a: [x.arm(a, s) for s in range(SEEDS)] for a in ("a", "b")}
    elif stage == "explore":
        res["arms"] = {"b2": [x.arm("b2", s) for s in range(SEEDS)]}
    elif stage == "reps":
        R = int(sys.argv[4]) if len(sys.argv) > 4 else 40
        res["reps"] = {a: [[x.arm(a, s, r, 0)["diff"] for s in range(SEEDS)] for r in range(1, R + 1)] for a in ("a", "b")}
    elif stage == "toggles":
        base = Ctx(dl); res["toggles"] = {}
        alts = [dict(), dict(at_start=False), dict(words="any"), dict(brace="drop"), dict(gap="glue"), dict(comma=False),
                dict(brk="second"), dict(log="e"), dict(norm="none"), dict(scale=False), dict(stream="shuffle"), dict(p="hit")]
        for alt in alts:
            c = conv_of(**alt); y = Ctx(dl, c)
            e = {"layout": layout_facts(y), "voynich": score(y.T, 10000, c)}
            e["a0"] = y.arm("a", 0, 0, 10000) if not alt.get("p") and not alt.get("stream") else None
            res["toggles"][json.dumps(alt)] = e
    (out / (stage + ".json")).write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
