"""T458: Timm & Schinner's self-citation generator ported from their Java source (MIT, (c) 2019 Torsten Timm).

Default settings only: curve-line rule, page source chooser, slim morpher, top suggestions, dialect B.
Glyph tables are read from Glyph.java as data. Java's Random and HashMap order are reproduced, so a seed
gives the same text as the original program.
Usage: t458_selfcite.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, re, sys
from pathlib import Path
import numpy as np

INITIAL, ADD, DELETE, REPLACE, COMBINE, SPLIT, SHORTEN = range(7)
START_LINE = "pchal shal shorchdy okeor okain shedy pchedy qotchedy qotar ol lkar"
MAX_LINE, MIN_LINE, PAGE_LINES, MAX_REPEAT = 55, 15, 29, 3
P_SAME_POS, P_PARA_INITIAL, P_GALLOWS, P_SUGGEST, P_DISMISS = 28, 70, 94, 40, 30
P_ADD_REMOVE, P_COMBINE_SPLIT, P_REUSE, P_REUSE_MORPH = 20, 30, 10, 50
I_MIN, DY_MIN = np.float32(.20), np.float32(.25)
SEEDS = (19, 1, 2, 3, 4, 5, 6, 7, 8, 9)


class JavaRandom:
    def __init__(self, seed): self.s = (seed ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def next31(self):
        self.s = (self.s * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        return self.s >> 17

    def rand(self, n):
        if n == 0: return 0
        r = self.next31()
        if n & (n - 1) == 0: return (n * r) >> 31
        u = r
        while u - (r := u % n) + (n - 1) >= 1 << 31: u = self.next31()
        return r


def java_hash(s):
    h = 0
    for c in s: h = (31 * h + ord(c)) & 0xFFFFFFFF
    return h ^ (h >> 16)


class JavaMap:
    """Iterates as java.util.HashMap does. A key kept in the map is the first one inserted."""
    def __init__(self, cap=16):
        c = 1
        while c < cap: c *= 2
        self.cap, self.n, self.b = c, 0, [[] for _ in range(c)]

    def add(self, key):
        h = java_hash(str(key)); chain = self.b[h & (self.cap - 1)]
        for e in chain:
            if e[0] == h and str(e[1]) == str(key): e[2] += 1; return
        chain.append([h, key, 1]); self.n += 1
        if self.n > self.cap * .75:
            old = [e for c in self.b for e in c]; self.cap *= 2; self.b = [[] for _ in range(self.cap)]
            for e in old: self.b[e[0] & (self.cap - 1)].append(e)

    def clear(self): self.n = 0; self.b = [[] for _ in range(self.cap)]

    def items(self): return ((k, v) for c in self.b for _, k, v in c)


class Tables:
    def __init__(self, path):
        src = Path(path).read_text(encoding="utf-8")
        body = lambda name: re.search(name + r"\s*=\s*\{(.*?)\n\s*\};", src, re.S)[1]
        quoted = lambda s: re.findall(r'"([^"]*)"', s)
        const = dict(re.findall(r'final String (\w+Glyph) = "([^"]*)"', src))

        def subst(name):
            out = {}
            for line in body(name).splitlines():
                if not line.strip() or line.strip().startswith("//"): continue
                key = quoted(line)[0]
                out[key] = [(quoted(t), int(p)) for t, p in re.findall(r'new\s+String\[\]\s*\{([^}]*)\},\s*(\d+)\)', line)]
            return out

        pairs = lambda name: dict(re.findall(r'\{\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\}', body(name)))
        lists = lambda name: {quoted(a)[0]: quoted(b) for a, b in re.findall(r'\{\{([^}]*)\}\s*,\s*\{([^}]*)\}\}', body(name))}
        self.sub, self.final_sub = subst("substitutionObjects"), subst("combinableFinalSubstitutionObjects")
        self.line_final, self.ingroup, self.group_final = (pairs(n + "Strings") for n in (
            "finalLineReplacements", "ingroupGlyphReplacements", "groupFinalGlyphReplacements"))
        self.prefix = {const[a]: quoted(b) for a, b in re.findall(r'\{\{(\w+)\}, \{([^}]*)\}\}', body("prefixGlyphsStrings"))}
        self.all_comb = lists("allCombinableLigatureStrings")
        comb, lig = list(lists("combinableLigatureStrings")), quoted(body("ligatureStrings"))[::2]
        m = JavaMap(len(comb)); [m.add(k) for k in comb]; self.comb = [k for k, _ in m.items()]
        m = JavaMap(len(lig)); [m.add(k) for k in lig]; self.lig = [k for k, _ in m.items()]


GALLOWS, LINE_INITIAL = ("k", "t", "p", "f"), ("o", "y", "d", "s")
START = ("qo", "a", "o", "y", "c", "s", "d", "k", "t", "p", "f", "x")
FINAL = ("y", "n", "l", "r", "s", "d", "m", "g", "x")
CC = ("e", "h", "d", "s", "y", "o", "ch", "sh", "ckh", "cth", "cph", "cfh", "al", "ol", "x", "l")
C_FINAL = ("d", "g", "o", "y", "dy", "s", "om", "am", "og", "ag", "al", "ar", "ol", "or", "x")
LC = ("ikh", "ith", "iph", "ifh")
L_FINAL = ("n", "in", "iin", "iiin", "r", "ir", "iir", "iiir", "m", "im", "iiil", "iil", "il", "iis", "is")
AFTER_G, BEFORE_G, AOY, RMNG = ("a", "e", "o", "y", "h", "ch", "sh"), ("a", "e", "o", "l", "y", "h"), ("a", "o", "y"), ("r", "m", "n", "g")
T = None


class Word:
    """Building a word re-parses and empties the list it is given, as the Java constructor does."""
    def __init__(self, src, kind):
        self.kind = kind; self.s = src if isinstance(src, str) else "".join(src)
        self.t = [] if isinstance(src, str) else src
        self.t.clear(); s, i = self.s, 0
        while i < len(s):
            g = "eee" if s.startswith("eee", i) else next((x for x in T.lig if s.startswith(x, i)), s[i])
            self.t.append(g); i += len(g)

    def __str__(self): return self.s
    def __eq__(self, o): return self.s == o.s
    def __len__(self): return len(self.s)
    def gallows(self): return any(g in self.s for g in GALLOWS)
    def is_i(self): return "i" in self.s
    def is_ol(self): return any(g in ("ol", "al", "or", "ar") for g in self.t)
    def is_dy(self): return "dy" in self.t or self.s[-1] in "yd"


def end_type(t):
    if t == "": return "empty"
    if t.endswith("a") or t.endswith("i"): return "line"
    if t.endswith(CC) or t.endswith(LC): return "curve"
    if t.endswith(FINAL): return "final"
    return "gallows" if t.endswith(GALLOWS) else "none"


def start_type(t):
    if t == "": return "empty"
    if t.startswith("i") or t.startswith(LC) or t.startswith(L_FINAL): return "line"
    if t.startswith(CC) or t.startswith("a") or t.startswith(C_FINAL): return "curve"
    return "gallows" if t.startswith(GALLOWS) else "none"


def before(add, nxt):
    """May `add` stand before `nxt`?"""
    comb = tuple(T.all_comb)
    if add in comb and nxt.startswith(AOY): return True
    if nxt.startswith(comb) and add.endswith(RMNG): return True
    if add and nxt.startswith(add): return False
    if nxt == "": return add in L_FINAL or add in C_FINAL
    k = end_type(add)
    if k == "empty": return nxt.startswith(START)
    if k == "line": return nxt.startswith(LC) or nxt.startswith(L_FINAL) or nxt.startswith("i")
    if k == "curve": return nxt.startswith(CC) or nxt.startswith("a") or nxt.startswith(C_FINAL) or nxt.startswith(GALLOWS)
    if k == "gallows": return nxt.startswith(AFTER_G)
    return False


def after(prev, add):
    """May `add` stand after `prev`?"""
    comb = tuple(T.all_comb)
    if add in comb and prev.endswith(RMNG): return True
    if prev.endswith(comb) and add.startswith(AOY): return True
    if add and prev.endswith(add): return False
    if prev == "": return add in START
    k = start_type(add)
    if k == "empty": return prev.endswith(FINAL)
    if k == "line": return prev.endswith("i") or prev.endswith("a")
    if k == "curve": return prev.endswith(CC) or prev.endswith(LC) or prev.endswith(GALLOWS)
    if k == "gallows": return prev.endswith(BEFORE_G)
    return False


def valid_start(w): return w.kind == INITIAL or (len(w.t) > 0 and before("", w.s))


def valid(w): return valid_start(w) and all(after(a, b) and before(a, b) for a, b in zip(w.t, w.t[1:]))


class Generator:
    def __init__(self, seed, count):
        self.rand = JavaRandom(seed).rand; self.count = count
        self.valid = JavaMap(); self.page = {k: JavaMap() for k in ("i", "dy", "ol")}
        self.tokens = self.n_i = self.n_dy = self.in_page = self.in_para = 0
        self.rep = dict.fromkeys(("i", "dy", "ol", "?"), 0)
        self.lines, self.para_lines, self.text = [], [], []

    def remember(self, w):
        if w.kind == INITIAL or (valid(w) and len(w.t) < 8 and w.kind != COMBINE): self.valid.add(w)
        self.tokens += 1
        k = "i" if w.is_i() else "dy" if w.is_dy() else "ol" if w.is_ol() else "?"
        if k != "?": self.page[k].add(w)
        self.n_i += k == "i"; self.n_dy += k == "dy"
        self.rep = {a: self.rep[a] + 1 if a == k else 0 for a in self.rep}

    def share(self, n): return np.float32(n) / np.float32(self.tokens)

    def top(self, k):
        best, n = Word({"i": "daiin", "dy": "chedy", "ol": "chol"}[k], INITIAL), 0
        for w, c in self.page[k].items():
            if c > n: best, n = w, c
        return best

    def suggest(self):
        if self.share(self.n_i) < I_MIN: return [self.top("i")]
        if self.share(self.n_dy) < DY_MIN: return [self.top("dy")]
        return []

    def suggest_force(self, tries):
        if tries < 12 and (r := self.suggest()): return r
        return [self.top(k) for k in (("i", "dy"), ("dy", "i"), ("ol", "i"))[tries % 3]]

    def choose_random(self):
        ks = [k for k, _ in self.valid.items()]
        return [ks[self.rand(len(ks))], ks[self.rand(len(ks))]]

    def pair(self, line, pos):
        return [line[pos], line[pos + 1] if pos < len(line) - 1 else line[pos - 1] if pos > 0 else line[pos]]

    def choose_source(self, cur, para_initial, line_initial):
        mode = "random" if len(self.lines) < 1 else "page"
        r = self.rand(100)
        if para_initial and len(self.para_lines) > 1 and (line_initial or (len(cur) > 1 and r < P_PARA_INITIAL)): mode = "para"
        if self.share(self.n_i) < I_MIN or self.share(self.n_dy) < DY_MIN:
            if self.rand(100) < P_SUGGEST: mode = "suggest"
        if mode == "random": ret = self.choose_random()
        elif mode == "para":
            line = self.para_lines[self.rand(len(self.para_lines))]; ret = self.pair(line, self.rand(len(line)))
        elif mode == "suggest":
            ret = self.suggest()
            if len(ret) == 1: ret.append(self.choose_random()[0])
        else:
            i = len(self.lines) - (1 + self.rand(max(2, self.in_page) - 2))
            line = self.lines[i if i >= 0 else len(self.lines) - 1]
            if self.rand(100) <= (max(10, P_SAME_POS // 2) if line_initial else P_SAME_POS): pos = self.same_place(cur, line)
            else: pos = self.rand(len(line))
            ret = self.pair(line, pos)
        for i, w in enumerate(ret):
            if w.s.startswith(GALLOWS) and len(w.t) > 1: ret[i] = Word(w.t[1:], w.kind)
        return ret

    @staticmethod
    def same_place(cur, line):
        at = sum(len(w) + 1 for w in cur); p = 0
        for i, w in enumerate(line):
            p += len(w) + 1
            if at <= p: return i
        return min(len(line) - 1, len(cur))

    def random_gallows(self, first):
        r = self.rand(100)
        return "k" if r <= 34 else "t" if r <= 49 else ("p" if first else "k") if r <= 89 else ("f" if first else "t")

    # changing a word
    def morph(self, src, prev, para_initial, line_initial):
        w, ret = src[0], []; n = len(w)
        r = 0 if para_initial and line_initial else self.rand(100)
        if r <= P_ADD_REMOVE and w.kind != COMBINE:
            m = self.add_random(w, prev, para_initial, line_initial) if n < 6 else w
            if m == w: m = self.delete_prefix(w)
            if m != w: ret.append(m)
        elif r <= P_COMBINE_SPLIT + P_ADD_REMOVE:
            r = self.rand(100)
            join = w.kind != COMBINE and ((n <= 2 or r < 96) if n < 6 else (r < 4 and n <= 8))
            if join and len(src) > 1:
                m = self.combine(src)
                if m != w: ret.append(m)
            else: ret += self.split(w)
        else:
            r = self.rand(100); a = self.replace(w)
            if r <= 30:
                if a == w: a = self.replace(w)
            else:
                b = self.replace(a)
                if b == w: b = a
                if r <= 40:
                    c = self.replace(b); a = b if c == w else c
                else: a = b
            if a != w: ret.append(a)
        if not ret: return ret
        self.handle_gallows(para_initial, line_initial, ret)
        self.reuse_last(ret)
        return ret

    def add_random(self, w, prev, para_initial, line_initial):
        if self.rand(100) < (80 if para_initial else 8): return self.add_gallows(w, para_initial, line_initial)
        return self.add_prefix(w, prev)

    def choose_prefix(self, j, prev, tried):
        r = self.rand(100)
        if j == 0 and prev is not None and prev.t[-1] == "dy" and r < 90: return "q"
        for lim, p in ((5, "l"), (34, "o"), (40, "y"), (61, "ch"), (72, "sh"), (88, "q")):
            if r < lim and p not in tried: return p
        return "d" if r < 99 else "x" if j == 0 else "o"

    def add_prefix(self, w, prev):
        tried = []
        for j in range(7):
            p = self.choose_prefix(j, prev, tried); tried.append(p)
            if p == "q":
                if w.t[0] in ("o", "y"): return Word(["qo"] + w.t[1:], COMBINE if w.kind == COMBINE else ADD)
                continue
            if w.t[0] not in T.prefix.get(p, ()): continue
            t = list(w.t)
            if p != "x" and len(t) > 2 and t[0] in ("d", "ch", "sh"):
                g = self.random_gallows(False)
                if before(g, t[1]) and after(p, g) and self.rand(100) < 70: t[0] = g
            return Word([p] + t, COMBINE if w.kind == COMBINE else ADD)
        return w

    def add_gallows(self, w, para_initial, line_initial):
        n = len(w.t)
        if para_initial and line_initial:
            g = self.random_gallows(True); r = self.place_gallows(g, w, 0)
            if r.t[0] != g:
                r = Word([g] + (["o"] if before("o", r.s) else ["a"] if before("a", r.s) else []) + r.t, r.kind)
            return r
        if n > 1 and not (w.gallows() and self.rand(100) < 90):
            for _ in range(5):
                pos = self.rand(n) if para_initial else 1 if n == 2 else self.rand(n - 2) + 1
                r = self.place_gallows(self.random_gallows(para_initial), w, pos)
                if r != w: return r
        return w

    def place_gallows(self, g, w, pos):
        if w.t[pos] in GALLOWS: return Word(w.t[:pos] + [g] + w.t[pos + 1:], w.kind)
        last_ok, next_ok = after("" if pos == 0 else w.t[pos - 1], g), before(g, w.t[pos])
        if last_ok and next_ok: return Word(w.t[:pos] + [g] + w.t[pos:], w.kind)
        if last_ok:
            if len(w.t) > pos + 1 and before(g, w.t[pos + 1]): return Word(w.t[:pos] + [g] + w.t[pos + 1:], w.kind)
        elif next_ok and pos - 2 > 0 and after(w.t[pos - 2], g): return Word(w.t[:pos - 1] + [g] + w.t[pos:], w.kind)
        return w

    def combine(self, src):
        t1 = self.subgroups(src[0], True)
        if t1 and len("".join(t1)) > 1:
            last, t2 = t1[-1], self.subgroups(src[1], False)
            for x in T.all_comb.get(last, ()):
                if t2 and t2[0] == x: t2.pop(0)
            if t2 and len("".join(t2)) > 1 and len("".join(t1 + t2)) < 9:
                if (last in T.comb or before(last, t2[0])) and after(t2[-1], ""): return Word(t1 + t2, COMBINE)
        return self.combine_base(src)

    def subgroups(self, w, first):
        if len(w.t) <= (2 if first else 3): return list(w.t)
        pos = self.split_pos(w)
        parts = self.split_at(w, pos) if pos >= 0 else []
        if not parts: return []
        return list(parts[0].t if first or len(parts) == 1 else parts[1].t)

    def combine_base(self, src):
        a, b = src[0], src[1]
        if len(a.t) == 2 or (len(a.t) == 1 and a.s in T.comb):
            if self.rand(100) < 60 and (s := self.self_combine(a)) != a: return s
        r = self.rand(100)
        if r <= 39: t2 = b.t[:self.rand(len(b.t) - 1) + 1] if len(b.t) > 1 else []
        elif r <= 59: t2 = b.t[:-1]
        else: t2 = [c] if (c := self.first_comb(b)) else b.t[:-1]
        if t2:
            t1 = list(a.t); last = t1[-1]
            if last in T.comb:
                for x in T.all_comb[last]:
                    if t2 and t2[0] == x: t2 = t2[1:]
            if t2 and len(t1) + len(t2) < 9 and before(last, t2[0]) and after(t2[-1], ""): return Word(t1 + t2, COMBINE)
        return self.self_combine(a) if len(a.t) <= 2 else a

    @staticmethod
    def first_comb(w): return next((c for c in T.comb if c in w.t), None)

    def self_combine(self, w):
        if w.t and before(w.t[-1], w.t[0]):
            a, b, last = list(w.t), list(w.t), w.t[-1]
            if (f := T.group_final.get(last, last)) != last and self.rand(100) < 80: a[-1] = f
            b[-1] = T.ingroup.get(last, last)
            if before("k", w.t[0]) and before(last, "k") and self.rand(100) < 30: a.insert(1, self.random_gallows(False))
            return Word(b + a, COMBINE)
        return w

    def split(self, w):
        pos = self.split_pos(w)
        return (self.split_at(w, pos) if pos >= 0 else []) or [w]

    @staticmethod
    def split_pos(w):
        for i in range(1, len(w.t)):
            a, b = w.t[i - 1], w.t[i]
            if (not before(a, b) or a in T.comb or b in GALLOWS) and (i > 1 or len(a) > 1): return i
        return -1

    @staticmethod
    def split_at(w, pos):
        a, b = Word(w.t[:pos], SPLIT), Word(w.t[pos:], SPLIT)
        return ([a] if (len(a.t) > 1 or a.s in T.comb) and after(a.t[-1], "") else []) + ([b] if len(b.t) > 1 else [])

    def delete_prefix(self, w):
        if len(w.t) > 2 and before("", w.t[0]):
            t = w.t[1:]; Word(t, w.kind)
            if t[0] in GALLOWS:
                r, second = self.rand(100), t[1]
                if second.startswith("a") and r < 50: t[0] = "d"
                if second.startswith(("e", "o")) and r < 50: t[0] = "ch"
            return Word(t, DELETE)
        return w

    def replaceable(self, sub, w, pos, skip):
        last = "" if pos == 0 else w.t[pos - 1]; n = pos + 2 if skip else pos + 1
        nxt = "" if n >= len(w.t) else w.t[n]
        ok = after(last, sub[0]) and before(sub[-1], nxt)
        if ok and sub[0] in w.t and sub[0] not in T.comb:
            if self.rand(100) < (100 if sub[0] == last or sub[-1] == nxt else 80): return False
        return ok

    def replace(self, w):
        places = [i for i in range(len(w.t)) for _ in "ab"]; j = 0
        while j < len(places):
            pos = places.pop(self.rand(len(places)) if len(places) > 1 else 0)
            g = w.t[pos]
            subs = T.final_sub[g] if j > 0 and pos == len(w.t) - 1 and g in T.final_sub else T.sub.get(g)
            j += 1
            if subs is None: continue
            r = self.rand(100); sub = next(t for t, p in subs if p > r)
            skip = any(x in y for y in sub for x in GALLOWS) and pos + 1 < len(w.t) and w.t[pos + 1] in GALLOWS
            if self.replaceable(sub, w, pos, skip):
                x = Word(w.t[:pos] + sub + w.t[pos + (2 if skip else 1):], COMBINE if w.kind == COMBINE else REPLACE)
                if x != w: return x
        return w

    def handle_gallows(self, para_initial, line_initial, ret):
        if line_initial:
            r = self.rand(100)
            ret[0] = self.add_gallows(ret[0], True, True) if para_initial and r < P_GALLOWS else self.add_line_initial(ret[0])
        elif ret[0].s.startswith(LINE_INITIAL):
            if self.rand(len(T.prefix)) < 3 and len(ret[0].t) > 3: ret[0] = self.remove_line_initial(ret[0])
        if ret[0].gallows():
            if not para_initial:
                if self.rand(100) < P_GALLOWS: ret[0] = self.swap_gallows(ret[0], ("p", "f"), False)
            else: ret[0] = self.swap_gallows(ret[0], GALLOWS, True)

    def swap_gallows(self, w, which, first):
        t = list(w.t)
        for i, g in enumerate(t):
            if any(x in g for x in which):
                new = self.random_gallows(first)
                for x in which:
                    if x in w.t[i]: g = g.replace(x, new)
                t[i] = g
        return Word(t, w.kind)

    def add_line_initial(self, w):
        if w.s.startswith(LINE_INITIAL) or self.rand(100) >= 30: return w
        r = self.rand(100); g = "o" if r <= 45 else "y" if r <= 75 else "d" if r <= 90 else "s"
        t = list(w.t)
        if len(t) > 2 and g in ("o", "y") and t[0] in ("d", "ch") and self.rand(100) < 90:
            x = self.random_gallows(False)
            if before(x, t[1]): t[0] = x
        t.insert(0, g); new = Word(t, w.kind)
        return new if before(g, t[0]) else w

    @staticmethod
    def remove_line_initial(w):
        if len(w.t) <= 2: return w
        t = w.t[1:]
        if t[0] in GALLOWS:
            if t[1].startswith("a"): t[0] = "d"
            if t[1].startswith("e"): t[0] = "ch"
        return Word(t, w.kind)

    def reuse_last(self, ret):
        if len(ret) > 1 or self.rand(100) >= P_REUSE: return
        w = ret[0]; c = self.first_comb(w)
        new = Word(c, SPLIT) if c else self.delete_prefix(w)
        if c is None and new == w: return
        ret.append(self.replace(new) if self.rand(100) < P_REUSE_MORPH else new)

    @staticmethod
    def trim(w, room):
        n, t, changed = len(w), list(w.t), False
        new = T.line_final.get(t[-1], t[-1])
        if new != t[-1]: n += len(new) - len(t[-1]); t[-1] = new; changed = True
        for i, g in enumerate(t):
            if room < n and len(g) > 1:
                best = g
                for sub, _ in T.sub.get(g, ()):
                    if len(sub) == 1 and len(sub[0]) < len(best): best = sub[0]
                if len(best) < len(g): t[i] = best; n += len(best) - len(g); changed = True
        while room < n and len(t) > 2: n -= len(t.pop(0)); changed = True
        return Word(t, SHORTEN) if changed else w

    def line(self, para_initial, para_final):
        limit = max(MIN_LINE, self.rand(MAX_LINE)) if para_final else MAX_LINE
        out, cur, last_src, last = "", [], None, None
        first, count, tries = True, 0, 0
        while len(out) + max(tries - 3, 0) < limit:
            count += 1; room = limit - len(out)
            src = self.choose_source(cur, para_initial, first)
            use = len(src[0]) < 4 + self.rand(4) if len(src[0].t) > 5 else True
            if use and last_src is not None and last_src == src[0]: use = False
            if use and src[0].kind == COMBINE: use = src[1].kind != COMBINE and self.rand(100) >= P_DISMISS
            force = False
            if (not use and count > 100) or count > 105:
                src = self.suggest_force(count - 100); use, force = True, count > 110
            assert count <= 130, out
            if not use: continue
            new = self.morph(src, last, para_initial, first)
            if not new: continue
            w, ok = new[0], valid_start(new[0])
            if cur and w == cur[-1]: ok = self.rand(100) < 50
            else:
                kinds = [k for k, t in (("i", w.is_i()), ("dy", w.is_dy()), ("ol", w.is_ol())) if t] or ["?"]
                if any(self.rep[k] > MAX_REPEAT for k in kinds): ok = False
            if not (ok or force): continue
            count = 0
            for i, w in enumerate(new):
                if room - len(w) <= 0: w = self.trim(w, room)
                if room - len(w) < 0: tries += 1; continue
                if i > 0 or not first: out += " "; room -= 1
                if i == 0: first = False
                cur.append(w); self.remember(w); last = w; out += w.s; room -= len(w); tries = 0
        self.lines.append(cur)
        if para_initial: self.para_lines.append(cur)
        return out

    def run(self):
        words = START_LINE.split(); first = ""
        for x in words: self.remember(Word(x, INITIAL))
        for x in words:
            if len(first) < MAX_LINE: first = f"{first} {x}".strip()
        self.text.append(first); self.in_page = self.in_para = 1
        for i in range(1, self.count):
            start, end = self.in_para == 0, False
            self.in_page += 1; self.in_para += 1
            if self.in_page == PAGE_LINES or i == self.count - 1:
                end = True; self.in_page = self.in_para = 0
                for m in self.page.values(): m.clear()
            elif self.in_page < PAGE_LINES - 2 and self.in_para > 3 and i < self.count - 2 and self.rand(100) < self.in_para * 10:
                end = True; self.in_para = 0
            self.text.append(self.line(start, end))
        return self.text


def generate(dl, seed, count):
    global T
    T = T or Tables(Path(dl) / "timm_gen/repo/source/src/main/java/de/voynich/text/Glyph.java")
    return Generator(seed, count).run()


def one(a): return generate(*a)


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    arch = [l.rstrip("\n") for l in open(repo / "voynich_phase6/data/timm_generated_text.txt", encoding="utf-8")
            if l.strip() and not l.startswith("#")]
    mine = generate(dl, 19, 1200)
    bad = next((i for i, (a, b) in enumerate(zip(arch, mine)) if a != b), None)
    print("seed 19, 1200 lines equal to the archive text:", mine == arch, "| first differing line:", bad)
    if mine != arch:
        for i in range(max(0, bad - 1), bad + 2): print(i, repr(arch[i]), repr(mine[i]), sep="\n  ")
        sys.exit(1)
    with multiprocessing.Pool(2) as pool:
        texts = pool.map(one, [(dl, s, 2800) for s in SEEDS], chunksize=1)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import vx  # noqa: E402
    rows = []
    for s, t in zip(SEEDS, texts):
        (out / f"selfcite_seed{s}.lines.jsonl").write_text("".join(json.dumps([vx.glyphs(w) for w in l.split()]) + "\n" for l in t))
        w = [x for l in t for x in l.split()]; rows.append({"seed": s, "lines": len(t), "words": len(w), "types": len(set(w))}); print(rows[-1])
    (out / "selfcite.json").write_text(json.dumps({"seed19_equals_archive": True, "archive_words": sum(len(l.split()) for l in arch), "runs": rows}, indent=1) + "\n")
