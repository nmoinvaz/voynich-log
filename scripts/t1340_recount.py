#!/usr/bin/env python3
"""T1340: independent recount of T653 (first-glyph agreement of ZL3b, IT2a and GC2a).

usage: python3 -I -B scripts/t1340_recount.py DL WT OUT [--set k=v ...] [--no-se] [--mutate=NAME]
DL = folder with ivtff/ (relative paths keep home folders out of outputs); WT = worktree root.
Toggles (--set): tilde=split|join, pages=rv|all, opening=first|readable, para=pct|at|both, sec_reader=t632|t442
"""
import ctypes, json, math, os, random, re, sys
from fractions import Fraction
from collections import Counter, defaultdict

try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

OPT = dict(tilde="split", pages="rv", opening="first", ref_opening="readable", para="both", boot="randrange", order="name", sec_reader="t632", ztilde="join")
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOC = re.compile(r"^<(f[^>.\s]+)\.(\d+)([^,>]*),(.)(.)(.)>\s*(.*?)\s*$")
HDR = re.compile(r"^<(f[^>.\s]+)>\s+<!(.*)>\s*$")
PAGE_RV = re.compile(r"^f\d+[rv]\d?$")
SECT = ("A", "B")


def load_gc_table(wt):
    with open(os.path.join(wt, "results/t442/t442b_tables.json"), encoding="utf8") as f:
        return json.load(f)["GC"]


def read_file(path):
    pages = {}   # page -> dict(L=section, lines=[(n, marker, ptype, body)])
    order = []
    cur = None
    with open(path, encoding="latin-1") as f:
        for ln in f:
            ln = ln.rstrip("\r\n")
            if ln.startswith("#") or not ln.strip():
                continue
            h = HDR.match(ln)
            if h:
                vars_ = dict(re.findall(r"\$(\w)=(\S+)", h.group(2)))
                cur = {"L": vars_.get("L"), "lines": []}
                pages[h.group(1)] = cur
                order.append(h.group(1))
                continue
            m = LOC.match(ln)
            if m and cur is not None and m.group(1) in pages:
                pg = m.group(1)
                pages[pg]["lines"].append((int(m.group(2)), m.group(4), m.group(5), m.group(7), m.group(3)))
    return pages, order


def clean(body, tilde):
    body = re.sub(r"<!.*?>", "", body)
    body = re.sub(r"<@H=\d+>", "", body)
    body = body.replace("<%>", "").replace("<$>", "")
    body = body.replace("<->", "." )
    body = body.replace("<~>", "." if tilde == "split" else "")
    body = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", body)
    body = body.replace("{", "").replace("}", "")
    return body


def words_eva(body, tilde):
    b = clean(body, tilde)
    return [w for w in re.split(r"[.,\s]+", b) if w]


GCUNIT = re.compile(r"@\d+;|.", re.S)


def words_gc(body, tilde, table):
    out = []
    for w in re.split(r"[.,\s]+", clean(body, tilde)):
        if not w:
            continue
        s = []
        for u in GCUNIT.findall(w):
            s.append(table.get(u, "?"))
        out.append("".join(s))
    return out


def readable(w):
    return re.fullmatch(r"[a-z]+", w) is not None


def glyph(w):
    return TOK.match(w).group(0)


def inventory(pages, order, kind, tilde, table=None, pagefilter="rv", sections=None):
    """returns {(page,n): (words, marker, flag_pct)} for P loci"""
    out = {}
    for pg in order:
        d = pages[pg]
        if pagefilter == "rv" and not PAGE_RV.match(pg):
            continue
        for n, mk, ty, body, _suf in d["lines"]:
            if ty != "P":
                continue
            ws = words_gc(body, tilde, table) if kind == "GC" else words_eva(body, tilde)
            out[(pg, n)] = (ws, mk, "<%>" in body)
    return out


