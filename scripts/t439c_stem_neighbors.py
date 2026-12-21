"""T439c: is the post-stem start a restart of the pen, or the register of words that sit beside a drawing?

Scribe's process. After a plant stem the next word opens like a line start (T434c, R .67 / .64), but q, t and k nearly
vanish there and o rises, which leans toward the label profile (q .01, o .52): the other words written beside a drawing.
Two ways a scribe could make that. (1) Restart: the pen lifts, crosses the stem and lands; only the word written at the
landing takes the start form. (2) Register: words written next to a drawing are chosen from a drawing-side kind of word
(label-like), whatever the pen did; then the word just before the stem, whose start follows an ordinary in-line junction,
and the second word after it, also lean that way.

Statistic. Clean P0/P1 lines with drawing gaps (<->). Kinds: PG = first word after a gap; PRE = word just before a gap
(not the line's first word, not itself after a gap); POST2 = word after a PG word (not before a gap); MID = other inner
words (not first or last in the line, not PG, PRE or POST2). Last words of lines are left out. s(g) = log P_PG(g) /
P_MID(g) over first glyphs (T434c's glyph set, add-0.5 smoothing), from the other half of the pages. PRE, POST2 and MID
tokens have an in-line previous word; their score is taken as a residual r = s - E_MID[s | previous end glyph, layout]
(same fold), so the junction from the word before does not move them. On pages with PG tokens: D_X = mean over pages,
weighted by the page's X count, of (mean r over the page's X tokens - mean r over its MID tokens); D_PG with plain s
(the junction does not cross a stem, T328). R_NB = D_NB / D_PG, NB = PRE and POST2 pooled: 0 if the neighbours start as
mid-line words given their junction, 1 if as post-stem words. 95% CIs from 1,000 page bootstraps (scores held fixed).

Falsifier of the register reading: R_NB near 0.
Competing mechanism: restart at the landing only. A third, shared words: neighbours of a stem could share vocabulary
with post-stem words through the page's topic; the within-page comparison removes page vocabulary, not stem-side words.

Decision rule (fixed before any Voynich number). Supported (a drawing-side register reaches the stem's neighbours) if
R_NB >= .25 and CI lower > 0 in both ZL and IT2a. Refuted (restart at the landing only) if R_NB CI upper < .25 in both.
Otherwise undecided. PRE and POST2 separately, and the q+t+k and d+y+s shares, are descriptive.

Controls (run first). Negative: every PRE and POST2 token replaced by a random MID token of its own page with the same
previous end glyph (else any MID token of the page): R_NB CI must include 0. Positive: the negative control's text with
each NB token replaced, with probability .5, by a random PG token of the same layout from another page: R_NB >= .3 with
CI lower > 0. Specificity: Naibbe and Timm poured into the Voynich's lines word for word (gap positions kept), scored
with the Voynich's tables: their D_NB CI must include 0.

Usage: t439c_stem_neighbors.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, itertools, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4393
first = C.first
END = __import__("re").compile(r"(cth|ckh|cph|cfh|ch|sh|[a-z])$")


def last(w): return END.search(w)[1]


def tokens(L):
    """(page, layout, kind, word, previous end glyph or None)."""
    out = []
    for l in L:
        if not l["clean"] or l["ltype"] not in ("P0", "P1"): continue
        ws, gb, n = l["words"], l["gapb"], len(l["words"])
        for i, w in enumerate(ws):
            if i == 0:
                kind = None if l["pstart"] else "LS"
            elif i == n - 1: kind = None
            elif gb[i]: kind = "PG"
            elif i + 1 < n and gb[i + 1]: kind = "PRE"
            elif gb[i - 1] and i - 1 > 0: kind = "POST2"
            else: kind = "MID"
            if kind: out.append((l["page"], l["lang"], kind, w, last(ws[i - 1]) if i and not gb[i] else None))
    return out


def tables(toks, fold):
    fns, exp = {}, {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        fns[f] = C.score_fn([first(t[3]) for t in tr if t[2] == "PG"], [first(t[3]) for t in tr if t[2] == "MID"])
    for f in (0, 1):
        acc = collections.defaultdict(list)
        for t in toks:
            if t[2] == "MID" and fold[t[0]] == f: acc[(t[1], t[4])].append(fns[f].get(first(t[3]), 0.0)); acc[(t[1], None)].append(acc[(t[1], t[4])][-1])
        exp[f] = {k: sum(v) / len(v) for k, v in acc.items()}
    return fns, exp


def values(toks, fold, fns, exp):
    out = []
    for t in toks:
        f = fold.get(t[0], 0); s = fns[f].get(first(t[3]), 0.0)
        if t[2] in ("PRE", "POST2", "MID"):
            r = s - exp[f].get((t[1], t[4]), exp[f].get((t[1], None), 0.0))
        else: r = s
        out.append((s, r))
    return out


def page_table(toks, vals):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for t, (s, r) in zip(toks, vals):
        k = t[2]; by[t[0]][k].append(r if k != "PG" else s)
        if k == "MID": by[t[0]]["MIDs"].append(s)
        if k in ("PRE", "POST2"): by[t[0]]["NB"].append(r)
    return {p: d for p, d in by.items() if d["PG"] and d["MID"]}


def dstat(tab, pages, kind):
    num = den = 0.0
    for p in pages:
        d = tab[p]
        if not d[kind]: continue
        ref = d["MIDs"] if kind == "PG" else d["MID"]; w = len(d[kind])
        num += w * (sum(d[kind]) / len(d[kind]) - sum(ref) / len(ref)); den += w
    return num / den if den else float("nan")


def rstat(toks, vals, rnd):
    tab = page_table(toks, vals); pages = sorted(tab); out = dict(pages=len(pages))
    pt = {k: dstat(tab, pages, k) for k in ("PG", "NB", "PRE", "POST2")}
    boots = collections.defaultdict(list)
    for _ in range(NBOOT):
        bp = [pages[rnd.randrange(len(pages))] for _ in pages]; dp = dstat(tab, bp, "PG")
        for k in ("NB", "PRE", "POST2"):
            boots[k].append(dstat(tab, bp, k) / dp if dp else float("nan")); boots["D" + k].append(dstat(tab, bp, k))
    for k in ("NB", "PRE", "POST2"):
        b = sorted(x for x in boots[k] if x == x); bd = sorted(x for x in boots["D" + k] if x == x)
        out[k] = dict(n=sum(len(tab[p][k]) for p in pages), D=pt[k], R=pt[k] / pt["PG"], lo=b[int(.025 * len(b))], hi=b[int(.975 * len(b)) - 1],
                      dlo=bd[int(.025 * len(bd))], dhi=bd[int(.975 * len(bd)) - 1])
    out["DPG"] = pt["PG"]; out["npg"] = sum(len(tab[p]["PG"]) for p in pages)
    return out


def plant(toks, rnd, mode):
    mid = collections.defaultdict(list); pgl = collections.defaultdict(list)
    for t in toks:
        if t[2] == "MID": mid[(t[0], t[4])].append(t); mid[(t[0], None)].append(t)
        if t[2] == "PG": pgl[t[1]].append(t)
    out = []
    for t in toks:
        if t[2] in ("PRE", "POST2"):
            pool = mid.get((t[0], t[4])) or mid.get((t[0], None))
            if pool: t = (t[0], t[1], t[2], rnd.choice(pool)[3], t[4])
            if mode == "pos" and rnd.random() < .5:
                c = [x for x in (rnd.choice(pgl[t[1]]) for _ in range(20)) if x[0] != t[0]]
                if c: t = (t[0], t[1], t[2], c[0][3], t[4])
        out.append(t)
    return out


def poured(L, stream):
    it = itertools.cycle(stream); out = []
    for l in L:
        nl = dict(l); nl["words"] = [next(it) for _ in l["words"]]; out.append(nl)
    return tokens(out)


def fmt(x): return f"{x['R']:+.3f} ({x['lo']:+.3f} to {x['hi']:+.3f})"


def shares(toks, kinds, glyphs):
    """Page-matched shares: weighted by the page's PG count, the share of first glyphs in `glyphs` per kind."""
    by = collections.defaultdict(lambda: collections.defaultdict(list)); w = collections.Counter()
    for t in toks:
        by[t[0]][t[2]].append(first(t[3]) in glyphs)
        if t[2] == "PG": w[t[0]] += 1
    out = {}
    for k in kinds:
        num = den = 0.0
        for p, d in by.items():
            if w[p] and d[k]: num += w[p] * sum(d[k]) / len(d[k]); den += w[p]
        out[k] = num / den if den else float("nan")
    return out


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    outd.mkdir(parents=True, exist_ok=True)
    md = ["## T439c: post-stem start: restart of the pen, or a register of words beside the drawing?\n",
          "R_NB = D_NB / D_PG: the shift of the stem's neighbours (the word before it, the second word after it) toward the post-stem "
          "first-glyph profile, given their junction, as a share of the post-stem words' own shift. 95% CI from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = tokens(L); fold = C.folds(toks); rnd = random.Random(SEED)
        cnt = collections.Counter(t[2] for t in toks)
        md += [f"### {v}: " + ", ".join(f"{k} {cnt[k]}" for k in ("LS", "PG", "PRE", "POST2", "MID")) + " tokens\n",
               "| Text | Pages | PG | D_PG | NB tokens | D_NB (95% CI) | R_NB (95% CI) |", "|---|---:|---:|---:|---:|---|---|"]
        rows = {}
        for name, mode in (("Positive: half the neighbours swapped for post-stem words", "pos"), ("Negative: neighbours swapped for junction-matched mid-line words", "neg")):
            tk = plant(toks, random.Random(SEED), mode); fns, exp = tables(tk, fold); r = rstat(tk, values(tk, fold, fns, exp), rnd); rows[mode] = r
            md.append(f"| {name} | {r['pages']} | {r['npg']} | {r['DPG']:+.3f} | {r['NB']['n']} | {r['NB']['D']:+.3f} ({r['NB']['dlo']:+.3f} to {r['NB']['dhi']:+.3f}) | {fmt(r['NB'])} |")
        fns, exp = tables(toks, fold)
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            tk = poured(L, st); fk = {t[0]: fold.get(t[0], 0) for t in tk}
            r = rstat(tk, values(tk, fk, fns, exp), rnd); rows[name] = r
            md.append(f"| {name} poured, Voynich's tables | {r['pages']} | {r['npg']} | {r['DPG']:+.3f} | {r['NB']['n']} | {r['NB']['D']:+.3f} ({r['NB']['dlo']:+.3f} to {r['NB']['dhi']:+.3f}) | |")
        pos, neg = rows["pos"]["NB"], rows["neg"]["NB"]
        ok = (pos["R"] >= .3 and pos["lo"] > 0 and neg["lo"] <= 0 <= neg["hi"] and all(rows[n]["NB"]["dlo"] <= 0 <= rows[n]["NB"]["dhi"] for n in ("Naibbe", "Timm")))
        res[(v, "ctrl")] = ok; md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}.\n")
        if phase == "controls" or not ok: continue
        r = rstat(toks, values(toks, fold, fns, exp), rnd); res[(v, "V")] = r
        md += ["| Voynich | Subset | Pages | PG | D_PG | Kind | Tokens | D (95% CI) | R (95% CI) |", "|---|---|---:|---:|---:|---|---:|---|---|"]
        for sub, tk_idx in [("all", None)] + [(lay, lay) for lay in "AB"]:
            if tk_idx is None: tk, vl, rr = toks, None, r
            else:
                idx = [i for i, t in enumerate(toks) if t[1] == tk_idx]; tk = [toks[i] for i in idx]
                vv = values(toks, fold, fns, exp); rr = rstat(tk, [vv[i] for i in idx], rnd)
            for k in ("NB", "PRE", "POST2"):
                x = rr[k]; md.append(f"| Voynich {v} | {sub} | {rr['pages']} | {rr['npg']} | {rr['DPG']:+.3f} | {k} | {x['n']} | {x['D']:+.3f} ({x['dlo']:+.3f} to {x['dhi']:+.3f}) | {fmt(x)} |")
        md += ["", "Descriptive, page-matched first-glyph shares (weighted by each page's post-stem count):", "",
               "| Glyphs | LS | PG | PRE | POST2 | MID |", "|---|---:|---:|---:|---:|---:|"]
        for lab, gs in (("q", {"q"}), ("t, k", {"t", "k"}), ("q, t, k", {"q", "t", "k"}), ("o", {"o"}), ("d, y, s", {"d", "y", "s"})):
            sh = shares(toks, ("LS", "PG", "PRE", "POST2", "MID"), gs); md.append(f"| {lab} | " + " | ".join(f"{sh[k]:.3f}" for k in ("LS", "PG", "PRE", "POST2", "MID")) + " |")
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            nb = [res[(v, "V")]["NB"] for v in ("ZL", "IT2a")]
            if all(x["R"] >= .25 and x["lo"] > 0 for x in nb): verdict = "supported: a drawing-side register reaches the stem's neighbours"
            elif all(x["hi"] < .25 for x in nb): verdict = "refuted: the start form belongs to the landing word only"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t439c_controls.md" if phase == "controls" else "t439c.md")).write_text("\n".join(md)); print("\n".join(md))
