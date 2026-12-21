"""T389: calibration panel. Runs the headline structure tests of STRUCTURE.md, each through its own core function and its own
threshold, on texts of known nature: natural languages, ciphers, generators, chant, human gibberish and the shuffled Voynich.
Stage 1 pours each panel text into the Voynich's own lines (all items); stage 2 keeps the text's own lines (items 4, 5, 6, 8, 10).
Writes one JSON line per (text, item) to OUT.jsonl.
Usage: t389_panel.py REPO BIBLES WORK DL OUT.jsonl STAGE ITEMS TEXTS   (ITEMS, TEXTS: comma lists or 'all')"""
import collections, html, json, math, random, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
import datatypes_screen as ds  # noqa: E402
import voces  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t327_oddity_screen2  # noqa: E402,F401  (sets T.pairings to T327's line-level nulls, as F325 used)
import t328_gap_junction as J  # noqa: E402
import t335_left_to_right as LR  # noqa: E402
import t326_opening_key as K  # noqa: E402
import t358_vertical_echo as VE  # noqa: E402
import t362_square as Q  # noqa: E402
import t367_word_profile as WP  # noqa: E402
import t375_final_forms as FF  # noqa: E402
import t380_reset_without_forms as RF  # noqa: E402
import t402_end_lock as EL  # noqa: E402
from anomaly_map import headers  # noqa: E402
from scorecard import mean_len, skeleton, structure, words, wrap_into  # noqa: E402
from t048_055_genres import dioscorides  # noqa: E402
from t106_verse import dante, hymns  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t219_core import ratios  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t225_grid import grid  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t229_period import SYSTEMS, Period  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t356_vertical_word import pour as pour_L  # noqa: E402
from t374_end_knows import tokens  # noqa: E402
from t387_runon_rhyme import regimen_lines  # noqa: E402

SEED = 389
ZL = "voynich_20261028/data/ZL3b-n.txt"
GROUP = {"Voynich": "voynich", "Voynich shuffled": "shuffle",
         "Latin Bible": "plain", "Italian Bible": "plain", "German Bible": "plain", "Hebrew Bible": "plain", "Greek Bible": "plain",
         "Pliny": "plain", "Dioscorides": "plain", "Apicius": "plain", "Sworn Book": "plain", "Dante": "plain", "Regimen": "plain", "Hymns": "plain",
         "Chant": "noplain", "Timm (re-cut)": "noplain", "Timm (own lines)": "noplain", "Gibberish": "noplain",
         "Naibbe": "cipher", "Mantua 1401": "cipher", "Tranchedino": "cipher"}
STAGE1 = ["Voynich", "Voynich shuffled", "Latin Bible", "Italian Bible", "German Bible", "Hebrew Bible", "Greek Bible", "Pliny", "Dioscorides",
          "Apicius", "Sworn Book", "Chant", "Timm (re-cut)", "Naibbe", "Mantua 1401", "Tranchedino"]
STAGE2 = ["Voynich", "Voynich shuffled", "Dante", "Regimen", "Hymns", "Timm (own lines)", "Gibberish"]
ITEMS1, ITEMS2 = ["1", "2", "3", "4", "5", "6", "7", "8", "10"], ["4", "5", "6", "8", "10"]
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CTX = {}


def setup(repo, bib, dl):
    mx.setup(str(repo), str(dl)); CTX.update(repo=Path(repo).resolve(), bib=Path(bib).resolve(), dl=Path(dl).resolve())


# ---------- Voynich layouts (each item's own loader) ----------

def voynich():
    if "V" not in CTX:
        repo = CTX["repo"]; rows = zl_lines(repo); hdr = headers(repo)
        CTX["V"] = dict(S={l: structure(l) for l in "AB"}, P={l: T.build(rows, l, hdr) for l in "AB"},
                        U={l: Q.layout_units(repo, l) for l in "AB"}, L=J.lines(repo / ZL))
    return CTX["V"]


