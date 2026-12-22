"""T640: do copying generators (Timm's text, T289's self-copying scribe) give the line traits no cipher scribe has? Plan: results/t640/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t640_line_copy.py REPO BIBLES WORK DL OUTDIR SLOTDL MODE
MODE: voynich | jobs | report"""
import json, math, multiprocessing, os, random, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REV = HERE.parent / "rev/t583_interior_y_origin.py"
_run = subprocess.run


def _run_rev(args, *a, **k):
    """T606 loads t583 from a git revision; here the same file comes from rev/."""
    if isinstance(args, list) and "show" in args and any("t583_interior_y_origin" in str(x) for x in args):
        return subprocess.CompletedProcess(args, 0, REV.read_text(), "")
    return _run(args, *a, **k)


subprocess.run = _run_rev
import t606_pair_scorecard as P  # noqa: E402
subprocess.run = _run
import t459_hands as H459  # noqa: E402
import t632_shares as S632  # noqa: E402
import t434_load as L434  # noqa: E402
import t595_two_scribes  # noqa: E402,F401
import t295_common as C295  # noqa: E402
import t130_133  # noqa: E402
import mx, vx  # noqa: E402
import data_graphs as dg  # noqa: E402

REPO = Path(sys.argv[1]).resolve()
ZL = REPO / "voynich_20261028/data/ZL3b-n.txt"
H459.ZL = ZL; H459.page_info.__defaults__ = (ZL,)
RES = HERE.parent / "results"
OUT = Path(sys.argv[5]).resolve() if len(sys.argv) > 5 else RES / "t640"
SH, G, LI, SP = P.SH, P.G, P.LI, P.SP
med = statistics.median
T289_SEEDS, T595_SEEDS = range(21, 26), range(980, 985)
SHORT = 53  # T434t: a line shorter than this ends a Timm paragraph
GLYPHS = S632.GLYPHS
LINE = ("peak", "open", "mi_z", "yshare", "sh", "t_share", "ch_share")  # the seven line traits
BESIDE = ("word", "partner", "split1000", "split4000", "split8000")
NAMES = {"peak": "echo peak", "open": "same-opening O/E", "mi_z": "opening MI z", "yshare": "y-words opening a line",
         "sh": "sh lead-in difference", "t_share": "t-words opening a line", "ch_share": "ch-words opening a line",
         "word": "same word twice O/E", "partner": "partner excess", "split1000": "split share at 1,000 words",
         "split4000": "split share at 4,000 words", "split8000": "split share at 8,000 words"}
FMT = {"peak": "{:+.3f}", "open": "{:.2f}", "mi_z": "{:.1f}", "yshare": "{:.1%}", "sh": "{:+.2f}", "t_share": "{:.1%}",
       "ch_share": "{:.1%}", "word": "{:.2f}", "partner": "{:+.2f}", "split1000": "{:.1%}", "split4000": "{:.1%}",
       "split8000": "{:.1%}"}
BUILT_IN = {"Timm": {"yshare", "sh", "ch_share"}, "T289": {"yshare", "sh", "t_share", "ch_share"}}


# ---------------------------------------------------------------- text builders

def timm_text():
    """Timm's stored text in its own 29-line pages: pages -> paragraphs -> lines -> glyph tuples."""
    tl = L434.timm_lines(REPO)
    T = []
    for i in range(0, len(tl), 29):
        pg, cur = [], []
        page = [l for l in tl[i:i + 29] if l]
        for k, l in enumerate(page):
            cur.append([tuple(vx.glyphs(w)) for w in l])
            if len(" ".join(l)) < SHORT or k == len(page) - 1: pg.append(cur); cur = []
        T.append(pg)
    return T


def layout(L):
    """Per Voynich page of section L (T554's page order): the paragraphs as lists of line word counts."""
    pages, order = {}, []
    for lang, pg, w, start, _ in t130_133.zl_lines(REPO):
        if lang != L: continue
        if pg not in pages: pages[pg] = []; order.append(pg)
        if start or not pages[pg]: pages[pg].append([])
        pages[pg][-1].append(len(w))
    return [pages[p] for p in order]


