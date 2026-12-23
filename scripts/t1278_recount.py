"""T1278 stage 2: independent recount of T380 under T380/T328's conventions (own code, stdlib only).
usage: t1278_recount.py controls|rows IVTFF_DIR OUT_DIR"""
import collections, math, multiprocessing, operator, os, random, re, statistics, sys

NPERM, NPERM_MY, NBATCH, NREF, NGROUP, NBOOT = 200, 4000, 40, 100, 3, 2000
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TERM, START = {"m"}, {"y", "s", "d", "t"}
EDS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))


def read_lines(path):
    """Kept paragraph lines: (lang, page, words, gap_before flags, starts_paragraph, ends_paragraph)."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws, gaps, g = [], [], False
        for x in t.split("."):
            if x == "GAP":
                g = True
            elif re.fullmatch(r"[a-z]+", x):
                ws.append(TOK.findall(x))
                gaps.append(g and len(ws) > 1)
                g = False
        if ws and lang.get(m[1]):
            out.append((lang[m[1]], m[1], ws, gaps, start, end))
    return out


def build_pairs(L):
    """(kind, page, right_is_last, left glyph, right glyph, locator). Kinds: space, gap, break."""
    out = []
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        for k in range(1, len(ws)):
            out.append(("gap" if gaps[k] else "space", pg, k == len(ws) - 1, ws[k - 1][-1], ws[k][0], f"{pg}:{i}:{k}"))
        if i + 1 < len(L) and not en and L[i + 1][1] == pg and not L[i + 1][4]:
            nx = L[i + 1][2]
            out.append(("break", pg, len(nx) == 1, ws[-1][-1], nx[0][0], f"{pg}:{i}>{i + 1}"))
    return out


def keep(p, restricted):
    return (not restricted) or (p[3] not in TERM and p[4] not in START)


NLOGN = [0.0] + [c * math.log(c) for c in range(1, 60000)]


class Z:
    """Junction statistic for a pair list. The null permutes right glyphs within (page, right word last)."""
    def __init__(self, P):
        order = sorted(range(len(P)), key=lambda i: (P[i][1], P[i][2], i))
        P = [P[i] for i in order]
        self.n = len(P)
        gl = sorted({p[3] for p in P} | {p[4] for p in P})
        ix = {g: i for i, g in enumerate(gl)}
        self.K = len(gl)
        self.A = [ix[p[3]] * self.K for p in P]
        self.B = [ix[p[4]] for p in P]
        self.bounds = []
        s = 0
        for key, grp in itertools_groupby(P):
            self.bounds.append((s, s + grp))
            s += grp
        self.S0 = self.stat(self.B)

    def stat(self, B):
        return sum(NLOGN[c] for c in collections.Counter(map(operator.add, self.A, B)).values())

    def z(self, r, nperm=NPERM):
        if self.n < 2:
            return 0.0
        nul = []
        B = self.B[:]
        for _ in range(nperm):
            for a, b in self.bounds:
                seg = B[a:b]
                r.shuffle(seg)
                B[a:b] = seg
            nul.append(self.stat(B))
        sd = statistics.pstdev(nul) or 1e-9
        return (self.S0 - statistics.mean(nul)) / sd


def itertools_groupby(P):
    cnt = collections.Counter((p[1], p[2]) for p in P)
    return sorted(cnt.items())


def matched(sel, pool, r):
    by = collections.defaultdict(list)
    for p in pool:
        by[(p[1], p[2])].append(p)
    need = collections.Counter((p[1], p[2]) for p in sel)
    out = []
    for (pg, last), k in sorted(need.items()):
        c = by.get((pg, last)) or by.get((pg, not last)) or []
        if c:
            m = min(k, len(c))
            out += r.sample(c, m) + [r.choice(c) for _ in range(k - m)]
    return out


def p05(v):
    v = sorted(v)
    return v[min(len(v) - 1, max(0, int(0.05 * len(v))))]


def row_job(args):
    ed, path, text, restricted, kind = args
    L = [l for l in read_lines(path) if text == "A+B" or l[0] == text]
    P = build_pairs(L)
    sel = [p for p in P if p[0] == kind and keep(p, restricted)]
    pages = {p[1] for p in sel}
    pool = [p for p in P if p[0] == "space" and p[1] in pages and keep(p, restricted)]
    tag = f"{ed}|{text}|{'unmarked' if restricted else 'all'}|{kind}"
    r = random.Random("t1278|" + tag)
    zz = Z(sel)
    z_my = zz.z(r, NPERM_MY)
    batch = [zz.z(r, NPERM) for _ in range(NBATCH)]
    refs = [Z(matched(sel, pool, r)).z(r, NPERM) for _ in range(NREF * NGROUP)]
    g5 = [p05(refs[i * NREF:(i + 1) * NREF]) for i in range(NGROUP)]
    g50 = [statistics.median(refs[i * NREF:(i + 1) * NREF]) for i in range(NGROUP)]
    b5, b50 = [], []
    for _ in range(NBOOT):
        g = [r.choice(refs) for _ in range(NREF)]
        b5.append(p05(g)); b50.append(statistics.median(g))
    return dict(tag=tag, ed=ed, text=text, pairs="unmarked" if restricted else "all", kind=kind, n=len(sel),
                npool=len(pool), z=z_my, se200=statistics.stdev(batch), z200=statistics.mean(batch),
                p5=statistics.mean(g5), se5=statistics.pstdev(b5), p50=statistics.mean(g50), se50=statistics.pstdev(b50))


def controls(ivtff, out):
    rows = []
    for ed, f in EDS:
        L = read_lines(os.path.join(ivtff, f))
        P = build_pairs(L)
        for restricted in (True, False):
            lb = [p for p in P if p[0] == "break" and keep(p, restricted)]
            pool = [p for p in P if p[0] == "space" and keep(p, restricted)]
            tag = f"{ed}|{'unmarked' if restricted else 'all'}"
            r = random.Random("t1278|ctl|" + tag)
            cond = collections.defaultdict(list)
            for p in pool:
                cond[p[3]].append(p[4])
            pl = []
            for p in lb:
                c = cond.get(p[3]) or [q[4] for q in pool]
                pl.append(p[:4] + (r.choice(c),) + p[5:])
            z_pl = Z(pl).z(r, NPERM_MY)
            lbpages = {x[1] for x in lb}
            pool_p = [q for q in pool if q[1] in lbpages]
            refs = [Z(matched(lb, pool_p, r)).z(r, NPERM) for _ in range(NREF)]
            p5, p50 = p05(refs), statistics.median(refs)
            nulls = []
            rights = [p[4] for p in lb]
            for _ in range(20):
                r.shuffle(rights)
                nulls.append(Z([p[:4] + (b,) + p[5:] for p, b in zip(lb, rights)]).z(r, NPERM))
            m, s = statistics.mean(nulls), statistics.stdev(nulls)
            ok_pl = z_pl >= p5
            ok_nl = abs(m) <= 1 and 0.7 <= s <= 1.4
            ok_in = p50 >= 4
            rows.append((ed, "unmarked" if restricted else "all", len(lb), round(z_pl, 2), round(p5, 2), round(p50, 2),
                         round(m, 2), round(s, 2), ok_pl, ok_nl, ok_in))
    with open(os.path.join(out, "controls.csv"), "w") as fh:
        fh.write("edition,pairs,n_line_break,planted_z,inline_p5,inline_median,null_mean_z,null_sd_z,planted_ok,null_ok,inline_median_ge4\n")
        for r_ in rows:
            fh.write(",".join(map(str, r_)) + "\n")
    print(open(os.path.join(out, "controls.csv")).read())


def rows(ivtff, out):
    jobs = []
    for ed, f in EDS:
        for text in ("A+B", "A", "B"):
            for kind in ("break", "gap"):
                for restricted in (False, True):
                    jobs.append((ed, os.path.join(ivtff, f), text, restricted, kind))
    jobs.sort(key=lambda j: -(3 if j[2] == "A+B" else 2 if j[2] == "B" else 1) * (4 if j[4] == "break" else 1) * (1 if j[3] else 2))
    with multiprocessing.Pool(4) as pool:
        res = pool.map(row_job, jobs, chunksize=1)
    res.sort(key=lambda d: d["tag"])
    keys = ["tag", "n", "npool", "z", "se200", "z200", "p5", "se5", "p50", "se50"]
    with open(os.path.join(out, "my_rows.csv"), "w") as fh:
        fh.write(",".join(keys) + "\n")
        for d in res:
            fh.write(",".join(d["tag"].replace("|", "/") if k == "tag" else (str(d[k]) if k in ("n", "npool") else f"{d[k]:.4f}") for k in keys) + "\n")


if __name__ == "__main__":
    mode, ivtff, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    {"controls": controls, "rows": rows}[mode](ivtff, out)