def shuffled_voynich(seed=SEED):
    """Words shuffled within each page, line lengths and gap flags kept: no order is left to find."""
    V = voynich(); r = random.Random(seed); out = {"S": {}, "P": {}, "U": {}}
    for l in "AB":
        S = []
        for pg in V["S"][l]:
            ws = [w for para in pg for ln in para for w in ln]; r.shuffle(ws); it = iter(ws)
            S.append([[[next(it) for _ in ln] for ln in para] for para in pg])
        out["S"][l] = S
        for key in ("P", "U"):
            bypg = collections.defaultdict(list)
            for p in V[key][l]: bypg[p["page"]] += [w for ln in p["lines"] for w in ln]
            for ws in bypg.values(): r.shuffle(ws)
            its = {k: iter(v) for k, v in bypg.items()}
            out[key][l] = [dict(p, lines=[[next(its[p["page"]]) for _ in ln] for ln in p["lines"]]) for p in V[key][l]]
    bypg = collections.defaultdict(list)
    for lg, pg, ws, gaps, st, en in V["L"]: bypg[pg] += [tuple(w) for w in ws]
    for ws in bypg.values(): r.shuffle(ws)
    its = {k: iter(v) for k, v in bypg.items()}
    out["L"] = [(lg, pg, [next(its[pg]) for _ in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in V["L"]]
    return out


# ---------- panel streams (flat word lists of symbol tuples) ----------

def bible(lang): return [tuple(w) for w in (clean(x) for x in bible_u(CTX["bib"], lang)) if w]


def pliny_words(): return [tuple(w) for w in pliny(CTX["dl"], range(20, 28))]


def period(name):
    pl = [w.replace("j", "i").replace("v", "u") for w in pliny(CTX["dl"], set(range(20, 28)))]
    kw = next(v for k, v in SYSTEMS.items() if name.split()[0] in k); P = Period(pl, **kw)
    return [P.encode(w) for w in pl]


def chant():
    pages = mx.chant_text(mx.sample(mx.load(), words=40000, seed=1)); return [u for p in pages for _, u in p]


def stream(name):
    dl, repo = CTX["dl"], CTX["repo"]
    if name.endswith("Bible"): return bible(name.split()[0])
    return {"Pliny": pliny_words, "Dioscorides": lambda: [tuple(w) for w in dioscorides(dl)],
            "Apicius": lambda: [tuple(w) for w in ds.apicius()],
            "Sworn Book": lambda: [tuple(w) for w in voces.words_of(dl / "magic/juratus.htm")],
            "Chant": chant,
            "Timm (re-cut)": lambda: [tuple(vx.glyphs(w)) for w in vx.timm()],
            "Naibbe": lambda: [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()],
            "Mantua 1401": lambda: period("Mantua"), "Tranchedino": lambda: period("Tranchedino")}[name]()


# ---------- pours into the Voynich's lines (stage 1) ----------

def ntok_P(paras): return sum(len(l) for p in paras for l in p["lines"])


def fit_P(paras, n):
    """Leading paragraphs, whole pages only, holding at most n words."""
    out, k, cur, page = [], 0, [], None
    for p in paras:
        if p["page"] != page:
            out += cur; cur = []; page = p["page"]
        if k + sum(map(len, p["lines"])) > n: cur = []; break
        cur.append(p); k += sum(map(len, p["lines"]))
    return out + cur


def fit_L(L, n):
    out, k, cur, page = [], 0, [], None
    for l in L:
        if l[1] != page:
            out += cur; cur = []; page = l[1]
        if k + len(l[2]) > n: cur = []; break
        cur.append(l); k += len(l[2])
    return out + cur


def poured(s):
    """The stream in each format: A layout from word 0, B layout after A's words when the stream is long enough (else from 0 too);
    the pooled line format from word 0. A short stream fills the leading whole pages only."""
    V = voynich(); nA = ntok_P(V["P"]["A"]); nB = ntok_P(V["P"]["B"]); off = {"A": 0, "B": nA if len(s) >= nA + nB else 0}
    out = {"S": {}, "P": {}, "U": {}}
    for l in "AB":
        x = s[off[l]:]; vm = mean_len(words(V["S"][l]))
        out["S"][l] = wrap_into(x, skeleton(V["S"][l]), mean_len(x[:20000]) / vm)
        out["P"][l] = T.latin(fit_P(V["P"][l], len(x)), x, 0)
        out["U"][l] = WP.pour(fit_P(V["U"][l], len(x)), x)
    out["L"] = pour_L(fit_L(V["L"], len(s)), s)
    out["stream"] = s
    return out


# ---------- own lines (stage 2) ----------

def as_L(pages, layout="X"):
    """pages: list of paragraphs-lists; a paragraph is a list of lines (lists of symbol tuples). -> L format, no gaps."""
    out = []
    for pi, pg in enumerate(pages):
        for para in pg:
            para = [l for l in para if l]
            for li, l in enumerate(para):
                out.append((layout, f"p{pi}", [tuple(w) for w in l], [False] * len(l), li == 0, li == len(para) - 1))
    return out


def L_to_P(L):
    paras = []
    for lg, pg, ws, gaps, st, en in L:
        if st or not paras or paras[-1]["page"] != pg: paras.append(dict(page=pg, sec=None, lines=[]))
        paras[-1]["lines"].append([tuple(w) for w in ws])
    return paras


def chunk(lines, per):
    return [[lines[i:i + per]] for i in range(0, len(lines), per)]


def own(name):
    dl, repo = CTX["dl"], CTX["repo"]
    if name == "Dante": L = as_L(chunk([[tuple(w) for w in (clean("".join(x)) for x in v) if w] for v in dante(dl)], 30))
    elif name == "Hymns": L = as_L(chunk([[tuple(w) for w in (clean("".join(x)) for x in v) if w] for v in hymns(dl)], 30))
    elif name == "Regimen": L = as_L(chunk([[tuple(w) for w in v] for v in regimen_lines(dl)], 30))
    elif name == "Timm (own lines)":
        ls = [[tuple(vx.glyphs(w)) for w in l.split()] for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") and l.split()]
        L = as_L(chunk(ls, 29))
    elif name == "Gibberish":
        pages = []
        for f in sorted((dl / "gaskell/gib").glob("*.txt")):
            pg = []
            for line in f.read_text(errors="replace").splitlines():
                if line.startswith("____"):
                    if pg: pages.append(pg); pg = []
                    continue
                ws = [tuple(w) for w in (clean(x) for x in line.lstrip("-").split()) if w]
                if not ws: continue
                if line.startswith("-") or not pg: pg.append([])
                pg[-1].append(ws)
            if pg: pages.append(pg)
        L = as_L(pages)
    else: raise KeyError(name)
    return dict(L=L, P={"X": L_to_P(L)}, stream=[w for l in L for w in l[2]])


# ---------- items: each core function unchanged, each item's own threshold ----------

def item1(X):
    out = {}
    for l in "AB":
        b, r = ratios(X["S"][l]); g, n = grid(X["S"][l]); best = max(g, key=g.get)
        out[l] = dict(base=b, first=r["first off"], both=r["both off"], gain=r["both off"] - r["first off"], best=list(best), best_v=g[best], pairs=n,
                      t219=r["both off"] >= r["first off"] + .3, t225=best[0] >= 1 and best[1] >= 1)
    pos = all(out[l]["t219"] and out[l]["t225"] for l in "AB")
    return dict(res=out, positive=pos, score=min(out[l]["gain"] for l in "AB"))


def item2(X):
    out = {}; T.PAIRINGS = {"word i -> word i+1": T.H_FEATS}  # first pairing only: its permutations come first, so its numbers are unchanged
    for l, s in (("A", 7), ("B", 1007)):
        R = {(d["pairing"], d["fx"], d["fy"]): d for d in T.screen(X["P"][l], s + 13)}; j = R[("word i -> word i+1", "L", "F")]
        out[l] = dict(n=j["n"], mi_z=j["mi_z"], same_oe=j["same_O"] / j["same_E"], same_z=j["same_z"],
                      pos=j["mi_z"] >= T.ZCUT and j["same_z"] <= -T.ZCUT)
    return dict(res=out, positive=all(out[l]["pos"] for l in "AB"), score=min(-out[l]["same_z"] for l in "AB"))


def item3(X):
    out = {}
    for l in "AB":
        s = LR.sep(X["P"][l], 3); out[l] = dict(f_given_rest=s["end -> F given rest"], rest_given_f=s["end -> rest given F"])
        out[l]["pos"] = out[l]["f_given_rest"] >= 3 and out[l]["f_given_rest"] > out[l]["rest_given_f"]
    return dict(res=out, positive=all(out[l]["pos"] for l in "AB"), score=min(out[l]["f_given_rest"] - out[l]["rest_given_f"] for l in "AB"))


def t328(L):
    """T328's main block as a function: same pairs, null, references and verdict."""
    P = J.pairs(L); r = random.Random(J.SEED)
    gap = [p for p in P if p[0] == "gap"]; space = [p for p in P if p[0] == "space"]; brk = [p for p in P if p[0] == "break"]
    if not gap: return None
    gp = {p[1] for p in gap}; space_g = [p for p in space if p[1] in gp]; brk_g = [p for p in brk if p[1] in gp]
    zg = J.z(gap, r); sg = J.same_oe(gap, r); zs, zb = [], []
    for _ in range(J.NREF): zs.append(J.z(J.matched(gap, space_g, r), r)); zb.append(J.z(J.matched(gap, brk_g, r), r))
    import statistics
    s5, s50, b50, b95 = J.pct(zs, .05), statistics.median(zs), statistics.median(zb), J.pct(zb, .95); ctl = s5 > b95
    v = ("control-failed" if not ctl else "holds" if zg >= s5 and zg > b95 else "breaks" if zg <= b95 and zg < s5 else "undecided")
    return dict(n=len(gap), z=zg, same_oe=sg, s5=s5, s50=s50, b50=b50, b95=b95, verdict=v)


def item4(X):
    L = X["L"]; J.NPERM = 200
    m = RF.compare(J.pairs(L), "break", set(), set(), random.Random(380), RF.NREF)
    brk = dict(m, call=("no power" if m["s50"] < 4 else "runs on" if m["z"] >= 3 and m["z"] >= m["s5"] else "stops" if m["z"] < 2 else "undecided"))
    gap = t328(L); pos = brk["call"] == "stops" and (gap is None or gap["verdict"] == "breaks")
    return dict(res=dict(brk=brk, gap=gap), positive=pos, score=brk["s50"] - brk["z"])


def item5(X):
    P = X["P"]; ks = list(P)
    if len(ks) == 2:
        x = K.test(P["A"], 0, (2, 5), 6, 11); y = K.test(P["B"], 0, (2, 5), 6, 12); c = (x["z"] + y["z"]) / math.sqrt(2)
        res = dict(A=dict(lines=x["lines"], z=x["z"]), B=dict(lines=y["lines"], z=y["z"]))
    else:
        y = K.test(P["X"], 0, (2, 5), 6, 11); c = y["z"]; res = dict(X=dict(lines=y["lines"], z=y["z"]))
    nl = sum(v["lines"] for v in res.values()); res["combined"] = c
    if nl < 100: return dict(res=res, positive=None, score=None, note=f"cannot take: {nl} lines of 6+ words")
    return dict(res=res, positive=c < K.THRESH, score=-c)


def item6(X):
    res, pk = VE.measure(X["L"], random.Random(358))
    return dict(res=dict(n=res[0][0], oe={d: res[d][1] for d in VE.DS}, z0=res[0][2], peak=pk), positive=pk >= .05 and res[0][2] >= 4, score=pk)


R367 = {"A": {"R_es": (.09, .24), "R_ee": (.08, .23), "R_ss": (.10, .34)}, "B": {"R_es": (.08, .19), "R_ee": (.07, .17), "R_ss": (.08, .27)}}


def item7(X):
    out = {}; dist = []
    for l in "AB":
        p = WP.profile(X["U"][l], random.Random(367)); call = {}
        for k, (lo, hi) in R367[l].items():
            v = p[k]; call[k] = "out" if v < lo / 2 or v > hi * 2 else "in" if lo / 1.5 <= v <= hi * 1.5 else "edge"
            dist.append(max(0., lo / 1.5 - v, v - hi * 1.5))
        out[l] = dict(cov=p["cov"], within=p["within"], **{k: p[k] for k in R367[l]}, call=call,
                      verdict="not word-like" if "out" in call.values() else "word-like" if all(c == "in" for c in call.values()) else "undecided")
    return dict(res=out, positive=all(out[l]["verdict"] == "word-like" for l in "AB"), score=-max(dist))


def item8(X):
    S = FF.side(tokens(X["L"], "end"), random.Random(375), FF.NPERM); Gs = S["G"]
    forms = [g for g in Gs if S["z"]["line"][g] >= FF.MINZ and S["ex"]["line"][0][g] >= FF.MINEX]
    top = sorted(Gs, key=lambda g: -S["ex"]["line"][0][g])[:3]
    return dict(res=dict(tokens=S["ex"]["line"][1], forms=["".join(map(str, f)) if isinstance(f, tuple) else f for f in forms],
                         top=[[str(g), S["ex"]["line"][0][g], S["z"]["line"][g]] for g in top]),
                positive=bool(forms), score=max([S["ex"]["line"][0][g] for g in Gs if S["z"]["line"][g] >= FF.MINZ] or [0.]))


def item10(X):
    if "LV" in X:
        v = {l: EL.windows([tuple(w) for x in X["LV"] if x[0] == l for w in x[2]], random.Random(EL.SEED)) for l in "AB"}; mfv = min(v.values())
        res = dict(A=v["A"], B=v["B"])
    else:
        ws = [w for w in X["stream"] if len(w) >= 2]
        if len(ws) < EL.N + 1: return dict(res={}, positive=None, score=None, note="too short")
        mfv = EL.windows(X["stream"][:EL.MINW], random.Random(EL.SEED)); res = dict(mf=mfv)
    return dict(res=res, positive=mfv >= CTX.get("V10", .777), score=mfv)


ITEMS = {"1": item1, "2": item2, "3": item3, "4": item4, "5": item5, "6": item6, "7": item7, "8": item8, "10": item10}


def text(name, stage):
    if name == "Voynich":
        V = voynich(); X = dict(S=V["S"], P=V["P"], U=V["U"], L=V["L"], LV=V["L"])
    elif name == "Voynich shuffled":
        X = shuffled_voynich(); X["LV"] = X["L"]
    elif stage == 1: X = poured(stream(name))
    else: X = own(name)
    return X


def size(X):
    return dict(L_lines=len(X["L"]), L_words=sum(len(l[2]) for l in X["L"]),
                P_words={k: ntok_P(v) for k, v in X["P"].items()})


if __name__ == "__main__":
    setup(sys.argv[1], sys.argv[2], sys.argv[4]); out, stage = Path(sys.argv[5]), int(sys.argv[6])
    items = (ITEMS1 if stage == 1 else ITEMS2) if sys.argv[7] == "all" else sys.argv[7].split(",")
    names = (STAGE1 if stage == 1 else STAGE2) if sys.argv[8] == "all" else sys.argv[8].split(",")
    V = voynich(); CTX["V10"] = min(EL.windows([tuple(w) for x in V["L"] if x[0] == l for w in x[2]], random.Random(EL.SEED)) for l in "AB")
    out.parent.mkdir(parents=True, exist_ok=True)
    for name in names:
        t0 = time.time(); X = text(name, stage); sz = size(X)
        print(f"{name}: loaded in {time.time() - t0:.0f}s {sz}", file=sys.stderr, flush=True)
        for it in items:
            t1 = time.time()
            try:
                r = ITEMS[it](X)
            except Exception as e:  # an item that cannot take a text is reported, not adapted
                r = dict(res={}, positive=None, score=None, note=f"cannot take: {type(e).__name__}: {e}")
            rec = dict(stage=stage, text=name, group=GROUP[name], item=it, secs=round(time.time() - t1, 1), size=sz, **r)
            with open(out, "a") as f: f.write(json.dumps(rec, default=lambda o: list(o) if isinstance(o, (set, tuple)) else str(o)) + "\n")
            print(f"  item {it}: positive={rec['positive']} score={rec['score']} ({rec['secs']}s)", file=sys.stderr, flush=True)