def lire_ivtff(path):
    """Stand-in for the archive's `commun.lire_ivtff` (the module is not in this checkout): pages of B or A as
    {folio, langue, lignes}, paragraph-type loci only, [a:b] read as a, {x} as x, uncertain spaces as spaces."""
    import re
    pages, cur = [], None
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$", raw)
        if h:
            mm = re.search(r"\$L=(\w)", raw); cur = dict(folio=h[1], langue=mm[1] if mm else None, lignes=[]); pages.append(cur); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(\w+)>\s*(.*)", raw)
        if not m or cur is None or m[1] != cur["folio"] or not m[4].startswith("P"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        cur["lignes"].append([w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)])
    return pages


class Gen:
    """T303's scribe on a section's layout: fabriquer with BEST, v .8, L 60, J 0."""
    def __init__(self):
        import types
        mx.setup(sys.argv[1], sys.argv[4])
        m = types.ModuleType("commun"); m.lire_ivtff = lire_ivtff; m.normaliser = lambda w: w; sys.modules["commun"] = m
        self.sc = C295.Scribe(REPO)
        self.F2 = sys.modules["fabriquer2"]

    def reserve(self, L): return self.F2.section(L, self.sc.best["reserve"])[1]

    def text(self, L, seed):
        lay = layout(L)
        flat = [[n for para in pg for n in para] for pg in lay]
        pages = self.sc.fab(self.sc.F1, flat, self.reserve(L), self.sc.best, seed, 0.8, 60)
        T = []
        for pg, paras in zip(pages, lay):
            it = iter(pg); T.append([[[tuple(vx.glyphs(w)) for w in next(it) if w] for _ in para] for para in paras])
        return T


# ---------------------------------------------------------------- traits

def t632_shares(T, L):
    rows = [(L, "later" if j else "first", "?", "?", ln) for pg in T for para in pg for j, ln in enumerate(para) if ln]
    est = S632.expected(rows)
    for lg, pos, _, _, words in rows:
        g = words[0][0]
        if g in GLYPHS: est[lg, "All", g]["start"] += 1
    out = {}
    for g in ("t", "ch"):
        c = est[L, "All", g]; n = c["total"]
        out[f"{g}_share"] = c["start"] / n if n else None
        out[f"{g}_null"] = float(c["mu"] / n) if n else None
        out[f"{g}_z"] = float((c["start"] - c["mu"]) / math.sqrt(c["var"])) if c["var"] else None
        out[f"{g}_n"] = int(n)
    return out


def trait_row(T, L, split=True):
    lines, paras = G.view(T, L)
    x = {**G.echo(lines), **G.openings(paras, L)}
    y = P.Y.lead([["".join(w) for w in ln] for pg in T for para in pg for ln in para])
    sh = P.shlead(lines)
    x.update(yshare=y["y_share_open"], yall=y["all_open"], yn=y["y_words"], sh=sh["d"], shn=sh["n"], **t632_shares(T, L))
    if split: x.update({f"split{n}": v for n, v in P.split_shares(T).items()})
    x["words"] = sum(len(ln) for pg in T for para in pg for ln in para)
    return x


def shuffled(T, r):
    """Lines permuted within each page; the paragraph slots keep their sizes."""
    out = []
    for pg in T:
        lines = [ln for para in pg for ln in para]; r.shuffle(lines); it = iter(lines)
        out.append([[next(it) for _ in para] for para in pg])
    return out


def shuffle_control(T, L, n=3):
    rs = []
    for i in range(n):
        lines, paras = G.view(shuffled(T, random.Random(f"t640 shuffle {L} {i}")), L)
        rs.append({**G.echo(lines), **G.openings(paras, L)})
    return {k: med(r[k] for r in rs) for k in ("peak", "mi_z", "open", "echo")}


# ---------------------------------------------------------------- jobs

def setup():
    SH.setup()
    mx.setup(sys.argv[1], sys.argv[4])


def job_voynich():
    V = P.voynich()
    W = {}
    data = list(S632.load(ZL))
    est = S632.expected(data)
    for lg, pos, _, _, words in data:
        g = words[0][0]
        if g in GLYPHS: est[lg, "All", g]["start"] += 1
    for L in "AB":
        for g in ("t", "ch", "y"):
            c = est[L, "All", g]; n = c["total"]
            W[L, g] = dict(k=c["start"], n=int(n), share=c["start"] / n, null=float(c["mu"] / n))
    for L in "AB":
        V[L].update(t_share=W[L, "t"]["share"], t_null=W[L, "t"]["null"], ch_share=W[L, "ch"]["share"], ch_null=W[L, "ch"]["null"])
    return {"V": V, "t632": {f"{L}|{g}": v for (L, g), v in W.items()}}


