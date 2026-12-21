"""T383a: do overmarks follow rules of their own? A mark slot is a glyph that comes with or without a stroke above it: the plume
(ch/sh), the gallows loop (k/t, p/f, ckh/cth) and the bench under a gallows (k/ckh, t/cth, p/cph, f/cfh). The frame of a slot is
its word with every glyph of that class written without its mark, plus the slot's index. A fixed spelling makes the mark depend on
the frame only. A diacritic left to the scribe makes it also depend on where the word sits or on what was just written.
Per class and context: conditional mutual information I(mark; context | frame), z against permuting marks within (frame, page),
which keeps each page's own mix. Contexts: pos (first / last / inner word of a body line), par (paragraph first line vs body line,
inner words), juncI / juncM (previous word's last glyph, for slots at the word start / inside the word), next (next word's first
glyph), crowd (body-line inner words in lines longer than the page's median vs not), third (inner words by thirds of the line's
glyphs), prime (mark of the last slot of the class in another word within 8 words on the page; recomputed in each permutation).
Controls: Latin Bible poured into the same lines with u written V by fixed rules (none, line-last, crowded lines, priming,
junction), and the Voynich with ch written sh at rate .25 in line-final words.
Usage: t383_context.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md OUT.json [NPERM]"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, ZBAR, PRIME_WIN = 300, 5., 8
CLASSES = {
    "plume": {"ch": ("C", 0), "sh": ("C", 1)},
    "loop": {"k": ("K", 0), "t": ("K", 1)},
    "dloop": {"p": ("P", 0), "f": ("P", 1)},
    "bloop": {"ckh": ("B", 0), "cth": ("B", 1)},
    "bench": {"k": ("K", 0), "ckh": ("K", 1), "t": ("T", 0), "cth": ("T", 1), "p": ("P", 0), "cph": ("P", 1), "f": ("F", 0), "cfh": ("F", 1)},
}
LATIN = {"u": {"u": ("U", 0), "V": ("U", 1)}}
VARS = ("pos", "par", "juncI", "juncM", "next", "crowd", "third", "prime")
VOWELS = set("aeiouV")


def contexts(L):
    """Per word (line index, word index): dict of fixed contexts; also reading-order index and page."""
    med = {}
    by = collections.defaultdict(list)
    for lg, pg, ws, gaps, st, en in L:
        if not st: by[pg].append(sum(len(w) for w in ws))
    for pg, v in by.items(): med[pg] = statistics.median(v)
    out = {}; k = 0
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        n = len(ws); tot = sum(len(w) for w in ws); off = 0
        for j, w in enumerate(ws):
            c = {}
            inner = 0 < j < n - 1 and not gaps[j] and not gaps[j + 1]
            if not st:
                if j == 0: c["pos"] = "first"
                elif j == n - 1 and not en and not gaps[j]: c["pos"] = "last"
                elif inner: c["pos"] = "inner"
                if inner:
                    c["crowd"] = "long" if tot > med[pg] else "short"
                    c["third"] = min(2, int(3 * (off + len(w) / 2) / tot))
            if inner: c["par"] = "first-line" if st else "body"
            if j > 0 and not gaps[j]: c["prev"] = ws[j - 1][-1]
            if j < n - 1 and not gaps[j + 1]: c["next"] = ws[j + 1][0]
            out[(i, j)] = (c, k, pg); k += 1; off += len(w)
    return out


def tokens(L, cmap):
    """Slot tokens: dict(frame, mark, page, ctx, order, word key)."""
    C = contexts(L); T = []
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        for j, w in enumerate(ws):
            c, k, _ = C[(i, j)]; norm = tuple(cmap[g][0] if g in cmap else g for g in w)
            for s, g in enumerate(w):
                if g not in cmap: continue
                ctx = {v: c[v] for v in ("pos", "par", "crowd", "third", "next") if v in c}
                if "prev" in c: ctx["juncI" if s == 0 else "juncM"] = c["prev"]
                T.append(dict(frame=(norm, s), mark=cmap[g][1], page=pg, ctx=ctx, order=k, word=norm))
    # prime: most recent earlier token of the class in another word within PRIME_WIN words on the same page
    for t_i, t in enumerate(T):
        t["prior"] = None
        for q in range(t_i - 1, -1, -1):
            u = T[q]
            if u["page"] != t["page"] or t["order"] - u["order"] > PRIME_WIN: break
            if u["order"] < t["order"] and u["word"] != t["word"]: t["prior"] = q; break
    return T


def prep(T, var, mixed):
    """Integer arrays for one context: token index, frame id, context id (prime: prior token index) over mixed-frame tokens."""
    idx, fid, cid, prior = [], [], [], []; fi, ci = {}, {}
    for x, t in enumerate(T):
        if t["frame"] not in mixed: continue
        if var == "prime":
            if t["prior"] is None: continue
            prior.append(t["prior"]); c = None
        else:
            c = t["ctx"].get(var)
            if c is None: continue
            cid.append(ci.setdefault(c, len(ci)))
        idx.append(x); fid.append(fi.setdefault(t["frame"], len(fi)))
    return dict(idx=idx, fid=fid, cid=cid, prior=prior, cnames={v: k for k, v in ci.items()})


def cmi(P, marks):
    """I(mark; context | frame) in nats, and marked count / total per context value."""
    m = [marks[x] for x in P["idx"]]
    c = [marks[p] for p in P["prior"]] if P["prior"] else P["cid"]
    N = len(m)
    if not N: return 0., {}, {}
    n = collections.Counter(zip(P["fid"], c, m)); nf = collections.Counter(P["fid"]); nfc = collections.Counter(zip(P["fid"], c))
    nfm = collections.Counter(zip(P["fid"], m))
    i = sum(k * math.log(k * nf[f] / (nfc[(f, cc)] * nfm[(f, mm)])) for (f, cc, mm), k in n.items()) / N
    tot = collections.Counter(c); mk = collections.Counter(cc for cc, mm in zip(c, m) if mm)
    names = {1: "after-marked", 0: "after-plain"} if P["prior"] else P["cnames"]
    return i, {names[k]: mk[k] for k in tot}, {names[k]: v for k, v in tot.items()}


def strata(T):
    s = collections.defaultdict(list)
    for x, t in enumerate(T): s[(t["frame"], t["page"])].append(x)
    return [v for v in s.values() if len(v) > 1 and len({T[x]["mark"] for x in v}) > 1]


def measure(T, r, nperm):
    marks = [t["mark"] for t in T]; S = strata(T)
    mixed = {t["frame"] for t in T if t["mark"]} & {t["frame"] for t in T if not t["mark"]}
    P = {v: prep(T, v, mixed) for v in VARS}
    obs = {v: cmi(P[v], marks) for v in VARS}; null = {v: [] for v in VARS}; nmk = {v: collections.defaultdict(list) for v in VARS}
    for _ in range(nperm):
        pm = marks[:]
        for idx in S:
            v = [pm[x] for x in idx]; r.shuffle(v)
            for x, y in zip(idx, v): pm[x] = y
        for var in VARS:
            i, mk, tot = cmi(P[var], pm); null[var].append(i)
            for c in obs[var][2]: nmk[var][c].append(mk.get(c, 0))
    res = {}
    for var in VARS:
        i, mk, tot = obs[var]; nl = null[var]
        z = (i - statistics.mean(nl)) / (statistics.pstdev(nl) or 1e-9)
        vals = {}
        for c in tot:
            e = statistics.mean(nmk[var][c]); sd = statistics.pstdev(nmk[var][c]) or 1e-9
            vals[str(c)] = dict(n=tot[c], obs=mk.get(c, 0), exp=e, oe=mk.get(c, 0) / e if e else float("nan"), z=(mk.get(c, 0) - e) / sd)
        res[var] = dict(z=z, cmi=i, n=sum(tot.values()), vals=vals)
    return dict(tokens=len(T), mixed_frames=len(mixed), mixed_tokens=sum(t["frame"] in mixed for t in T),
                rate=sum(marks) / max(len(marks), 1), vars=res)


def plant_latin(B, rule, r):
    """u -> V by rule. B: poured lines with words as letter tuples."""
    C = contexts(B); out = []; hist = []  # hist: (order, page, word, mark) of earlier u-slots
    for i, (lg, pg, ws, gaps, st, en) in enumerate(B):
        nw = []
        for j, w in enumerate(ws):
            c, k, _ = C[(i, j)]; w = list(w)
            for s, g in enumerate(w):
                if g != "u": continue
                p = .5
                if rule == "pos": p = .8 if c.get("pos") == "last" else .4
                elif rule == "crowd": p = .8 if c.get("crowd") == "long" else .4
                elif rule == "juncM": p = .8 if (s > 0 and c.get("prev") in VOWELS) else .4
                elif rule == "prime":
                    pr = next((m for o, pp, ww, m in reversed(hist[-20:]) if pp == pg and k - o <= PRIME_WIN and o < k and ww != tuple(ws[j])), None)
                    if pr is not None and r.random() < .5: m = pr
                    else: m = int(r.random() < .5)
                    hist.append((k, pg, tuple(ws[j]), m)); w[s] = "V" if m else "u"; continue
                m = int(r.random() < p); w[s] = "V" if m else "u"
            nw.append(tuple(w))
        out.append((lg, pg, nw, gaps, st, en))
    return out


def plant_voynich(L, r):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [list(w) for w in ws]
        if not st and len(ws) > 1 and not en and not gaps[-1] and "ch" in ws[-1] and r.random() < .25:
            ws[-1][ws[-1].index("ch")] = "sh"
        out.append((lg, pg, [tuple(w) for w in ws], gaps, st, en))
    return out


def fmt_row(name, cls, m):
    v = m["vars"]
    def oe(var, c): x = v[var]["vals"].get(c); return f"{x['oe']:.2f} ({x['z']:+.1f})" if x else "-"
    return (f"| {name} | {cls} | {m['tokens']} | {m['mixed_tokens']} | {m['rate']:.2f} | " + " | ".join(f"{v[x]['z']:.1f}" for x in VARS) +
            f" | {oe('pos', 'first')} | {oe('pos', 'last')} | {oe('par', 'first-line')} | {oe('crowd', 'long')} | {oe('third', '2')} | {oe('prime', 'after-marked')} |")


if __name__ == "__main__":
    repo, bib, src, outp, outj = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]), Path(sys.argv[7])
    nperm = int(sys.argv[8]) if len(sys.argv) > 8 else NPERM; r = random.Random(383); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    R = {}
    for rule in ("none", "pos", "crowd", "prime", "juncM"):
        R[f"latin_{rule}"] = {"u": measure(tokens(plant_latin(B, rule, r), LATIN["u"]), r, nperm)}; print("done", rule, flush=True)
    R["voynich_planted"] = {"plume": measure(tokens(plant_voynich(L, r), CLASSES["plume"]), r, nperm)}
    for lang in ("AB", "A", "B"):
        LL = L if lang == "AB" else [l for l in L if l[0] == lang]
        R[f"voynich_{lang}"] = {cls: measure(tokens(LL, cm), r, nperm if lang == "AB" else max(50, nperm // 3)) for cls, cm in CLASSES.items()}; print("done", lang, flush=True)
    neg = R["latin_none"]["u"]["vars"]
    ctl = dict(neg=all(neg[v]["z"] < ZBAR for v in VARS), **{rule: R[f"latin_{rule}"]["u"]["vars"][rule]["z"] >= ZBAR for rule in ("pos", "crowd", "prime", "juncM")},
               voynich_plant=R["voynich_planted"]["plume"]["vars"]["pos"]["z"] >= ZBAR)
    R["controls"] = ctl; outj.write_text(json.dumps(R, indent=1))
    md = [f"## T383a: context rules of overmarks ({src})\n",
          f"Mark slots per class; frame = word with the class's marks removed + slot index. z of I(mark; context | frame) against {nperm} "
          "permutations of marks within (frame, page). O/E: marked tokens in that context over the permutation mean (count z). "
          "Classes: plume ch->sh, loop k->t, dloop p->f, bloop ckh->cth, bench gallows->benched gallows. Latin: u->V planted.\n",
          "| Text | Class | Slots | In mixed frames | Marked rate | " + " | ".join(f"z {v}" for v in VARS) +
          " | O/E line-first | O/E line-last | O/E para first line | O/E long line | O/E last third | O/E after a marked slot |",
          "|---|---|---:|---:|---:|" + "---:|" * len(VARS) + "---:|---:|---:|---:|---:|---:|"]
    for name, d in R.items():
        if name == "controls": continue
        for cls, m in d.items(): md.append(fmt_row(name, cls, m))
    md += ["", f"- Controls: {ctl}",
           f"- Rule, fixed before the run: a context governs a class if its z >= {ZBAR:.0f} in both transcriptions (Voynich A+B). Controls pass if "
           "unmarked-rule Latin has no z >= 5, each planted Latin rule is caught by its own context at z >= 5, and the planted Voynich line-final "
           "plume is caught by pos at z >= 5. juncI is expected from the known junction (first glyph set by the previous word) and does not count "
           "as a rule of the mark. Abbreviation sign: pos passes with line-last O/E > 1 and count z >= 5, and crowd or third passes with the "
           "mark rising in long lines or the last third. The cross-transcription verdict is in t383a.md.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