def percentile(sorted_vals, p):
    k = (len(sorted_vals) - 1) * p / 100.0
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return sorted_vals[int(k)]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def agree_table(secmap, Z, I, G):
    """Z, I, G: {(page,n): words}. returns per-section stats and per-page lists."""
    inv = {s: Counter() for s in ("A", "B", "AB")}
    cov = {s: Counter() for s in ("A", "B", "AB")}
    pages = {s: defaultdict(lambda: [0, 0, 0, 0]) for s in ("A", "B", "AB")}
    keptlines = []
    keys = sorted(Z, key=lambda k: (k[0], k[1])) if OPT["order"] == "name" else list(Z)
    for key in keys:
        sec = secmap[key[0]]
        zl = Z[key]
        il = I.get(key)
        gl = G.get(key)
        secs = (sec, "AB")
        for s in secs:
            inv[s]["lines"] += 1
            cov[s]["first_zl"] += 1
            cov[s]["rest_zl"] += max(len(zl) - 1, 0)
        if il is None or gl is None:
            for s in secs:
                inv[s]["missing"] += 1
            continue
        if not (len(zl) == len(il) == len(gl)) or len(zl) == 0:
            for s in secs:
                inv[s]["unequal"] += 1
            continue
        n = len(zl)
        for s in secs:
            inv[s]["equal"] += 1
            cov[s]["first_eq"] += 1
            cov[s]["rest_eq"] += n - 1
        comp = [readable(zl[i]) and readable(il[i]) and readable(gl[i]) for i in range(n)]
        agr = [comp[i] and glyph(zl[i]) == glyph(il[i]) == glyph(gl[i]) for i in range(n)]
        rest_comp = sum(comp[1:])
        for s in secs:
            cov[s]["first_ra"] += 1 if comp[0] else 0
            cov[s]["rest_ra"] += rest_comp
        if not comp[0]:
            for s in secs:
                inv[s]["unreadable_open"] += 1
            continue
        if rest_comp == 0:
            for s in secs:
                inv[s]["no_rest"] += 1
            continue
        rest_agr = sum(agr[1:])
        for s in secs:
            inv[s]["kept"] += 1
            cov[s]["first_used"] += 1
            cov[s]["rest_used"] += rest_comp
            p = pages[s][key[0]]
            p[0] += 1 if agr[0] else 0
            p[1] += 1
            p[2] += rest_agr
            p[3] += rest_comp
        keptlines.append((key, agr[0]))
    return inv, cov, pages, keptlines


def boot_once(pagelist, rng, draws=2000):
    P = len(pagelist)
    gaps = []
    for _ in range(draws):
        a = b = c = d = 0
        picks = rng.choices(range(P), k=P) if OPT["boot"] == "choices" else [rng.randrange(P) for _i in range(P)]
        for i in picks:
            p = pagelist[i]
            a += p[0]; b += p[1]; c += p[2]; d += p[3]
        gaps.append(100.0 * (a / b - c / d))
    gaps.sort()
    return gaps


def interval(pagelist, seed, draws=2000):
    g = boot_once(pagelist, random.Random(seed), draws)
    return percentile(g, 2.5), percentile(g, 97.5)


def decide(gap, lo, hi):
    if gap <= -5 and (lo > 0 or hi < 0):
        return "less reliable"
    if lo >= -3 and hi <= 3:
        return "as reliable"
    return "undecided"


def fmt3(x):
    return "%+.3f" % x


def pct3(x, n):
    return "%.3f%%" % (100.0 * x / n)


def stats_rows(pages, inv, cov, draws, seed=653):
    rows = {}
    for s in ("A", "B", "AB"):
        pl = list(pages[s].values())
        fx = sum(p[0] for p in pl); fn = sum(p[1] for p in pl)
        rx = sum(p[2] for p in pl); rn = sum(p[3] for p in pl)
        gap = 100.0 * (fx / fn - rx / rn)
        lo, hi = interval(pl, seed, draws)
        rows[s] = dict(pages=len(pl), fx=fx, fn=fn, rx=rx, rn=rn, gap=gap, lo=lo, hi=hi, decision=decide(gap, lo, hi))
    return rows


def prio():
    pass


# ---------------- secondary (T632-style reader) ----------------

def sec_lines(pages, order, kind, table, tilde):
    """{(page,n): (words, is_first_of_paragraph)} for P loci on rv pages"""
    out = {}
    for pg in order:
        if not PAGE_RV.match(pg):
            continue
        for n, mk, ty, body, _s in pages[pg]["lines"]:
            if ty != "P":
                continue
            ws = words_gc(body, tilde, table) if kind == "GC" else words_eva(body, tilde)
            para = {"pct": "<%>" in body, "at": mk == "@", "both": ("<%>" in body) or mk == "@"}[OPT["para"]]
            out[(pg, n)] = (ws, para)
    return out


def opening_of(ws, mode=None):
    if (mode or OPT["opening"]) == "first":
        return ws[0] if ws and readable(ws[0]) else None
    for w in ws:
        if readable(w):
            return w
    return None