def job_t595(seed):
    TT = {L: G.load(RES / f"t595/{L}_seed{seed}") for L in "AB"}
    out = {L: trait_row(TT[L], L) for L in "AB"}
    out["shuffle"] = {L: shuffle_control(TT[L], L) for L in "AB"}
    b = SH.sheet_stats(TT)
    for L in "AB": out[L].update(partner=b[f"partner_{L}"], slope=b[f"slope_{L}"])
    return out


def job_t289(seed):
    g = Gen(); TT = {}
    for L, off in (("A", 0), ("B", 100)): TT[L] = g.text(L, seed + off)
    out = {L: trait_row(TT[L], L) for L in "AB"}
    out["shuffle"] = {L: shuffle_control(TT[L], L) for L in "AB"}
    b = SH.sheet_stats(TT)
    for L in "AB": out[L].update(partner=b[f"partner_{L}"], slope=b[f"slope_{L}"])
    d = OUT / "t289"; d.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        (d / f"{L}_seed{seed}.json").write_text(json.dumps([[[[ "".join(w) for w in ln] for ln in para] for para in pg] for pg in TT[L]]) + "\n")
    out["layout_words"] = {L: sum(n for pg in layout(L) for para in pg for n in para) for L in "AB"}
    return out


def job_timm():
    T = timm_text()
    out = {L: trait_row(T, L) for L in "AB"}
    out["shuffle"] = {L: shuffle_control(T, L) for L in "AB"}
    out["pages"] = len(T); out["paragraphs"] = sum(len(pg) for pg in T); out["lines"] = sum(len(p) for pg in T for p in pg)
    return out


def job_gen_control():
    """The wrapper gives T303's stream: B layout from the loader of T289, seed 21."""
    g = Gen(); mep, res, _ = g.F2.section("B", g.sc.best["reserve"])
    a = g.sc.fab(g.sc.F1, mep, res, g.sc.best, 21, 0.8, 60); b = g.sc.eva(21)
    mine = layout("B")
    return {"same_as_scribe_eva": a == b, "pages_mep": len(mep), "pages_zl": len(mine),
            "words_mep": sum(map(sum, mep)), "words_zl": sum(n for pg in mine for para in pg for n in para)}


def run_job(name):
    f = OUT / "runs" / f"{name}.json"
    if f.exists(): return name, json.loads(f.read_text())
    setup()
    kind, _, arg = name.partition(":")
    x = {"voynich": job_voynich, "t595": lambda: job_t595(int(arg)), "t289": lambda: job_t289(int(arg)),
         "timm": job_timm, "genctl": job_gen_control}[kind]()
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(x, indent=1) + "\n")
    print("done", name, flush=True)
    return name, x


JOBS = ["voynich", "genctl", "timm"] + [f"t595:{s}" for s in T595_SEEDS] + [f"t289:{s}" for s in T289_SEEDS]


# ---------------------------------------------------------------- judging

def judge(L, key, V, xs, bases=None, min_n=3):
    v = V[L][key]; have = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if len(have) < min_n: return {"status": "untestable", "values": xs}
    m = med(have)
    if key in ("t_share", "ch_share"):
        lo, hi, width, fb = v * .75, v * 1.25, .5 * v, True
    else:
        lo, hi, width, fb = P.band(L, key, v)
    wrong = False
    if fb and key in P.NULL:
        wrong = (m > P.NULL[key]) != (v > P.NULL[key])
    if fb and key == "yshare": wrong = (m > med(bases)) != (v > V[L]["yall"])
    if fb and key in ("t_share", "ch_share"): wrong = (m > med(bases)) != (v > V[L][key[:-6] + "_null"])
    below, above = max(lo - m, 0), max(m - hi, 0)
    return {"status": "met" if lo <= m <= hi and not wrong else "missed", "median": m, "low": min(have), "high": max(have),
            "band": [lo, hi], "fallback": fb, "wrong_side": wrong, "distance": (above - below) / width,
            "values": xs}


