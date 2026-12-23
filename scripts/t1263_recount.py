#!/usr/bin/env python3
"""T1263: independent recount of T679 (glyph pairs, not word formulas). Standard library only.

usage: python3 -I -B scripts/t1263_recount.py DL WT OUT [--phase load|full] [--set k=v ...]
         [--mutate=expected|rank|plant] [--draws N]
DL  folder holding ivtff/ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt
WT  worktree (for results/t442/t442b_tables.json, the stored GC conversion)
OUT output folder
"""
import sys, os, re, json, random, collections, itertools, math
from fractions import Fraction

PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
PAIRSET = {p: i for i, p in enumerate(PAIRS)}
READINGS = ["ZL3b", "IT2a", "GC2a"]
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
N_DRAWS = 10000
CONV = {"atw": "keep", "pstart": "at", "lost": "drop", "gap": "dash", "words": "az", "poolorder": "first", "order": "langfirst", "unit": "at"}


def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


# ---------------------------------------------------------------- reading

PAGE_RE = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LOC_RE = re.compile(r"^<(f\w+)\.(\d+)[a-z]?,([^>]*)>\s*(.*)$")
PAGENAME = re.compile(r"^f\d+[rv]\d?$")
COMMENT = re.compile(r"<!.*?>|<@H=\d+>")
ALT = re.compile(r"\[([^\]:]*)(?::[^\]]*)?\]")


def render_gc(word, table):
    out = []
    i = 0
    while i < len(word):
        if word[i] == "@":
            j = word.find(";", i)
            unit = word[i:j + 1] if j > 0 else word[i]
            i = j + 1 if j > 0 else i + 1
        else:
            unit = word[i]
            i += 1
        v = table.get(unit, "?")
        if v == "?":
            return None
        out.append(v)
    return "".join(out)


def split_words(text):
    text = COMMENT.sub("", text)
    start = "<%>" in text
    text = text.replace("<%>", "").replace("<$>", "")
    if CONV["gap"] == "split":
        text = text.replace("<->", ".").replace("<~>", ".")
    elif CONV["gap"] == "dash":
        text = text.replace("<->", ".").replace("<~>", "")
    else:
        text = text.replace("<->", "").replace("<~>", "")
    text = ALT.sub(r"\1", text).replace("{", "").replace("}", "")
    words = [w for w in re.split(r"[.,]", text.strip()) if w != ""]
    return start, [w.replace(" ", "") for w in words]


def open_class(w):
    for g, k in (("ckh", "k"), ("cth", "t"), ("cph", "p"), ("cfh", "f")):
        if w.startswith(g):
            return k
    if w.startswith("ch"):
        return "ch"
    if w.startswith("sh"):
        return "sh"
    if w[0] in "qodystkpf":
        return w[0]
    return "other"