def share_rows(secmap, ZS, IS, GS, keptkeys):
    """returns table rows: sample -> section -> glyph -> (open,total)"""
    res = {}
    samples = {"T632": None, "Test": None, "Test-unanimous": None, "All-unanimous": None}
    def collect(keys, need_unan, mode=None):
        out = {s: {g: [0, 0] for g in ("y", "t", "ch")} for s in SECT}
        for key in keys:
            zws, para = ZS[key]
            if para:
                continue
            sec = secmap[key[0]]
            if sec not in SECT:
                continue
            zo = opening_of(zws, mode)
            if need_unan:
                io = opening_of(IS[key][0], mode) if key in IS else None
                go = opening_of(GS[key][0], mode) if key in GS else None
                if zo is None or io is None or go is None:
                    continue
                if not (glyph(zo) == glyph(io) == glyph(go)):
                    continue
            for w in zws:
                if readable(w):
                    g = glyph(w)
                    if g in out[sec]:
                        out[sec][g][1] += 1
            if zo is not None:
                g = glyph(zo)
                if g in out[sec]:
                    out[sec][g][0] += 1
        return out
    allz = [k for k in ZS if secmap.get(k[0]) in SECT]
    ref = collect(allz, False, OPT["ref_opening"])
    test = collect([k for k in keptkeys if k in ZS], False)
    tun = collect([k for k in keptkeys if k in ZS], True)
    aun = collect(allz, True)
    return ref, test, tun, aun


def main():
    args = sys.argv[1:]
    toggles = {}
    flags = set()
    pos = []
    for a in args:
        if a == "--set":
            continue
        if a.startswith("--mutate="):
            flags.add(a)
        elif a.startswith("--"):
            flags.add(a)
        else:
            pos.append(a)
    # --set k=v
    i = 0
    clean_args = []
    while i < len(args):
        if args[i] == "--set":
            k, v = args[i + 1].split("=")
            OPT[k] = v
            i += 2
        else:
            clean_args.append(args[i]); i += 1
    pos = [a for a in clean_args if not a.startswith("--")]
    DL, WT, OUT = pos
    run(DL, WT, OUT, flags)


def run(DL, WT, OUT, flags):
    table = load_gc_table(WT)
    zp, zo_ = read_file(os.path.join(DL, "ZL3b-n.txt"))
    ip, io_ = read_file(os.path.join(DL, "IT2a-n.txt"))
    gp, go_ = read_file(os.path.join(DL, "GC2a-n.txt"))
    tilde = OPT["tilde"]
    secmap = {pg: zp[pg]["L"] for pg in zo_ if zp[pg]["L"] in SECT and (OPT["pages"] == "all" or PAGE_RV.match(pg))}
    def sel(d, o, kind):
        full = inventory(d, o, kind, tilde, table, pagefilter="all" if OPT["pages"] == "all" else "rv")
        return full
    Zf = sel(zp, zo_, "ZL"); If = sel(ip, io_, "IT"); Gf = sel(gp, go_, "GC")
    Z = {k: v[0] for k, v in Zf.items() if k[0] in secmap}
    I = {k: v[0] for k, v in If.items()}
    G = {k: v[0] for k, v in Gf.items()}
    assert len(Z) > 3000, len(Z)
    inv, cov, pages, kept = agree_table(secmap, Z, I, G)
    draws = 2000
    rows = stats_rows(pages, inv, cov, draws)
    out = {"options": OPT, "inv": {s: dict(inv[s]) for s in inv}, "cov": {s: dict(cov[s]) for s in cov},
           "rows": rows}

    # controls
    out["controls"] = controls(secmap, Z, I, G, table, random.Random(653))

    # secondary
    tl = OPT["sec_reader"]
    t = "join" if tl == "t632" else tilde
    ZS = sec_lines(zp, zo_, "ZL", table, t)
    IS = sec_lines(ip, io_, "IT", table, t)
    GS = sec_lines(gp, go_, "GC", table, t)
    keptkeys = [k for k, _a in kept]
    ref, test, tun, aun = share_rows(secmap, ZS, IS, GS, keptkeys)
    out["sec"] = {"ref": ref, "test": test, "tun": tun, "aun": aun}

    if "--no-se" not in flags:
        se = {}
        for s in ("A", "B", "AB"):
            pl = list(pages[s].values())
            lows = []; highs = []
            for k in range(50):
                lo, hi = interval(pl, 10000 + k)
                lows.append(lo); highs.append(hi)
            def sd(v):
                m = sum(v) / len(v)
                return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
            se[s] = {"lo": sd(lows), "hi": sd(highs)}
        out["se"] = se
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "recount.json"), "w", encoding="utf8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    write_md(out, os.path.join(OUT, "recount.md"))


