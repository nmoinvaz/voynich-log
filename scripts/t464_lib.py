"""T464 shared pieces: ZL3b label/ring/running-text loaders, hapax measures, and a reimplementation of the
Timm & Schinner self-citation generator. Import after vx.setup / with the four path arguments on argv."""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t459_hands import page_info  # noqa: E402

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&-]?)([A-Z]\w?)>\s*(.*)")
GROUPS = {"label": lambda t: t[0] == "L", "ring": lambda t: t in ("Ri", "Ro"), "run": lambda t: t[0] == "P"}


def clean(t):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t.replace("<->", "."))
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
    return t.strip()


def load(path):
    """Loci of ZL3b: list of dicts page, line, typ, words (glyph tuples; commas join), raw_ok. Loci with any
    character outside a-z . , after cleaning are kept with ok=False and dropped from the hapax counts."""
    info = page_info(path); out = []
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m: continue
        page, line, typ = m[1], int(m[2]), m[4]
        t = clean(m[5])
        ok = bool(re.fullmatch(r"[a-z.,]+", t)) and bool(re.search("[a-z]", t))
        words = [tuple(vx.glyphs(p)) for p in t.replace(",", "").split(".") if p] if ok else []
        out.append({"page": page, "line": line, "typ": typ, "words": words, "ok": ok and bool(words),
                    "sec": info.get(page, {}).get("section"), "lang": info.get(page, {}).get("language")})
    return out


def hapax(items):
    """items: hashables. Returns N tokens, V types, h hapax types, shares of types and of tokens."""
    c = collections.Counter(items); N, V = sum(c.values()), len(c); h = sum(1 for v in c.values() if v == 1)
    return {"N": N, "V": V, "h": h, "type": h / V if V else float("nan"), "tok": h / N if N else float("nan")}


def lab_str(words): return ".".join("".join(w) for w in words)


# ---------------------------------------------------------------------------------------------------------
# Timm & Schinner self-citation generator, reimplemented from the property header of the saved text
# (voynich_phase6/data/timm_generated_text.txt). Their Java source is not in the archive.
# ---------------------------------------------------------------------------------------------------------
DEFAULTS = dict(
    p_suggest=.40, i_min=.20, ol_min=.25, dy_min=.25,
    p_replace=.50, p_addrem=.20, p_combsplit=.30, p_reuse_last=.10,
    max_repeat=3, source="page", lam=20.0, can_follow="curveline", final_subst=True,
    min_chars=15, max_chars=55, lines_per_page=29, max_glyphs=12, force_len=False, carry=30, p_novel=1.0, flat=False, p_global=0.0, p_copy=0.0)


def is_i(w): return "i" in w
def is_ol(w): return w[-1:] in ("l", "r")
def is_dy(w): return w.endswith("dy")


class Tables:
    """Glyph-level tables from the real ZL running-text vocabulary (types). Substitution, insertion and deletion events
    are read off edit-1 pairs of types; top words are the most frequent types."""
    def __init__(self, run_words, top_n=40, tokw=False):  # top_n: size of the suggestion list; tokw: weight events by token counts
        cnt = collections.Counter("".join(w) for w in run_words)
        self.cnt = cnt; self.vocab = set(cnt)
        self.top = [w for w, _ in cnt.most_common(top_n)]
        self.top_w = [cnt[w] for w in self.top]
        g = {w: tuple(vx.glyphs(w)) for w in cnt}
        gset = set(g.values()); cg = {gg: cnt[w] for w, gg in g.items()}
        wt = (lambda a, b: math.sqrt(min(cg[a], cg[b]))) if tokw else (lambda a, b: 1)
        sub, fsub, ins = collections.Counter(), collections.Counter(), collections.Counter()
        idx = collections.defaultdict(list)
        for w, gg in g.items():
            for i in range(len(gg)): idx[gg[:i] + gg[i + 1:]].append((gg, i))
        for key, lst in idx.items():
            for gg, i in lst:
                if key in gset: ins[(i == len(gg) - 1, gg[i])] += wt(gg, key)
                for g2, j in lst:
                    if g2 != gg and i == j and gg[i] != g2[j]:
                        sub[(gg[i], g2[j])] += wt(gg, g2)
                        if i == len(gg) - 1: fsub[(gg[i], g2[j])] += wt(gg, g2)
        self.sub = collections.defaultdict(list); self.fsub = collections.defaultdict(list)
        for (a, b), n in sub.items(): self.sub[a].append((b, n))
        for (a, b), n in fsub.items(): self.fsub[a].append((b, n))
        self.ins_mid = [(k[1], n) for k, n in ins.items() if not k[0]]
        self.ins_end = [(k[1], n) for k, n in ins.items() if k[0]]