def load(path, gc_table=None):
    """Returns dict with pages -> paragraphs; each paragraph a list of line dicts."""
    section = {}
    pages = collections.OrderedDict()
    stats = collections.Counter()
    pending_start = False
    cur_page = None
    with open(path, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            raw = raw.rstrip("\n")
            if raw.startswith("#") or not raw.strip():
                continue
            m = PAGE_RE.match(raw)
            if m:
                lm = re.search(r"\$L=(\w)", m.group(2))
                section[m.group(1)] = lm.group(1) if lm else ""
                continue
            m = LOC_RE.match(raw)
            if not m:
                continue
            page, num, loc, text = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            if len(loc) < 2 or loc[1] != "P":
                continue
            if not PAGENAME.match(page) or section.get(page) not in ("A", "B"):
                continue
            if page != cur_page:
                cur_page = page
                pending_start = False
                first = True
            else:
                first = False
            start, words = split_words(text)
            stats["tokens"] += len(words)
            readable = []
            for w in words:
                if gc_table is not None:
                    r = render_gc(w, gc_table)
                else:
                    if CONV["words"] == "az" and not re.fullmatch(r"[a-z]+", w):
                        stats["dropped"] += 1
                        continue
                    r = None if ("?" in w or (CONV["atw"] == "drop" and "@" in w)) else w
                if r is None:
                    stats["unreadable"] += 1
                else:
                    readable.append(r)
            if CONV["pstart"] == "pct":
                start_here = start or first
            elif CONV["pstart"] == "at":
                start_here = start or first or loc[0] == "@"
            else:
                start_here = start or first or loc[0] in "@*"
            if not readable:
                stats["lost_lines"] += 1
                if CONV["lost"] == "carry" and start_here:
                    pending_start = True
                continue
            if pending_start:
                start_here = True
                pending_start = False
            line = {"page": page, "num": num, "fileline": ln, "word": readable[0], "cls": open_class(readable[0]),
                    "sec": section[page], "nwords": len(readable)}
            pg = pages.setdefault(page, [])
            if start_here or not pg:
                pg.append([])
            pg[-1].append(line)
    return pages, stats


def roles_for(n):
    out = []
    for i in range(n):
        if n == 1:
            out.append("only")
        elif i == 0:
            out.append("first")
        elif i == n - 1:
            out.append("last")
        elif i == 1:
            out.append("second")
        else:
            out.append("middle")
    return out


def build(pages):
    """Flatten into slots, pools and edges."""
    slots = []
    edges = []
    seq = [(pg, ps) for lang in "AB" for pg, ps in pages.items() if ps[0][0]["sec"] == lang]         if CONV["order"] == "langfirst" else list(pages.items())
    for page, paras in seq:
        for para in paras:
            rl = roles_for(len(para))
            base = len(slots)
            for line, r in zip(para, rl):
                s = dict(line)
                s["role"] = r
                slots.append(s)
            for i in range(1, len(para) - 1):
                a, b = slots[base + i], slots[base + i + 1]
                p = (a["cls"], b["cls"])
                if p in PAIRSET:
                    edges.append((base + i, base + i + 1, PAIRSET[p], a["sec"]))
    return slots, edges


def pool_key(s):
    return (s["sec"], s["role"], s["cls"])


# ---------------------------------------------------------------- statistics

class Text:
    """Words per slot plus pool structure; pools fixed by observed data."""

    def __init__(self, slots, edges, words):
        self.slots = slots
        self.edges = edges
        self.words = words


class Layout:
    def __init__(self, slots, edges):
        self.slots = slots
        self.edges = edges
        keys = sorted({pool_key(s) for s in slots})
        self.keys = keys
        self.pool_of = [None] * len(slots)
        self.members = {k: [] for k in keys}
        for i, s in enumerate(slots):
            self.members[pool_key(s)].append(i)
        self.offset = {}
        off = 0
        self.pool_off = []
        self.pool_n = []
        for k in keys:
            self.offset[k] = off
            self.pool_off.append(off)
            self.pool_n.append(len(self.members[k]))
            off += len(self.members[k])
        self.total = off
        self.gidx = [0] * len(slots)
        for k in keys:
            for pos, i in enumerate(self.members[k]):
                self.gidx[i] = self.offset[k] + pos
        first = {}
        for s in slots:
            first.setdefault(pool_key(s), len(first))
        self.draw_keys = sorted(keys, key=lambda k: (k[0] if CONV["poolorder"] == "sectionfirst" else "", first[k])) if CONV["poolorder"] in ("first", "sectionfirst") else keys
        self.eA = [self.gidx[a] for a, b, c, sec in edges]
        self.eB = [self.gidx[b] for a, b, c, sec in edges]
        self.ecls = [c for a, b, c, sec in edges]
        self.esec = [sec for a, b, c, sec in edges]

    def draw_perm(self, rng):
        """Global permutation list: slot at global index g takes sorted word at gp[g]."""
        gp = [0] * self.total
        for k in self.draw_keys:
            off, n = self.offset[k], len(self.members[k])
            p = list(range(n))
            rng.shuffle(p)
            for j in range(n):
                gp[off + j] = off + p[j]
        return gp

    def sorted_inventory(self, words):
        """words: list per slot (strings). Returns list of sorted strings per global index."""
        inv = [None] * self.total
        for k in self.keys:
            ws = sorted(words[i] for i in self.members[k])
            off = self.offset[k]
            for j, w in enumerate(ws):
                inv[off + j] = w
        return inv

    def slot_words_from(self, inv, gp):
        out = [None] * len(self.slots)
        for i in range(len(self.slots)):
            out[i] = inv[gp[self.gidx[i]]]
        return out


class Intern:
    def __init__(self):
        self.ids = {}
        self.words = []

    def get(self, w):
        i = self.ids.get(w)
        if i is None:
            i = len(self.words)
            self.ids[w] = i
            self.words.append(w)
        return i


def top_sum(counter_values, k=10):
    v = sorted(counter_values)
    return sum(v[-k:])


def interp_count(sorted_vals, p_num, p_den):
    """Linear interpolation (type 7) at probability p_num/p_den; exact fraction."""
    n = len(sorted_vals)
    pos = Fraction((n - 1) * p_num, p_den)
    lo = pos.numerator // pos.denominator
    frac = pos - lo
    if lo + 1 >= n:
        return Fraction(sorted_vals[-1])
    return sorted_vals[lo] + (sorted_vals[lo + 1] - sorted_vals[lo]) * frac


def classify(top, edges, svals):
    """svals sorted draw top-ten counts. Returns label, p2.5, p97.5, p99 (as fractions of counts)."""
    p25 = interp_count(svals, 25, 1000)
    p975 = interp_count(svals, 975, 1000)
    p99 = interp_count(svals, 99, 100)
    share = Fraction(top, edges)
    if top > p99 and share >= Fraction(1, 2):
        lab = "formula"
    elif p25 <= top <= p975 or share <= Fraction(3, 10):
        lab = "spread"
    else:
        lab = "mixed"
    return lab, p25, p975, p99


def upper_tail(top, svals):
    ge = sum(1 for v in svals if v >= top)
    return Fraction(1 + ge, len(svals) + 1)


class Expect:
    """Expected word-pair counts given donor pools (exact, Fractions, or float)."""

    def __init__(self, layout, words, mutate=None):
        self.layout = layout
        L = layout
        self.edge_pools = collections.Counter()
        for a, b, c, sec in L.edges:
            self.edge_pools[(pool_key(L.slots[a]), pool_key(L.slots[b]))] += 1
        self.cnt = {k: collections.Counter(words[i] for i in L.members[k]) for k in L.keys}
        self.n = {k: len(L.members[k]) for k in L.keys}
        self.byfirst = collections.defaultdict(list)
        for (P, Q), e in self.edge_pools.items():
            if mutate == "expected" and (P, Q) == sorted(self.edge_pools)[0]:
                continue
            self.byfirst[P].append((Q, e))
        self.cache = {}
        self.fcache = {}

    def exact(self, w1, w2):
        key = (w1, w2)
        v = self.cache.get(key)
        if v is None:
            v = Fraction(0)
            for P, lst in self.byfirst.items():
                c1 = self.cnt[P].get(w1, 0)
                if not c1:
                    continue
                for Q, e in lst:
                    c2 = self.cnt[Q].get(w2, 0)
                    if c2:
                        v += Fraction(e * c1 * c2, self.n[P] * self.n[Q])
            self.cache[key] = v
        return v

    def flt(self, w1, w2):
        key = (w1, w2)
        v = self.fcache.get(key)
        if v is None:
            v = float(self.exact(w1, w2))
            self.fcache[key] = v
        return v


def edge_pairs(layout, words):
    return [(words[a], words[b]) for a, b in zip(layout.eA_slot, layout.eB_slot)]


def excess_share(pair_counts, expect, exactly=False):
    """Top ten positive differences / all positive mass. pair_counts: dict (w1,w2)->count."""
    if exactly:
        diffs = [c - expect.exact(w1, w2) for (w1, w2), c in pair_counts.items()]
        diffs = [d for d in diffs if d > 0]
        diffs.sort()
        mass = sum(diffs, Fraction(0))
        if mass == 0:
            return None
        return sum(diffs[-10:], Fraction(0)), mass
    diffs = [c - expect.flt(w1, w2) for (w1, w2), c in pair_counts.items()]
    diffs = [d for d in diffs if d > 0]
    if not diffs:
        return None
    diffs.sort()
    return sum(diffs[-10:]), sum(diffs)


# ---------------------------------------------------------------- self checks

def self_checks(mutate=None):
    log = []
    # roles on invented paragraphs
    exp = {1: ["only"], 2: ["first", "last"], 3: ["first", "second", "last"],
           4: ["first", "second", "middle", "last"], 6: ["first", "second", "middle", "middle", "middle", "last"]}
    for n, r in exp.items():
        assert roles_for(n) == r, ("roles", n)
    log.append("roles ok")
    # exhaustive expectations on a chain y>d>q (shared middle line) and a repeated-word pool
    slots = []
    words = ["a", "a", "b", "x", "y", "x", "m", "n", "m"]
    # one paragraph: lines 0..8 with classes chosen so edges are (1,2) y>d? build explicit layout
    cl = ["y", "y", "d", "q", "y", "d", "q", "d", "q"]
    sec = "A"
    roles = ["first", "second", "middle", "middle", "middle", "middle", "middle", "middle", "last"]
    for i, (c, r) in enumerate(zip(cl, roles)):
        slots.append({"cls": c, "role": r, "sec": sec, "word": words[i], "page": "t", "num": i, "fileline": i})
    edges = []
    for i in range(1, 8):
        p = (slots[i]["cls"], slots[i + 1]["cls"])
        if p in PAIRSET:
            edges.append((i, i + 1, PAIRSET[p], sec))
    L = Layout(slots, edges)
    ex = Expect(L, words, mutate)
    inv = L.sorted_inventory(words)
    total = collections.defaultdict(Fraction)
    nperm = 0
    pool_perms = [list(itertools.permutations(range(n))) for n in L.pool_n]
    for combo in itertools.product(*pool_perms):
        gp = [0] * L.total
        for off, p in zip(L.pool_off, combo):
            for j, v in enumerate(p):
                gp[off + j] = off + v
        w = L.slot_words_from(inv, gp)
        for a, b in zip(L.eA, L.eB):
            pass
        for a, b, c, s in edges:
            total[(w[a], w[b])] += 1
        nperm += 1
    for pr, v in total.items():
        assert Fraction(v, nperm) == ex.exact(*pr), ("expected", pr, Fraction(v, nperm), ex.exact(*pr))
    assert sum(ex.exact(*pr) for pr in list(total)) == len(edges), "expected total"
    log.append("expected counts match %d exhaustive permutations (%d edges, shared endpoints)" % (nperm, len(edges)))
    # fast top-ten against direct dictionary count
    rng = random.Random(5)
    for _ in range(200):
        vals = [rng.randrange(1, 6) for _ in range(rng.randrange(1, 30))]
        direct = 0
        d = {i: v for i, v in enumerate(vals)}
        for k in sorted(d, key=lambda k: (-d[k], k))[:10]:
            direct += d[k]
        fast = top_sum(vals, 9 if mutate == "rank" else 10)
        assert fast == direct, ("rank", vals)
    log.append("top-ten calculation matches dictionary count")
    return log


# ---------------------------------------------------------------- main run

def round_half_up(x):
    return int(math.floor(x + 0.5))


def make_plant(layout, base_words, rng, kind, mutate=None):
    """Return (words, plant_target, affected, feasible, capacity)."""
    E = len(layout.edges)
    slots = layout.slots
    if kind == "sixty":
        target = round_half_up(0.6 * E)
        if mutate == "plant":
            target = round_half_up(0.3 * E)
        chosen = rng.sample(range(E), target)
        words = list(base_words)
        inv = {}
        for e in chosen:
            a, b, c, sec = layout.edges[e]
            for s in (a, b):
                words[s] = "%" + slots[s]["cls"]
        affected = sum(1 for a, b, c, sec in layout.edges
                       if words[a].startswith("%") and words[b].startswith("%"))
        return words, target, affected, True, E
    # single
    target = round_half_up(0.2 * E)
    count = collections.Counter(c for a, b, c, sec in layout.edges)
    best = max(range(len(PAIRS)), key=lambda i: (count[i], -i))
    cap = count[best]
    if cap < target:
        return None, target, 0, False, cap
    cand = [e for e, (a, b, c, sec) in enumerate(layout.edges) if c == best]
    chosen = rng.sample(cand, target)
    words = list(base_words)
    for e in chosen:
        a, b, c, sec = layout.edges[e]
        words[a] = "%1" + PAIRS[best][0]
        words[b] = "%2" + PAIRS[best][1]
    affected = sum(1 for a, b, c, sec in layout.edges
                   if words[a].startswith("%") and words[b].startswith("%"))
    return words, target, affected, True, cap


def run_reading(name, layout, words0, draws, mutate=None):
    L = layout
    E = len(L.edges)
    res = {"reading": name, "edges": E}
    # observed inventory
    inv0 = L.sorted_inventory(words0)
    # clean shuffles from Random(1679), plants from the same stream; singles from Random(2679)
    rc = random.Random(1679)
    rs = random.Random(2679)
    texts = {"obs": words0}
    plan = []
    for t in range(20):
        gp = L.draw_perm(rc)
        base = L.slot_words_from(inv0, gp)
        texts["clean%d" % t] = base
        pw, ptarget, paff, _, _ = make_plant(L, base, rc, "sixty", mutate)
        texts["plant%d" % t] = pw
        sw, starget, saff, feas, cap = make_plant(L, base, rs, "single", mutate)
        plan.append({"trial": t + 1, "plant_target": ptarget, "plant_affected": paff, "single_target": starget,
                     "single_affected": saff, "single_feasible": feas, "single_capacity": cap})
        if feas:
            texts["single%d" % t] = sw
    names = list(texts)
    intern = Intern()
    sorted_ids = {}
    ids_obs = {}
    # per text: id inventory (global index -> id) and observed slot ids
    invs = {}
    slot_ids = {}
    for nm in names:
        w = texts[nm]
        inv = L.sorted_inventory(w)
        invs[nm] = [intern.get(x) for x in inv]
        slot_ids[nm] = [intern.get(x) for x in w]
    M = len(intern.words) + 1
    obs_counts = {}
    obs_pair_str = collections.Counter()
    for nm in names:
        c = collections.Counter(slot_ids[nm][a] * M + slot_ids[nm][b] for a, b, cc, s in L.edges)
        obs_counts[nm] = c
    tops_obs = {nm: top_sum(obs_counts[nm].values()) for nm in names}
    # draws
    rng = random.Random(679)
    tops = {nm: [] for nm in names}
    ex_obs = Expect(L, words0, mutate)
    exshare = []
    exmass_none = 0
    eA, eB = L.eA, L.eB
    obs_pairs_cache = {}
    ex_inv_strs = L.sorted_inventory(words0)
    intern_words = intern.words
    for d in range(draws):
        gp = L.draw_perm(rng)
        for nm in names:
            inv = invs[nm]
            ids = [inv[gp[g]] for g in range(L.total)]
            pairs = [ids[a] * M + ids[b] for a, b in zip(eA, eB)]
            c = collections.Counter(pairs)
            tops[nm].append(top_sum(c.values(), 9 if mutate == "rank" else 10))
            if nm == "obs":
                pc = {}
                for key, v in c.items():
                    pc[(intern_words[key // M], intern_words[key % M])] = v
                r = excess_share(pc, ex_obs)
                if r is None:
                    exshare.append(None)
                else:
                    exshare.append(r[0] / r[1])
    res["tops"] = tops
    res["tops_obs"] = tops_obs
    res["plan"] = plan
    res["exshare"] = exshare
    res["texts"] = {k: texts[k] for k in ("obs",)}
    res["obs_counts"] = {(intern_words[k // M], intern_words[k % M]): v for k, v in obs_counts["obs"].items()}
    return res


# ---------------------------------------------------------------- reports

def fmt(x, nd):
    return ("%." + str(nd) + "f") % float(x)


def observed_report(name, layout, words, stats, pages):
    L = layout
    E = len(L.edges)
    lines = collections.Counter(s["sec"] for s in L.slots)
    paras = collections.Counter()
    for p, ps in pages.items():
        for para in ps:
            paras[para[0]["sec"]] += 1
    out = []
    out.append("## %s" % name)
    out.append("")
    out.append("Paragraphs A %d, B %d; lines A %d, B %d; tokens %d, unreadable %d, lost lines %d; edges %d" % (
        paras["A"], paras["B"], lines["A"], lines["B"], stats["tokens"], stats["unreadable"], stats["lost_lines"], E))
    out.append("")
    out.append("| Pair | A | B | Pooled |")
    out.append("| --- | --- | --- | --- |")
    cnt = collections.defaultdict(collections.Counter)
    for a, b, c, sec in L.edges:
        cnt[c][sec] += 1
    ta = tb = 0
    for i, p in enumerate(PAIRS):
        out.append("| %s>%s | %d | %d | %d |" % (p[0], p[1], cnt[i]["A"], cnt[i]["B"], cnt[i]["A"] + cnt[i]["B"]))
        ta += cnt[i]["A"]
        tb += cnt[i]["B"]
    out.append("| All | %d | %d | %d |" % (ta, tb, ta + tb))
    out.append("")
    pc = collections.Counter((words[a], words[b]) for a, b, c, s in L.edges)
    top = sorted(pc.items(), key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))[:10]
    topsum = sum(v for k, v in top)
    ex = Expect(L, words)
    exr = excess_share(pc, ex, exactly=True)
    pos = sum(1 for (w1, w2), c in pc.items() if c - ex.exact(w1, w2) > 0)
    out.append("Distinct word pairs %d; top-ten %d / %d = %s; positive types %d" % (
        len(pc), topsum, E, fmt(Fraction(topsum, E), 6), pos))
    if exr:
        out.append("Positive excess top-ten / mass %s / %s = %s" % (fmt(exr[0], 4), fmt(exr[1], 4), fmt(exr[0] / exr[1], 6)))
    out.append("")
    out.append("| Ranking | Rank | Above | Below | Observed | Expected | Difference |")
    out.append("| --- | --- | --- | --- | --- | --- | --- |")
    for r, ((w1, w2), c) in enumerate(top, 1):
        e = ex.exact(w1, w2)
        out.append("| Raw | %d | %s | %s | %d | %s | %+.5f |" % (r, w1, w2, c, fmt(e, 5), float(c - e)))
    diffs = sorted(((c - ex.exact(w1, w2), w1, w2, c) for (w1, w2), c in pc.items() if c - ex.exact(w1, w2) > 0),
                   key=lambda t: (-t[0], t[1], t[2]))[:10]
    for r, (d, w1, w2, c) in enumerate(diffs, 1):
        out.append("| Excess | %d | %s | %s | %d | %s | %+.5f |" % (r, w1, w2, c, fmt(ex.exact(w1, w2), 5), float(d)))
    out.append("")
    return out, pc, topsum, exr


def write_edges(path, layout, words, name):
    L = layout
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        fh.write("reading,page,upper_locus,lower_locus,upper_fileline,lower_fileline,section,pair,above,below\n")
        for a, b, c, sec in L.edges:
            sa, sb = L.slots[a], L.slots[b]
            fh.write("%s,%s,%d,%d,%d,%d,%s,%s>%s,%s,%s\n" % (name, sa["page"], sa["num"], sb["num"], sa["fileline"],
                                                           sb["fileline"], sec, PAIRS[c][0], PAIRS[c][1],
                                                           words[a], words[b]))


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dl")
    ap.add_argument("wt")
    ap.add_argument("out")
    ap.add_argument("--phase", default="full")
    ap.add_argument("--draws", type=int, default=N_DRAWS)
    ap.add_argument("--mutate", default=None)
    ap.add_argument("--set", action="append", default=[])
    ns = ap.parse_args(argv)
    for kv in ns.set:
        k, v = kv.split("=", 1)
        CONV[k] = v
    dl, wt, out, phase, draws, mutate = ns.dl, ns.wt, ns.out, ns.phase, ns.draws, ns.mutate
    lower_priority()
    os.makedirs(out, exist_ok=True)
    logs = self_checks(mutate)
    gc = json.load(open(os.path.join(wt, "results/t442/t442b_tables.json")))["GC"]
    report = ["# T1263 observed counts", "", "Conventions: %s" % json.dumps(CONV, sort_keys=True), ""]
    report += ["Self-checks: " + "; ".join(logs), ""]
    data = {}
    for name in READINGS:
        pages, stats = load(os.path.join(dl, "ivtff", FILES[name]), gc if name == "GC2a" else None)
        slots, edges = build(pages)
        L = Layout(slots, edges)
        words = [s["word"] for s in slots]
        rep, pc, topsum, exr = observed_report(name, L, words, stats, pages)
        report += rep
        write_edges(os.path.join(out, "edges_%s.csv" % name), L, words, name)
        data[name] = (L, words, topsum, exr)
    open(os.path.join(out, "observed.md"), "w", newline="\n", encoding="utf-8").write("\n".join(report) + "\n")
    if phase == "load":
        return 0
    return full(out, data, draws, mutate)


def full(out, data, draws, mutate):
    lines = ["# T1263 null and controls", ""]
    summary = {}
    for name in READINGS:
        L, words, topsum, exr = data[name]
        E = len(L.edges)
        res = run_reading(name, L, words, draws, mutate)
        tops = res["tops"]
        s_obs = sorted(tops["obs"])
        top_obs = res["tops_obs"]["obs"]
        lab, p25, p975, p99 = classify(top_obs, E, s_obs)
        pu = upper_tail(top_obs, s_obs)
        ex_s = [v for v in res["exshare"] if v is not None]
        exs = sorted(ex_s)
        exobs = float(exr[0] / exr[1])
        eps = 1e-9
        ge = sum(1 for v in exs if v >= exobs - eps)
        near = sum(1 for v in exs if abs(v - exobs) <= eps)
        pe = Fraction(1 + ge, len(exs) + 1)

        def pct(v, num, den):
            pos = (len(v) - 1) * num / den
            lo = int(pos)
            return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (pos - lo)
        e25, e975, e99 = pct(exs, 25, 1000), pct(exs, 975, 1000), pct(exs, 99, 100)
        if exobs > e99 and exobs >= 0.5:
            elab = "formula"
        elif e25 <= exobs <= e975 or exobs <= 0.3:
            elab = "spread"
        else:
            elab = "mixed"
        # controls
        clean_calls = 0
        plant_calls = 0
        single_calls = 0
        single_feas = 0
        rows = []
        for t in range(20):
            row = {"trial": t + 1}
            for kind in ("clean", "plant", "single"):
                nm = "%s%d" % (kind, t)
                if nm not in tops:
                    row[kind] = None
                    continue
                sv = sorted(tops[nm])
                lab_t, _, _, p99_t = classify(res["tops_obs"][nm], E, sv)
                row[kind] = (Fraction(res["tops_obs"][nm], E), lab_t, p99_t / E)
            clean_calls += row["clean"][1] == "formula"
            plant_calls += row["plant"][1] == "formula"
            if row["single"] is not None:
                single_feas += 1
                single_calls += row["single"][1] == "formula"
            rows.append(row)
        pl = res["plan"]
        lines.append("## %s" % name)
        lines.append("")
        lines.append("| Measure | Edges | Top-ten | Share | P2.5 | P97.5 | P99 | Upper | Verdict |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        lines.append("| Raw | %d | %d | %s | %s | %s | %s | %s | %s |" % (
            E, top_obs, fmt(Fraction(top_obs, E), 6), fmt(p25 / E, 6), fmt(p975 / E, 6), fmt(p99 / E, 6), fmt(pu, 6), lab))
        lines.append("| Excess | %d | %s | %s | %s | %s | %s | %s | %s |" % (
            E, fmt(exr[0], 4), fmt(exobs, 6), fmt(e25, 6), fmt(e975, 6), fmt(e99, 6), fmt(pe, 6), elab))
        lines.append("")
        lines.append("Excess share draws within 1e-9 of observed: %d; undefined draws: %d" % (near, draws - len(ex_s)))
        lines.append("")
        lines.append("| Trial | Clean | Clean-call | Affected | Plant | P99 | Plant-call | Single | P99 | Single-call |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for row, p in zip(rows, pl):
            c, pt, sg = row["clean"], row["plant"], row["single"]
            lines.append("| %d | %s | %s | %d | %s | %s | %s | %s | %s | %s |" % (
                row["trial"], fmt(c[0], 5), c[1], p["plant_affected"], fmt(pt[0], 5), fmt(pt[2], 5), pt[1],
                fmt(sg[0], 5) if sg else "—", fmt(sg[2], 5) if sg else "—", sg[1] if sg else "infeasible"))
        lines.append("")
        lines.append("Formula calls for %s: clean %d/20, planted %d/20, single %s. Plant target %d, single target %d, "
                     "largest class count %d." % (name, clean_calls, plant_calls,
                                                  "infeasible" if not single_feas else "%d/%d" % (single_calls, single_feas),
                                                  pl[0]["plant_target"], pl[0]["single_target"], pl[0]["single_capacity"]))
        lines.append("")
        summary[name] = {"edges": E, "top": top_obs, "label": lab, "p25": float(p25 / E), "p975": float(p975 / E),
                         "p99": float(p99 / E), "upper": float(pu), "upper_frac": str(pu),
                         "excess_share": exobs, "excess_label": elab, "excess_p25": e25, "excess_p975": e975,
                         "excess_p99": e99, "excess_upper": float(pe), "clean_calls": clean_calls,
                         "plant_calls": plant_calls, "single_calls": single_calls, "single_feasible": single_feas,
                         "plant_target": pl[0]["plant_target"], "single_target": pl[0]["single_target"],
                         "capacity": pl[0]["single_capacity"], "sorted_tops": s_obs, "sorted_excess": exs,
                         "rank_bands": rank_bands(s_obs), "excess_bands": rank_bands(exs),
                         "excess_ge": ge, "excess_near": near, "excess_n": len(exs)}
    open(os.path.join(out, "null.md"), "w", newline="\n", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(summary, open(os.path.join(out, "summary.json"), "w", newline="\n"), indent=1, sort_keys=True)
    return 0


def rank_bands(sv):
    n = len(sv)
    out = {}
    for label, p in (("p25", 0.025), ("p975", 0.975), ("p99", 0.99)):
        s = math.sqrt(n * p * (1 - p))
        lo = max(0, int(math.floor(n * p - 3 * s)))
        hi = min(n - 1, int(math.ceil(n * p + 3 * s)))
        out[label] = [sv[lo], sv[hi]]
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