def controls(secmap, Z, I, G, table, rng):
    # ZL against itself
    inv, cov, pages, kept = agree_table(secmap, Z, Z, Z)
    keyset = [k for k, _a in kept]
    fx = sum(p[0] for p in pages["AB"].values()); fn = sum(p[1] for p in pages["AB"].values())
    rx = sum(p[2] for p in pages["AB"].values()); rn = sum(p[3] for p in pages["AB"].values())
    res = {"self": [fx, fn, rx, rn]}
    # eligible positions: kept lines' comparable positions
    elig_first = []
    elig_rest = []
    for k in keyset:
        ws = Z[k]
        elig_first.append((k, 0))
        for j in range(1, len(ws)):
            if readable(ws[j]):
                elig_rest.append((k, j))
    openers = {s: Counter() for s in SECT}
    for k, _j in elig_first:
        openers[secmap[k[0]]][glyph(Z[k][0])] += 1
    def repl(sec, old, r):
        cands = sorted(g for g in openers[sec] if g != old)
        w = [openers[sec][g] for g in cands]
        return r.choices(cands, weights=w)[0]
    def trial(eligible, k, r):
        pick = r.sample(range(len(eligible)), k)
        changed = defaultdict(dict)
        for idx in pick:
            key, j = eligible[idx]
            sec = secmap[key[0]]
            old = glyph(Z[key][j])
            changed[key][j] = repl(sec, old, r)
        return changed
    def measure(changed):
        fx = fn = rx = rn = 0
        for k in keyset:
            ws = Z[k]
            ch = changed.get(k, {})
            fn += 1
            fx += 0 if 0 in ch else 1
            for j in range(1, len(ws)):
                if readable(ws[j]):
                    rn += 1
                    rx += 0 if j in ch else 1
        return 100.0 * (fx / fn - rx / rn)
    n_first = len(elig_first); n_all = len(elig_first) + len(elig_rest)
    k1 = int(round(0.05 * n_first)); k2 = int(round(0.05 * n_all))
    opening = []; anyp = []
    for _t in range(20):
        opening.append(measure(trial(elig_first, k1, rng)))
    allpos = elig_first + elig_rest
    for _t in range(20):
        anyp.append(measure(trial(allpos, k2, rng)))
    res["opening"] = opening; res["any"] = anyp
    res["opening_pass"] = sum(1 for g in opening if g <= -4)
    res["any_pass"] = sum(1 for g in anyp if abs(g) < 2)
    res["k1"] = k1; res["k2"] = k2
    # synthetic
    syn = {}
    sm = {"p": "A"}
    mk = lambda lines: {("p", i + 1): v for i, v in enumerate(lines)}
    def totals(pg):
        v = list(pg["AB"].values())
        return [sum(p[i] for p in v) for i in range(4)]
    base = ["daiin ol chedy qokeedy".split(), "shol cthor chol dar".split()]
    iv, cv, pg, kp = agree_table(sm, mk(base), mk(base), mk(base))
    syn["identical"] = [iv["AB"]["kept"]] + totals(pg)
    it = [list(x) for x in base]; it[0][2] = "ch?dy"
    iv, cv, pg, kp = agree_table(sm, mk(base), mk(it), mk(base))
    syn["missing_rest"] = totals(pg)
    it = [list(x) for x in base]; it[1] = it[1][:3]
    iv, cv, pg, kp = agree_table(sm, mk(base), mk(it), mk(base))
    syn["unequal"] = [iv["AB"]["unequal"], iv["AB"]["kept"]]
    it = [list(x) for x in base]; it[0][1] = "chol"
    zz = [list(x) for x in base]; zz[0][1] = "cthol"
    iv, cv, pg, kp = agree_table(sm, mk(zz), mk(it), mk(zz))
    syn["multiletter"] = totals(pg)
    zl = [["daiin", "ol", "chedy"] for _ in range(10)]
    it = [list(x) for x in zl]; it[0][0] = "saiin"
    iv, cv, pg, kp = agree_table(sm, mk(zl), mk(it), mk(zl))
    t = totals(pg)
    syn["known_gap"] = 100.0 * (t[0] / t[1] - t[2] / t[3])
    res["synthetic"] = syn
    return res


