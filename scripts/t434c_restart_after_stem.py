"""T434c: after jumping a plant stem, does the scribe start the next word as he starts a line?

Scribe's process. Inside a herbal line the pen lifts to cross a stem and lands on the far side. The glyph junction does
not cross the stem (T328), and word ends already change before a stem as they do before a line end (T374). At a line
start the first glyph also takes its own forms (y, s, d, t lead-ins and the like; STRUCTURE item 10, T379). If the stem
jump is a small line break for the hand, the word after the stem should open with line-start forms; if the scribe only
loses the junction, it should open like any mid-line word.

Statistic. Tokens of clean P0/P1 lines: LS = first word of a line that is not a paragraph's first line; PG = the first
word after a drawing gap inside a line (not the line's last word); MID = other inner words (not first, not last, not
after a gap). s(g) = log P_LS(g) / P_MID(g) over first glyphs (cth ckh cph cfh ch sh or a letter; add-0.5 smoothing),
estimated on the other half of the pages (pages split by alternate order of appearance), so no token scores itself.
On pages with PG tokens: D_X = weighted mean over pages of (mean s over the page's X tokens - mean s over its MID tokens),
weights = PG count of the page. R = D_PG / D_LS: 0 if post-stem words start as mid-line words, 1 if as line starts.
95% CI from 1,000 page bootstraps (scores held fixed).

Falsifier. R near 0 (CI upper bound < .25): the stem costs the junction but not the start form.
Competing mechanisms. (1) Losing the junction alone: since the junction reweights the first glyph around its mid-line
marginal, loss alone leaves the marginal (R near 0), so R > 0 needs a start form. (2) Post-stem words being different
vocabulary (plant-specific words): handled by the within-page comparison, not removed.

Controls (run first). Negative: the Voynich with each PG token replaced by a random MID token of its own page: R CI must
include 0. Positive: the negative control's text with each PG token replaced, with probability .5, by a random LS token of
the same layout (A/B) from another page (no real PG token left, so R should be near .5): R must reach .3 with CI lower
bound > 0. Specificity controls: Naibbe's and Timm's text poured
into the Voynich's lines word for word (gap positions kept), scored with the Voynich's s: their D_PG CI must include 0
(they have no stems, so nothing should change after one). Also reported, descriptive: the line-start shift D_LS in
Naibbe's and Timm's own lines (does either generator have line-start forms at all?).

Decision rule (fixed before any Voynich number). Supported (the pen restarts after a stem with line-start forms) if
R >= .25 and CI lower bound > 0 in both ZL and IT2a; refuted if CI upper bound < .25 in both; otherwise undecided.
Also reported, descriptive: R_lab, the PG shift toward the label words' first-glyph profile (labels vs MID).

Usage: t434c_restart_after_stem.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, itertools, math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402

NBOOT, SEED = 1000, 4343
G1 = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def first(w): return G1.match(w)[0]


def tokens(L):
    """(page, layout, kind, word) for LS, PG, MID tokens of clean P0/P1 lines."""
    out = []
    for l in L:
        if not l["clean"] or l["ltype"] not in ("P0", "P1"): continue
        ws, gb, n = l["words"], l["gapb"], len(l["words"])
        for i, w in enumerate(ws):
            if i == 0: kind = None if l["pstart"] else "LS"
            elif i == n - 1: kind = None
            elif gb[i]: kind = "PG"
            else: kind = "MID"
            if kind: out.append((l["page"], l["lang"], kind, w))
    return out


def folds(toks):
    order = list(dict.fromkeys(t[0] for t in toks)); return {p: i % 2 for i, p in enumerate(order)}


def score_fn(a, b):
    """log P_a(g) / P_b(g) with add-0.5 smoothing over the union inventory."""
    ca, cb = collections.Counter(a), collections.Counter(b); inv = set(ca) | set(cb); k = len(inv)
    na, nb = sum(ca.values()) + .5 * k, sum(cb.values()) + .5 * k
    return {g: math.log((ca[g] + .5) / na) - math.log((cb[g] + .5) / nb) for g in inv}


def scores(toks, fold, ref=None):
    """Per token score s under the other fold's LS-vs-MID (or ref-vs-MID if ref is a list of words) table."""
    fns = {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        a = [first(t[3]) for t in tr if t[2] == "LS"] if ref is None else [first(w) for w in ref]
        fns[f] = score_fn(a, [first(t[3]) for t in tr if t[2] == "MID"])
    return [fns[fold[t[0]]].get(first(t[3]), 0.0) for t in toks]


def page_table(toks, s):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for t, v in zip(toks, s): by[t[0]][t[2]].append(v)
    return {p: d for p, d in by.items() if d["PG"] and d["MID"]}


def dstat(tab, pages, kind):
    num = den = 0.0
    for p in pages:
        d = tab[p]
        if not d[kind]: continue
        w = len(d["PG"]); num += w * (sum(d[kind]) / len(d[kind]) - sum(d["MID"]) / len(d["MID"])); den += w
    return num / den if den else float("nan")


def rstat(toks, s, rnd):
    tab = page_table(toks, s); pages = sorted(tab)
    dp, dl = dstat(tab, pages, "PG"), dstat(tab, pages, "LS"); rs, ds = [], []
    for _ in range(NBOOT):
        bp = [pages[rnd.randrange(len(pages))] for _ in pages]
        a, b = dstat(tab, bp, "PG"), dstat(tab, bp, "LS"); ds.append(a)
        if b: rs.append(a / b)
    rs.sort(); ds.sort(); q = lambda v, x: v[int(x * len(v)) - (1 if x > .5 else 0)]
    return dict(pages=len(pages), npg=sum(len(tab[p]["PG"]) for p in pages), DPG=dp, DLS=dl, R=dp / dl if dl else float("nan"),
                lo=q(rs, .025), hi=q(rs, .975), dlo=q(ds, .025), dhi=q(ds, .975))


def plant(toks, rnd, mode):
    ls = collections.defaultdict(list); mid = collections.defaultdict(list)
    for t in toks:
        if t[2] == "LS": ls[t[1]].append(t)
        if t[2] == "MID": mid[t[0]].append(t)
    out = []
    for t in toks:
        if t[2] == "PG":
            t = (t[0], t[1], "PG", rnd.choice(mid[t[0]])[3])
            if mode == "pos" and rnd.random() < .5:
                c = [x for x in (rnd.choice(ls[t[1]]) for _ in range(20)) if x[0] != t[0]]
                if c: t = (t[0], t[1], "PG", c[0][3])
        out.append(t)
    return out


def poured_tokens(L, stream):
    it = itertools.cycle(stream); out = []
    for l in L:
        nl = dict(l); nl["words"] = [next(it) for _ in l["words"]]; out.append(nl)
    return tokens(out)


def own_line_shift(lines, per):
    """D_LS in a text's own lines: mean s(LS) - mean s(MID) with s from the other half of its pages (per-line pages of size per)."""
    toks = []
    for i, ws in enumerate(lines):
        for j, w in enumerate(ws):
            kind = "LS" if j == 0 else None if j == len(ws) - 1 else "MID"
            if kind: toks.append((i // per, None, kind, w))
    fold = folds(toks); s = scores(toks, fold)
    m = lambda k: sum(v for t, v in zip(toks, s) if t[2] == k) / sum(1 for t in toks if t[2] == k)
    return m("LS") - m("MID")


def fmt(r): return f"{r['R']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434c: after a plant stem, does the word start like a line start?\n",
          "R = D_PG / D_LS: the post-stem words' shift toward line-start first glyphs, as a share of the line starts' own shift, within "
          "pages that have stem gaps (0 = mid-line starts, 1 = line starts). s = log P_LS / P_MID of the first glyph, from the other half "
          "of the pages. 95% CI from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = tokens(L); fold = folds(toks); rnd = random.Random(SEED)
        cnt = collections.Counter(t[2] for t in toks)
        md += [f"### {v}: LS {cnt['LS']}, PG {cnt['PG']}, MID {cnt['MID']} tokens\n", "| Text | Pages | PG tokens | D_PG (95% CI) | D_LS | R (95% CI) |", "|---|---:|---:|---|---:|---|"]
        rows = {}
        for name, tk in (("Positive control: half the post-stem words swapped for line starts", plant(toks, random.Random(SEED), "pos")),
                         ("Negative control: post-stem words swapped for mid-line words of the page", plant(toks, random.Random(SEED), "neg"))):
            r = rstat(tk, scores(tk, fold), rnd); rows[name] = r
            md.append(f"| {name} | {r['pages']} | {r['npg']} | {r['DPG']:+.3f} ({r['dlo']:+.3f} to {r['dhi']:+.3f}) | {r['DLS']:+.3f} | {fmt(r)} |")
        s_v = scores(toks, fold); tabfn = {}
        for f in (0, 1):
            tr = [t for t in toks if fold[t[0]] != f]
            tabfn[f] = score_fn([first(t[3]) for t in tr if t[2] == "LS"], [first(t[3]) for t in tr if t[2] == "MID"])
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            tk = poured_tokens(L, st); fk = {t[0]: fold.get(t[0], 0) for t in tk}
            s = [tabfn[fk[t[0]]].get(first(t[3]), 0.0) for t in tk]; r = rstat(tk, s, rnd); rows[name] = r
            md.append(f"| {name} poured word for word, Voynich's s | {r['pages']} | {r['npg']} | {r['DPG']:+.3f} ({r['dlo']:+.3f} to {r['dhi']:+.3f}) | {r['DLS']:+.3f} | |")
        pos, neg = rows["Positive control: half the post-stem words swapped for line starts"], rows["Negative control: post-stem words swapped for mid-line words of the page"]
        ok = pos["R"] >= .3 and pos["lo"] > 0 and neg["lo"] <= 0 <= neg["hi"] and all(rows[n]["dlo"] <= 0 <= rows[n]["dhi"] for n in ("Naibbe", "Timm"))
        res[(v, "ctrl")] = ok
        md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}.\n")
        if phase == "controls" or not ok: continue
        r = rstat(toks, s_v, rnd); res[(v, "V")] = r
        md += ["| Voynich | Subset | Pages | PG tokens | D_PG (95% CI) | D_LS | R (95% CI) |", "|---|---|---:|---:|---|---:|---|",
               f"| Voynich {v} | all | {r['pages']} | {r['npg']} | {r['DPG']:+.3f} ({r['dlo']:+.3f} to {r['dhi']:+.3f}) | {r['DLS']:+.3f} | {fmt(r)} |"]
        for lay in "AB":
            idx = [i for i, t in enumerate(toks) if t[1] == lay]; r2 = rstat([toks[i] for i in idx], [s_v[i] for i in idx], rnd)
            md.append(f"| Voynich {v} | {lay} | {r2['pages']} | {r2['npg']} | {r2['DPG']:+.3f} ({r2['dlo']:+.3f} to {r2['dhi']:+.3f}) | {r2['DLS']:+.3f} | {fmt(r2)} |")
        labels = [w for x in T.vlabels(repo, v) for w in x["words"]]
        s_l = scores(toks, fold, ref=labels); tl = page_table(toks, s_l); pl = sorted(tl)
        mid_mean = sum(v_ for t, v_ in zip(toks, s_l) if t[2] == "MID") / sum(1 for t in toks if t[2] == "MID")
        fl = score_fn([first(w) for w in labels], [first(t[3]) for t in toks if t[2] == "MID"])
        lab_mean = sum(fl.get(first(w), 0) for w in labels) / len(labels)
        dpl = dstat(tl, pl, "PG"); dll = dstat(tl, pl, "LS")
        md.append(f"\nDescriptive, label profile (s = log P_label / P_MID, {len(labels)} label words): post-stem shift {dpl:+.3f}, line-start shift {dll:+.3f}, "
                  f"labels' own shift about {lab_mean - mid_mean:+.3f}; R_lab {dpl / (lab_mean - mid_mean):+.3f}.")
        fs = lambda kind: collections.Counter(first(t[3]) for t in toks if t[2] == kind)
        tops = {k: fs(k) for k in ("LS", "PG", "MID")}; lc = collections.Counter(first(w) for w in labels)
        gl = [g for g, _ in (tops["LS"] + tops["PG"] + tops["MID"] + lc).most_common(12)]
        md += ["", "| First glyph | " + " | ".join(gl) + " |", "|---|" + "---:|" * len(gl)]
        for k, c in list(tops.items()) + [("labels", lc)]:
            n = sum(c.values()); md.append(f"| {k} | " + " | ".join(f"{c[g] / n:.3f}" for g in gl) + " |")
        md.append("")
    if phase != "controls":
        md += ["### Line-start shift in the generators' own lines (descriptive)\n", "| Text | D_LS |", "|---|---:|",
               f"| Naibbe, own rows | {own_line_shift([l for l in T.naibbe_lines(repo) if l], 10):+.3f} |",
               f"| Timm, own lines | {own_line_shift([l for l in T.timm_lines(repo) if l], 29):+.3f} |", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["R"] >= .25 and res[(v, "V")]["lo"] > 0 for v in ("ZL", "IT2a")): verdict = "supported: after a stem the word starts like a line start"
            elif all(res[(v, "V")]["hi"] < .25 for v in ("ZL", "IT2a")): verdict = "refuted: after a stem the word starts like a mid-line word"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434c_controls.md" if phase == "controls" else "t434c.md")).write_text("\n".join(md)); print("\n".join(md))