def judge_set(V, runs, which):
    """runs: list of per-sample {A:, B:} rows. Timm has one sample, so min_n 1."""
    res = {}
    for L in "AB":
        for key in LINE + BESIDE:
            if key == "partner" and which != "T289" and which != "T595": continue
            xs = [r[L].get(key) for r in runs]
            if key == "yshare": bases = [r[L]["yall"] for r in runs]
            elif key in ("t_share", "ch_share"): bases = [r[L][key[:-6] + "_null"] for r in runs]
            else: bases = None
            res[L, key] = judge(L, key, V, xs, bases, 1 if which == "Timm" else 3)
    return res


def count(res, which, drop=()):
    out = {}
    for L in "AB":
        ks = [k for k in LINE if k not in drop]
        out[L] = (sum(res[L, k]["status"] == "met" for k in ks), len(ks))
    return out


def verdict(counts):
    """counts[name][L] = (met, k) with all seven, then with the built-in traits left out."""
    def rule(sel):
        fav = any(all(counts[n][sel][L][0] >= math.ceil(4 * counts[n][sel][L][1] / 7) for L in "AB") for n in counts)
        ref = all(all(counts[n][sel][L][0] <= math.floor(2 * counts[n][sel][L][1] / 7) for L in "AB") for n in counts)
        return "favored" if fav else "refuted" if ref else "partial"
    return {sel: rule(sel) for sel in ("all", "free")}



# ---------------------------------------------------------------- report

def load_runs():
    d = OUT / "runs"
    return {f.stem: json.loads(f.read_text()) for f in d.glob("*.json")}


def close(a, b): return a == b or (a is not None and b is not None and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12))


def controls(R):
    V = R["voynich"]["V"]; old = json.loads((RES / "t606/t606.json").read_text())
    md = ["# T640 controls", "", "## 1. T606's Voynich column through T606's own `voynich()`", ""]
    bad = [(L, k) for L in old["voynich"] for k, v in old["voynich"][L].items() if not close(V[L].get(k), v)]
    n = sum(len(v) for v in old["voynich"].values())
    md.append(f"{n - len(bad)} of {n} stored values equal; differing: {bad or 'none'}.")
    want = {"A|y": (231, 704), "A|t": (132, 342), "A|ch": (79, 2143), "B|y": (355, 972), "B|t": (244, 595), "B|ch": (60, 3370)}
    md += ["", "T632's ZL3b line-start counts (open / total) through T632's `expected`:", "", "| Section | Glyph | T632 | Here | Equal |", "|---|---|---|---|---|"]
    c1 = not bad
    for k, (a, b) in want.items():
        x = R["voynich"]["t632"][k]; ok = (x["k"], x["n"]) == (a, b); c1 &= ok
        md.append(f"| {k.split('|')[0]} | {k.split('|')[1]} | {a}/{b} | {x['k']}/{x['n']} | {'yes' if ok else 'NO'} |")
    md += ["", "## 2. T595's stored pair through the same scorers", "",
           "| Trait | Section | T606 model median | Here, median of 5 | Seeds equal to T606's run |", "|---|---|---:|---:|---|"]
    c2 = True
    rows = {(r["section"], r["trait"]): r for r in old["rows"]}
    for L in "AB":
        for key in ("peak", "open", "mi_z", "word", "yshare", "sh", "split1000", "split4000", "split8000", "partner"):
            xs = [R[f"t595:{s}"][L][key] for s in T595_SEEDS]
            eq = sum(close(R[f"t595:{s}"][L][key], old["runs"][str(s)][L][key]) for s in T595_SEEDS)
            ok = eq == 5 and close(med(xs), rows[L, key]["median"]); c2 &= ok
            md.append(f"| {NAMES[key]} | {L} | {FMT[key].format(rows[L, key]['median'])} | {FMT[key].format(med(xs))} | {eq}/5 |")
    md += ["", f"Control 2: {'pass' if c2 else 'FAIL'}.", "", "## 3. Lines shuffled within page (3 shuffles per text; median)", "",
           "| Text | Section | Echo peak, shuffled | Opening MI z, shuffled | Same-opening O/E, shuffled | Peak < .028 and MI z < 2 |", "|---|---|---:|---:|---:|---|"]
    c3 = True; sh_ok = {}
    for name, keys in (("Timm", ["timm"]), ("T289", [f"t289:{s}" for s in T289_SEEDS]), ("T595", [f"t595:{s}" for s in T595_SEEDS])):
        for L in "AB":
            pk = med(R[k]["shuffle"][L]["peak"] for k in keys); mi = med(R[k]["shuffle"][L]["mi_z"] for k in keys); op = med(R[k]["shuffle"][L]["open"] for k in keys)
            ok = pk < .028 and mi < 2; sh_ok[name, L] = ok
            if name != "T595": c3 &= ok
            md.append(f"| {name} | {L} | {pk:+.3f} | {mi:.1f} | {op:.2f} | {'yes' if ok else 'NO'} |")
    g = R["genctl"]
    c4 = g["same_as_scribe_eva"]
    md += ["", f"Control 3 (the two generators): {'pass' if c3 else 'FAIL'}.", "", "## 4. Generator wrapper and layout", "",
           f"- `fab` on the B layout of T289's loader, seed 21, equals `Scribe.eva(21)`: {g['same_as_scribe_eva']}.",
           f"- B layout: {g['pages_mep']} pages, {g['words_mep']} words in T289's loader; {g['pages_zl']} pages, {g['words_zl']} words in the page-aligned layout used here.",
           "- The `commun` loader is a stand-in (plan.md addendum): the Voynich B row of `results/t289.md` is near, not equal. T303's stored numbers are not reproduced.",
           f"- T289 layout words: A {R['t289:21']['layout_words']['A']}, B {R['t289:21']['layout_words']['B']}.", "",
           f"Controls 1-4 pass: {c1 and c2 and c3 and c4}."]
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    return c1 and c2 and c3 and c4, "\n".join(md)