def md_tables(out):
    L = []
    inv = out["inv"]; cov = out["cov"]
    L.append("## Inventory\n")
    L.append("| Section | Lines | Missing | Unequal | Equal | Unreadable-open | No-rest | Kept | Kept-share |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in ("A", "B", "AB"):
        d = inv[s]
        L.append("| %s | %d | %d | %d | %d | %d | %d | %d | %s |" % (s, d["lines"], d.get("missing", 0), d.get("unequal", 0), d["equal"],
                 d.get("unreadable_open", 0), d.get("no_rest", 0), d["kept"], pct3(d["kept"], d["lines"])[:-4] + "%" if False else "%.2f%%" % (100.0 * d["kept"] / d["lines"])))
    L.append("\n## Position coverage\n")
    L.append("| Section | Group | ZL | Equal | Readable-all | Used | Used/ZL |")
    L.append("| --- | --- | --- | --- | --- | --- | --- |")
    for s in ("A", "B", "AB"):
        c = cov[s]
        for g, k in (("First", "first"), ("Rest", "rest")):
            L.append("| %s | %s | %d | %d | %d | %d | %.2f%% |" % (s, g, c[k + "_zl"], c[k + "_eq"], c[k + "_ra"], c[k + "_used"], 100.0 * c[k + "_used"] / c[k + "_zl"]))
    L.append("\n## Agreement and bootstrap interval in points\n")
    L.append("| Section | Pages | First | Initial-% | Rest | Rest-% | Gap | Low | High | Decision |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in ("A", "B", "AB"):
        r = out["rows"][s]
        L.append("| %s | %d | %d/%d | %.3f%% | %d/%d | %.3f%% | %s | %s | %s | %s |" % (s, r["pages"], r["fx"], r["fn"], 100.0 * r["fx"] / r["fn"],
                 r["rx"], r["rn"], 100.0 * r["rx"] / r["rn"], fmt3(r["gap"]), fmt3(r["lo"]), fmt3(r["hi"]), r["decision"]))
    return L


def write_md(out, path):
    L = ["# T1340 recount\n", "Options: `%s`\n" % json.dumps(out["options"], sort_keys=True)]
    L += md_tables(out)
    c = out["controls"]
    L.append("\n## Controls\n")
    L.append("ZL against itself: first %d/%d, rest %d/%d" % tuple(c["self"][i] for i in (0, 1, 2, 3)))
    L.append("\nOpening trials (k=%d): min %s max %s, passes %d/20" % (c["k1"], fmt3(min(c["opening"])), fmt3(max(c["opening"])), c["opening_pass"]))
    L.append("\nAny-position trials (k=%d): min %s max %s, passes %d/20" % (c["k2"], fmt3(min(c["any"])), fmt3(max(c["any"])), c["any_pass"]))
    L.append("\nSynthetic: `%s`" % json.dumps(c["synthetic"], sort_keys=True))
    sec = out["sec"]
    L.append("\n## ZL later lines\n")
    L.append("| Sample | Section | Glyph | T632 | Open/total | Share | Relative-change | Within-20% |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for name, key in (("Test", "test"), ("Test-unanimous", "tun"), ("All-unanimous", "aun")):
        for s in SECT:
            for g in ("y", "t", "ch"):
                o, t = sec[key][s][g]
                ro, rt = sec["ref"][s][g]
                refv = Fraction(ro, rt)
                sh = Fraction(o, t) if t else Fraction(0)
                rel = (sh / refv - 1) if t else Fraction(-1)
                L.append("| %s | %s | %s | %.3f%% | %d/%d | %.3f%% | %+.2f%% | %s |" % (name, s, g, 100.0 * ro / rt, o, t, 100.0 * o / t if t else 0.0,
                         100.0 * float(rel), "yes" if abs(rel) <= Fraction(1, 5) else "no"))
    L.append("\nT632 reference counts (open/total): `%s`" % json.dumps({s: {g: sec["ref"][s][g] for g in sec["ref"][s]} for s in SECT}, sort_keys=True))
    if "se" in out:
        L.append("\n## Own standard errors of the bounds (50 repeats of 2,000 draws)\n")
        for s in ("A", "B", "AB"):
            L.append("- %s: low %.4f, high %.4f" % (s, out["se"][s]["lo"], out["se"][s]["hi"]))
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