def wchoice(rnd, pairs):
    tot = sum(n for _, n in pairs); r = rnd.random() * tot
    for x, n in pairs:
        r -= n
        if r <= 0: return x
    return pairs[-1][0]


class CanFollow:
    """curve-line rule read from ZL running text: a (last glyph of previous word, first glyph of next word) pair is
    allowed when it occurs in at least `floor` of the occurrences of that last glyph."""
    def __init__(self, line_words, floor=.01):
        pair, last = collections.Counter(), collections.Counter()
        for ws in line_words:
            for a, b in zip(ws, ws[1:]):
                pair[(a[-1], b[0])] += 1; last[a[-1]] += 1
        self.ok = {k for k, n in pair.items() if n / last[k[0]] >= floor}

    def __call__(self, prev, w): return (prev[-1], w[0]) in self.ok


class Gen:
    def __init__(self, tab, cf, rnd, **kw):
        self.t, self.cf, self.rnd = tab, cf, rnd; self.p = dict(DEFAULTS); self.p.update(kw)
        self.last_sub = None; self.allw = []
        self.tot = 0; self.n_i = self.n_ol = self.n_dy = 0

    # --- pieces
    def suggest(self):
        p = self.p; tot = max(1, self.tot)
        need = []
        if self.n_i / tot < p["i_min"]: need.append(is_i)
        if self.n_ol / tot < p["ol_min"]: need.append(is_ol)
        if self.n_dy / tot < p["dy_min"]: need.append(is_dy)
        pool = [(w, math.sqrt(n) if p["flat"] else n) for w, n in zip(self.t.top, self.t.top_w) if not need or any(f(w) for f in need)] or list(zip(self.t.top, self.t.top_w))
        return tuple(vx.glyphs(wchoice(self.rnd, pool)))

    def pick_source(self, hist):
        """hist: list of earlier words (glyph tuples) usable as sources, oldest first."""
        if not hist: return None
        p = self.p
        if p["p_global"] and self.allw and self.rnd.random() < p["p_global"]: return self.rnd.choice(self.allw)
        if p["source"] == "text" or p["lam"] is None: return self.rnd.choice(hist)
        k = len(hist)
        ws = [math.exp(-(k - 1 - i) / p["lam"]) for i in range(k)]
        return hist[wchoice_idx(self.rnd, ws)]

    def morph(self, src, hist):
        p, rnd, t = self.p, self.rnd, self.t; g = list(src)
        if p["p_copy"] and rnd.random() < p["p_copy"]: return src
        if p["p_reuse_last"] and self.last_sub and rnd.random() < p["p_reuse_last"]:
            a, b = self.last_sub
            if a in g:
                i = rnd.choice([i for i, x in enumerate(g) if x == a]); g[i] = b; return tuple(g)
        tot = p["p_replace"] + p["p_addrem"] + p["p_combsplit"]
        r = rnd.random() * tot
        if r < p["p_replace"]:
            i = rnd.randrange(len(g))
            tab = t.fsub if (p["final_subst"] and i == len(g) - 1) else t.sub
            if g[i] in tab and tab[g[i]]:
                b = wchoice(rnd, tab[g[i]]); self.last_sub = (g[i], b); g[i] = b
        elif r < p["p_replace"] + p["p_addrem"]:
            if rnd.random() < .5 and len(g) > 1:
                del g[rnd.randrange(len(g))]
            else:
                end = rnd.random() < .25
                pairs = t.ins_end if end else t.ins_mid
                x = wchoice(rnd, pairs)
                pos = len(g) if end else rnd.randrange(len(g) + 1)
                g.insert(pos, x)
        else:
            if rnd.random() < .5 and hist:
                other = rnd.choice(hist); g = g + list(other) if rnd.random() < .5 else list(other) + g
                if len(g) > self.p["max_glyphs"]:
                    g = g[:self.p["max_glyphs"]] if rnd.random() < .5 else g[-self.p["max_glyphs"]:]
            elif len(g) > 2:
                cut = rnd.randrange(1, len(g)); g = g[:cut] if rnd.random() < .5 else g[cut:]
        return tuple(g)

    def valid(self, w):
        if not w or len(w) > self.p["max_glyphs"]: return False
        for a, b, c in zip(w, w[1:], w[2:]):
            if a == b == c: return False
        return True

    def word(self, hist, prev, run, want=None):
        """One new word. hist: source candidates; prev: previous word for canFollow (or None); run: list of recent words
        for the repeat limit; want: required glyph length or None."""
        p, rnd = self.p, self.rnd; best = None
        for _ in range(300):
            if rnd.random() < p["p_suggest"] or not hist: w = self.suggest()
            else: w = self.morph(self.pick_source(hist), hist)
            if not self.valid(w): continue
            if p["p_novel"] < 1 and "".join(w) not in self.t.vocab and rnd.random() > p["p_novel"]: continue
            if p["can_follow"] and prev is not None and not self.cf(prev, w): continue
            mr = p["max_repeat"]
            if mr and len(run) >= mr and all(x == w for x in run[-mr:]): continue
            if want is not None and len(w) != want:
                if best is None or abs(len(w) - want) < abs(len(best) - want): best = w
                continue
            return w
        if want is not None and best is not None: return self.fit(best, want)
        return self.suggest()

    def fit(self, w, want):
        g = list(w); rnd = self.rnd
        while len(g) > want: del g[rnd.randrange(len(g))]
        while len(g) < want: g.insert(rnd.randrange(len(g) + 1), wchoice(rnd, self.t.ins_mid))
        return tuple(g)

    def note(self, w):
        s = "".join(w); self.tot += 1; self.n_i += is_i(s); self.n_ol += is_ol(s); self.n_dy += is_dy(s)

    INIT = "pchal shal shorchdy okeor okain shedy pchedy qotchedy qotar ol lkar"

    def seed_pool(self): return [tuple(vx.glyphs(w)) for w in self.INIT.split()]

    def text(self, n_lines):
        """Free running text in the saved text's layout: lines of 15-55 characters, 29 lines a page. The documented
        initial line seeds the first page; a page starts with the last `carry` words of the page before."""
        p = self.p; lines = []; pool = self.seed_pool(); self.allw = list(pool)
        for ln in range(n_lines):
            if ln % p["lines_per_page"] == 0: pool = pool[-p["carry"]:]
            target = self.rnd.randint(p["min_chars"], p["max_chars"]); line = []
            while True:
                w = self.word(self.pool_view(pool), line[-1] if line else None, line)
                if len(" ".join("".join(x) for x in line + [w])) > p["max_chars"] and line: break
                line.append(w); pool.append(w); self.allw.append(w); self.note(w)
                if len(" ".join("".join(x) for x in line)) >= target: break
            lines.append(line)
        return lines

    def pool_view(self, pool):
        return pool if self.p["source"] != "text" else self.allw

    def fill(self, slots, page_of=None):
        """Fill slots (list of dicts page, lens) in order. Each slot is a line or a label of one or more words; word k
        gets glyph length lens[k] when force_len, else any length. Returns a list of word tuples lists."""
        p = self.p; out = []; pool = self.seed_pool(); page = None; self.allw = list(pool)
        for s in slots:
            if s["page"] != page:
                page = s["page"]; pool = pool[-p["carry"]:]
            ws = []
            for L in s["lens"]:
                w = self.word(self.pool_view(pool), ws[-1] if ws else None, ws, want=L if p["force_len"] else None)
                ws.append(w); pool.append(w); self.allw.append(w); self.note(w)
            out.append(ws)
        return out


def wchoice_idx(rnd, ws):
    tot = sum(ws); r = rnd.random() * tot
    for i, x in enumerate(ws):
        r -= x
        if r <= 0: return i
    return len(ws) - 1