def svg_graph(res, out):
    sets = ("Timm", "T289", "T595 pair"); col = {"Timm": dg.SERIES[0], "T289": dg.SERIES[1], "T595 pair": dg.SERIES[-1]}
    shape = {"Timm": "circle", "T289": "square", "T595 pair": "diamond"}
    lo, hi, left, right, step = -4.0, 4.0, 230, 880, 30
    svg = dg.Svg(960)
    dg.caption(svg, 16, 24, "Line traits: distance from the Voynich band, copying generators and the cipher pair",
               "Median beside the band, in band widths. 0 = inside the band. Negative = below it, positive = above. Clipped at 4.")
    dg.legend(svg, 944, 56, [(n, col[n]) for n in sets])
    ax = dg.Axis(lo, hi, left, right); clip = lambda v: min(max(v, lo), hi)
    y = 80
    for L in "AB":
        svg.text(16, y, f"Section {L}", 12, dg.INK, weight="bold")
        top = y + 8; bottom = top + step * len(LINE)
        for t in ax.ticks():
            svg.line(ax(t), top, ax(t), bottom, dg.GRID); svg.text(ax(t), bottom + 14, f"{t:g}", 11, anchor="middle", tabular=True)
        svg.line(ax(0), top, ax(0), bottom, dg.INK_SOFT, 2)
        for i, key in enumerate(LINE):
            cy = top + step * (i + .5); svg.text(left - 10, cy + 4, NAMES[key], 11, dg.INK, anchor="end")
            for j, n in enumerate(sets):
                r = res[n][L, key]
                if r["status"] == "untestable": continue
                d = r["distance"]; yy = cy + (j - 1) * 7
                dg.marker(svg, shape[n], ax(clip(d)), yy, col[n],
                          f"{n} {L} {NAMES[key]}: median {FMT[key].format(r['median'])}, {r['status']}, distance {d:+.2f} band widths")
        svg.text((left + right) / 2, bottom + 30, "distance of the median from the Voynich band (band widths)", 11, anchor="middle")
        y = bottom + 56
    height = dg.footnote(svg, ["scripts/t640_line_copy.py", "ZL3b; results/t606/t606.json bands"], dg.host_specs(), [], y, "github.com/nmoinvaz/voynich-log")
    (out / "t640.svg").write_text(svg.finish(height))


