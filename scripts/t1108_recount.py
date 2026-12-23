"""T1108: independent recount of T772's plant-stem restart test. Standard library only.

usage: python3 -I -B t1108_recount.py IVTFF_DIR OUT_DIR [--variant name=value ...] [--tag TAG]
Writes OUT_DIR/units_<reading>_<tag>.csv and OUT_DIR/summary_<tag>.json.
"""
import sys, re, json, random, hashlib, os
from collections import defaultdict

PAIRS = {("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")}
DEFAULT = dict(comma="break", tilde="join", alt="0", para="markers", pt="keep", glyph="units",
               gappos="between", cls="glyph")
SEED = 1108
B_BOOT = 2000
N_PERM = 10000

LOCUS = re.compile(r"^<(f[0-9a-z]+)\.(\d+)[a-z]*,([@+*=&])(\w)(\w)>\s*(.*)$")
HEAD = re.compile(r"^<(f[0-9a-z]+)>\s+<!(.*)>")
GL_UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
GAP = "\x01"


def clean(text, v):
    text = text.replace("<->", GAP)
    text = text.replace("<~>", "" if v["tilde"] == "join" else ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = text.replace("{", "").replace("}", "")
    k = 0 if v["alt"] == "0" else 1
    while True:
        new = re.sub(r"\[([^:\]\[]*):([^\]\[]*)\]", lambda m: m.group(1 + k), text)
        if new == text:
            break
        text = new
    text = text.replace("'", "")
    text = re.sub(r"@\d+;", "X", text)
    return text


def words(text, v):
    """list of (word, gap_before) for non-empty words."""
    seps = "." if v["comma"] == "join" else ".,"
    if v["comma"] == "join":
        text = text.replace(",", "")
    out, cur, gap = [], "", False
    for ch in text:
        if ch == GAP:
            if cur:
                out.append((cur, gap_flag[0]))
                cur = ""
            gap_flag[0] = True
        elif ch in seps:
            if cur:
                out.append((cur, gap_flag[0]))
                cur = ""
                gap_flag[0] = False
        else:
            cur += ch
    if cur:
        out.append((cur, gap_flag[0]))
    return out


gap_flag = [False]


def line_words(text, v):
    gap_flag[0] = False
    t = clean(text, v)
    # a gap with no following word on the line is trailing; track via words()
    ws = words(t, v)
    return ws


def glyph(w, v):
    if v["glyph"] == "units":
        for u in GL_UNITS:
            if w.startswith(u):
                return u
    return w[0]


def load(path, v):
    """pages: {folio: dict(lang, lines=[(lineno_in_file, locus, text)])}"""
    pages = {}
    order = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for no, raw in enumerate(f, 1):
            raw = raw.rstrip("\n")
            if raw.startswith("#"):
                continue
            m = HEAD.match(raw)
            if m:
                lang = re.search(r"\$L=(\w)", m.group(2))
                cur = m.group(1)
                pages[cur] = dict(lang=lang.group(1) if lang else "?", lines=[])
                order.append(cur)
                continue
            m = LOCUS.match(raw)
            if m and cur is not None:
                pages[cur]["lines"].append(dict(file_line=no, folio=m.group(1), n=int(m.group(2)),
                                                a=m.group(3), b=m.group(4), c=m.group(5),
                                                text=m.group(6)))
    return pages, order


def paragraphs(page, v):
    paras, cur = [], None
    for ln in page["lines"]:
        if ln["b"] != "P":
            continue
        if v["pt"] == "drop" and ln["c"] == "t":
            continue
        txt = ln["text"]
        if v["para"] == "markers":
            start = "<%>" in txt
        elif v["para"] == "markers_at":
            start = "<%>" in txt or ln["a"] == "@"
        else:
            start = ln["a"] in "@*"
        if start or cur is None:
            cur = []
            paras.append(cur)
        cur.append(ln)
        if v["para"] in ("markers", "markers_at") and "<$>" in txt:
            cur = None
        elif v["para"] == "codes" and ln["a"] == "=":
            cur = None
    return paras


def first_gap_restart(ws, v):
    """index of restart word or None. needs a word before and after the gap."""
    for i, (w, g) in enumerate(ws):
        if g and i > 0:
            return i
        if g and i == 0 and v["gappos"] == "any":
            return i
    return None


T658 = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
T658_CLASSES = {"q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f"}


def opener_class(g, v):
    if v["cls"] == "glyph":
        return g
    g = T658.get(g, g)
    return g if g in T658_CLASSES else "other"


def build_units(pages, order, v, langs=("A", "B")):
    units = []
    stats = defaultdict(int)
    for fo in order:
        pg = pages[fo]
        if pg["lang"] not in langs:
            continue
        for para in paragraphs(pg, v):
            lw = [line_words(ln["text"], v) for ln in para]
            for i in range(len(para) - 1):
                stats["pairs"] += 1
                a, b = lw[i], lw[i + 1]
                if not a or not b:
                    stats["empty"] += 1
                    continue
                r = first_gap_restart(a, v)
                if r is None:
                    stats["nogap"] += 1
                    continue
                up_open, restart, low = a[0][0], a[r][0], b[0][0]
                bad = ("opener_unread" if up_open[0] == "?" else "restart_unread" if restart[0] == "?"
                       else "lower_unread" if low[0] == "?" else None)
                if bad:
                    stats[bad] += 1
                    continue
                units.append(dict(folio=fo, file_line=para[i]["file_line"], n=para[i]["n"],
                                  first_of_para=(i == 0), split_below=any(g for _, g in b[1:]),
                                  opener=glyph(up_open, v), cls=opener_class(glyph(up_open, v), v), restart=glyph(restart, v),
                                  lower=glyph(low, v), words=(up_open, restart, low)))
    stats["units"] = len(units)
    return units, dict(stats)


def total(units, key):
    return sum((u[key], u["lower"]) in PAIRS for u in units)


def exact_E(units, key, hold_class):
    groups = defaultdict(list)
    for u in units:
        groups[(u["folio"], u["cls"] if hold_class else None)].append(u)
    per_page = defaultdict(float)
    for (fo, _), g in groups.items():
        cnt = sum((a[key], b["lower"]) in PAIRS for a in g for b in g)
        per_page[fo] += cnt / len(g)
    return per_page


def per_page_O(units, key):
    d = defaultdict(int)
    for u in units:
        d[u["folio"]] += (u[key], u["lower"]) in PAIRS
    return d


def mc_null(units, key, hold_class, rng, n):
    groups = defaultdict(list)
    for u in units:
        groups[(u["folio"], u["cls"] if hold_class else None)].append(u)
    gl = [([(u[key]) for u in g], [u["lower"] for u in g]) for g in groups.values()]
    out = []
    for _ in range(n):
        t = 0
        for ups, lows in gl:
            s = lows[:]
            rng.shuffle(s)
            t += sum((a, b) in PAIRS for a, b in zip(ups, s))
        out.append(t)
    return out


def pct(sorted_vals, q):
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def boot(O_p, E_p, pages, rng, n):
    rs = []
    for _ in range(n):
        so = se = 0.0
        for _ in pages:
            p = pages[rng.randrange(len(pages))]
            so += O_p.get(p, 0)
            se += E_p.get(p, 0.0)
        rs.append(so / se)
    rs.sort()
    return pct(rs, 0.025), pct(rs, 0.975)


def analyze(units, key, hold_class, seed, with_mc=True):
    O = total(units, key)
    Ep = exact_E(units, key, hold_class)
    E = sum(Ep.values())
    res = dict(O=O, E=E, OE=O / E if E else None)
    if with_mc:
        rng = random.Random(seed)
        nulls = mc_null(units, key, hold_class, rng, N_PERM)
        res["p"] = (sum(x >= O for x in nulls) + 1) / (N_PERM + 1)
        res["null_mean_mc"] = sum(nulls) / len(nulls)
        Op = per_page_O(units, key)
        pages = sorted({u["folio"] for u in units})
        lo, hi = boot(Op, Ep, pages, random.Random(seed + 1), B_BOOT)
        res["lo"], res["hi"] = lo, hi
    return res


def main():
    args = sys.argv[1:]
    ivtff, out = args[0], args[1]
    v = dict(DEFAULT)
    tag = "primary"
    seed = SEED
    rest = args[2:]
    i = 0
    while i < len(rest):
        if rest[i] == "--variant":
            k, val = rest[i + 1].split("=")
            v[k] = val
            i += 2
        elif rest[i] == "--tag":
            tag = rest[i + 1]
            i += 2
        elif rest[i] == "--seed":
            seed = int(rest[i + 1])
            i += 2
        else:
            raise SystemExit("bad arg " + rest[i])
    os.makedirs(out, exist_ok=True)
    plan_sha = hashlib.sha256(open(os.path.join(out, "plan.md"), "rb").read()).hexdigest()
    summary = dict(tag=tag, variant=v, seed=seed, plan_sha256=plan_sha, readings={})
    for rd, fn in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        pages, order = load(os.path.join(ivtff, fn), v)
        units, stats = build_units(pages, order, v)
        with open(os.path.join(out, f"units_{rd}_{tag}.csv"), "w") as f:
            f.write("file,file_line,folio,line,first_of_para,split_below,opener,restart,lower,words,seven_restart,seven_opener\n")
            for u in units:
                f.write(f"{fn},{u['file_line']},{u['folio']},{u['n']},{int(u['first_of_para'])},"
                        f"{int(u['split_below'])},{u['opener']},{u['restart']},{u['lower']},"
                        f"{'|'.join(u['words'])},{int((u['restart'], u['lower']) in PAIRS)},"
                        f"{int((u['opener'], u['lower']) in PAIRS)}\n")
        r = dict(stats=stats, pages=len({u["folio"] for u in units}),
                 first_of_para=sum(u["first_of_para"] for u in units),
                 split_below=sum(u["split_below"] for u in units))
        for name, key, hc in (("control_page", "opener", False), ("restart_page", "restart", False),
                              ("restart_class", "restart", True)):
            r[name] = analyze(units, key, hc, seed)
        summary["readings"][rd] = r
    with open(os.path.join(out, f"summary_{tag}.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    print(json.dumps({k: (v_ if k != "readings" else {
        rd: {kk: vv for kk, vv in r.items()} for rd, r in v_.items()}) for k, v_ in summary.items()},
        indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