def report(R):
    ok, ctl = controls(R)
    print(ctl)
    if not ok:
        (OUT / "t640.md").write_text("# T640\n\nControl failed; the generators are not scored for the verdict. See controls.md.\n")
        print("CONTROL FAILED"); return
    V = R["voynich"]["V"]
    runs = {"Timm": [R["timm"]], "T289": [R[f"t289:{s}"] for s in T289_SEEDS], "T595 pair": [R[f"t595:{s}"] for s in T595_SEEDS]}
    res = {n: judge_set(V, r, {"Timm": "Timm", "T289": "T289", "T595 pair": "T595"}[n]) for n, r in runs.items()}
    counts = {}
    for n in ("Timm", "T289"):
        b = BUILT_IN[n]
        counts[n] = {"all": {L: (sum(res[n][L, k]["status"] == "met" for k in LINE), 7) for L in "AB"},
                     "free": {L: (sum(res[n][L, k]["status"] == "met" for k in LINE if k not in b), 7 - len(b)) for L in "AB"}}
    vd = verdict(counts)
    # exploratory: Timm's MI z scaled to B's size
    nB, nT = V["B"].get("words", 23034), R["timm"]["B"]["words"]
    md = ["# T640: does copying from the lines above give the line traits no cipher scribe has?", "",
          "Plan: plan.md. Controls: controls.md (all pass). Texts: Timm's stored text, T289's generator (stand-in loader, plan.md addendum), T595's pair for reference.", "",
          f"Timm: {R['timm']['pages']} pages, {R['timm']['lines']} lines, {R['timm']['paragraphs']} paragraphs, {nT} words. Disjoint samples of A's (11,194) or B's (23,034) word count: 0 each. "
          "One sample, the whole text, is scored in both arms. T289: 5 seeds per section. T595 pair: 5 seeds.", ""]
    for L in "AB":
        md += [f"## Section {L}", "", "| Trait | Built in | Voynich | Timm | T289 median (range) | T595 pair median |", "|---|---|---:|---:|---:|---:|"]
        for key in LINE + BESIDE:
            f = FMT[key]; v = V[L][key]
            def cell(n):
                r = res[n].get((L, key))
                if r is None or r["status"] == "untestable": return "-"
                m = f.format(r["median"]) + (" **met**" if r["status"] == "met" else "")
                return m + (f" ({f.format(r['low'])} to {f.format(r['high'])})" if n == "T289" else "")
            bi = ", ".join(n for n in ("Timm", "T289") if key in BUILT_IN[n]) or "-"
            md.append(f"| {NAMES[key]}{'' if key in LINE else ' (beside)'} | {bi} | {f.format(v)} | {cell('Timm')} | {cell('T289')} | {cell('T595 pair')} |")
        md.append("")
    md += ["## Line traits met", "", "| Generator | Section | All 7 | Without built-in traits | Needed (favored) |", "|---|---|---:|---:|---:|"]
    for n in ("Timm", "T289"):
        for L in "AB":
            a, k = counts[n]["free"][L]
            md.append(f"| {n} | {L} | {counts[n]['all'][L][0]} of 7 | {a} of {k} | {math.ceil(4 * k / 7)} of {k} |")
    for L in "AB":
        md.append(f"| T595 pair | {L} | {sum(res['T595 pair'][L, k]['status'] == 'met' for k in LINE)} of 7 | - | - |")
    md += ["", f"**Verdict, all seven traits counted: {vd['all']}.**", f"**Verdict, built-in traits left out: {vd['free']}.**", ""]
    md += ["## Exploratory", "",
           f"- Timm's opening MI z in B, raw {R['timm']['B']['mi_z']:.1f}, scaled by sqrt({nB if nB != 23034 else 23034}/{nT}) = {R['timm']['B']['mi_z'] * math.sqrt(23034 / nT):.1f}; the Voynich B value is {V['B']['mi_z']:.1f}.",
           "- Partner excess for T289's texts is for pages written in binding order; T303's stored rows for the same scribe (results/t303.md) give -12.57, -11.96, -14.05 in nesting order and -2.20, +0.88, +3.88 in binding order (seeds 21-23).",
           "", "![distance from the band](t640.svg)", ""]
    (OUT / "t640.md").write_text("\n".join(md)); print("\n".join(md))
    svg_graph(res, OUT)
    ser = lambda o: {f"{k[0]}|{k[1]}": v for k, v in o.items()}
    (OUT / "t640.json").write_text(json.dumps({"verdict": vd, "counts": counts, "res": {n: ser(r) for n, r in res.items()}}, indent=1, default=str) + "\n")

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mode = sys.argv[7]
    if mode == "jobs":
        names = sys.argv[8:] or JOBS
        with multiprocessing.get_context("fork").Pool(min(int(os.environ.get("NPROC", 3)), len(names))) as pool:
            for name, _ in pool.imap_unordered(run_job, names, 1): pass
    elif mode == "report":
        report(load_runs())
