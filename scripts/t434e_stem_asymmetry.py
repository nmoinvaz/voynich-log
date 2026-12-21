"""T434e: does the scribe see a plant stem coming, or only restart after it?

Scribe's process. T434c found that the word after a stem opens with line-start forms at about two-thirds of the line
starts' shift. If the scribe plans the jump (he sees the stem ahead and treats the word before it as a line end), the
word before the stem should take line-end forms just as strongly. If he only meets the stem, lifts, and restarts on the
far side, the start after it changes more than the end before it. T434a found no lookahead at the line end either.

Statistic. As T434c, for word ends: LE = last word of a line that is not a paragraph's last line; PRE = the word just
before a drawing gap (not the line's first word); MID = inner words (not first, not last, not just before or after a gap).
s_end(g) = log P_LE(g) / P_MID(g) over last glyphs, from the other half of the pages; R_end = D_PRE / D_LE within pages
with gaps. R_start is T434c's R recomputed with the same MID set. Delta = R_start - R_end, 95% CI from 1,000 page
bootstraps drawn jointly for both.

Falsifier for the restart-only reading: Delta near 0 (the end before a stem changes as much as the start after it).
Competing mechanisms. (1) The end before a stem is squeezed against the drawing (T422b), which may itself change the end
glyph; it would raise R_end and push toward symmetry. (2) End forms are fewer and weaker than start forms in general:
handled by scaling each by its own line-edge shift.

Controls (run first; every control replaces all real PG and PRE words first). Negative: PG and PRE words replaced by MID
words of their page: R_end CI includes 0. Positive: PRE words then replaced, with probability .5, by LE words of the same
page: R_end >= .3 with CI lower > 0. Version 1 drew the planted words from other pages; its IT2a symmetric plant gave
Delta +.29 (CI +.14 to +.43), because end forms are more page-bound than start forms, so foreign-page line ends score
low against their new page (t434e_controls_v1.md). Version 2 draws them from the same page, fixed before any Voynich
number.
Symmetric plant: PG and PRE both built that way (each .5): Delta CI must include 0. Asymmetric plant: PG at .6, PRE at
.1: Delta CI lower bound must exceed 0. Naibbe and Timm poured word for word (gaps kept), Voynich's scores: D_PRE CI must
include 0.

Decision rule (fixed before any Voynich number). Asymmetric (the scribe restarts after a stem but does not end before it
as at a line end) if Delta CI lower bound > 0 in both ZL and IT2a; symmetric (the jump is planned) if Delta CI upper
bound < .15 in both; otherwise undecided.

Usage: t434e_stem_asymmetry.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, itertools, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4345


def last(w): return C.G1.findall(w)[-1]


def tokens(L):
    """(page, layout, kind, word): LS, PG (starts), LE, PRE (ends), MID; a word can be both PG and PRE."""
    out = []
    for l in L:
        if not l["clean"] or l["ltype"] not in ("P0", "P1"): continue
        ws, gb, n = l["words"], l["gapb"], len(l["words"])
        for i, w in enumerate(ws):
            before = i + 1 < n and gb[i + 1]
            if i == 0:
                if not l["pstart"]: out.append((l["page"], l["lang"], "LS", w))
            if i == n - 1:
                if not l["pend"] and n >= 2: out.append((l["page"], l["lang"], "LE", w))
            if 0 < i < n - 1:
                if gb[i]: out.append((l["page"], l["lang"], "PG", w))
                if before: out.append((l["page"], l["lang"], "PRE", w))
                if not gb[i] and not before: out.append((l["page"], l["lang"], "MID", w))
    return out


def tables(toks, fold):
    fs = {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        fs[(f, "start")] = C.score_fn([C.first(t[3]) for t in tr if t[2] == "LS"], [C.first(t[3]) for t in tr if t[2] == "MID"])
        fs[(f, "end")] = C.score_fn([last(t[3]) for t in tr if t[2] == "LE"], [last(t[3]) for t in tr if t[2] == "MID"])
    return fs


def page_tab(toks, fold, fs):
    """page -> {kind: [scores]} with start scores for LS/PG/MID-start and end scores for LE/PRE/MID-end."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for t in toks:
        f = fold.get(t[0], 0)
        if t[2] in ("LS", "PG"): by[t[0]][t[2]].append(fs[(f, "start")].get(C.first(t[3]), 0.0))
        elif t[2] in ("LE", "PRE"): by[t[0]][t[2]].append(fs[(f, "end")].get(last(t[3]), 0.0))
        else:
            by[t[0]]["MIDs"].append(fs[(f, "start")].get(C.first(t[3]), 0.0)); by[t[0]]["MIDe"].append(fs[(f, "end")].get(last(t[3]), 0.0))
    return {p: d for p, d in by.items() if d["MIDs"] and (d["PG"] or d["PRE"])}


def d(tab, pages, kind, gapkind, mid):
    num = den = 0.0
    for p in pages:
        x = tab[p]
        if not x[kind] or not x[gapkind]: continue
        w = len(x[gapkind]); num += w * (sum(x[kind]) / len(x[kind]) - sum(x[mid]) / len(x[mid])); den += w
    return num / den if den else float("nan")


def stats(tab, pages):
    rs = d(tab, pages, "PG", "PG", "MIDs") / d(tab, pages, "LS", "PG", "MIDs")
    re_ = d(tab, pages, "PRE", "PRE", "MIDe") / d(tab, pages, "LE", "PRE", "MIDe")
    return rs, re_, d(tab, pages, "PRE", "PRE", "MIDe")


def boot(toks, fold, rnd):
    fs = tables(toks, fold); tab = page_tab(toks, fold, fs); pages = sorted(tab)
    rs, re_, dp = stats(tab, pages); b = []
    for _ in range(NBOOT):
        bp = [pages[rnd.randrange(len(pages))] for _ in pages]; b.append(stats(tab, bp))
    q = lambda v, x: sorted(v)[int(x * len(v)) - (1 if x > .5 else 0)]
    dl = [x[0] - x[1] for x in b]
    return dict(Rs=rs, Re=re_, D=rs - re_, Dlo=q(dl, .025), Dhi=q(dl, .975), Relo=q([x[1] for x in b], .025), Rehi=q([x[1] for x in b], .975),
                Rslo=q([x[0] for x in b], .025), Rshi=q([x[0] for x in b], .975), dp=dp, dplo=q([x[2] for x in b], .025), dphi=q([x[2] for x in b], .975),
                npg=sum(len(tab[p]["PG"]) for p in pages), npre=sum(len(tab[p]["PRE"]) for p in pages))


def plant(toks, rnd, pg_rate, pre_rate):
    """Replace PG and PRE words by MID words of their page, then with the given rates by LS (for PG) or LE (for PRE) words
    of the same page (of the same layout if the page has none)."""
    pool = collections.defaultdict(list); mid = collections.defaultdict(list)
    for t in toks:
        if t[2] in ("LS", "LE"): pool[(t[2], t[0])].append(t); pool[(t[2], t[1])].append(t)
        if t[2] == "MID": mid[t[0]].append(t)
    out = []
    for t in toks:
        for kind, src, rate in (("PG", "LS", pg_rate), ("PRE", "LE", pre_rate)):
            if t[2] == kind:
                t = (t[0], t[1], kind, rnd.choice(mid[t[0]])[3])
                if rnd.random() < rate:
                    c = pool[(src, t[0])] or pool[(src, t[1])]
                    if c: t = (t[0], t[1], kind, rnd.choice(c)[3])
        out.append(t)
    return out


def fmt(r): return (f"| {r['npg']} | {r['npre']} | {r['Rs']:+.3f} ({r['Rslo']:+.3f} to {r['Rshi']:+.3f}) | {r['Re']:+.3f} ({r['Relo']:+.3f} to {r['Rehi']:+.3f}) "
                    f"| {r['D']:+.3f} ({r['Dlo']:+.3f} to {r['Dhi']:+.3f}) |")


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434e: does the scribe see a plant stem coming, or only restart after it?\n",
          "R_start: post-stem first-glyph shift toward line starts over the line starts' own shift (T434c). R_end: pre-stem last-glyph shift "
          "toward line ends over the line ends' own shift. Delta = R_start - R_end. 95% CIs from 1,000 joint page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = tokens(L); fold = C.folds(toks); rnd = random.Random(SEED)
        cnt = collections.Counter(t[2] for t in toks)
        md += [f"### {v}: " + ", ".join(f"{k} {cnt[k]}" for k in ("LS", "PG", "LE", "PRE", "MID")) + "\n",
               "| Text | PG | PRE | R_start (95% CI) | R_end (95% CI) | Delta (95% CI) |", "|---|---:|---:|---|---|---|"]
        rows = {}
        ctrls = {"neg": ("Negative: PG and PRE swapped for mid-line words", 0.0, 0.0), "pos": ("Positive: PRE half swapped for line ends", 0.0, .5),
                 "sym": ("Symmetric plant: PG and PRE each .5", .5, .5), "asym": ("Asymmetric plant: PG .6, PRE .1", .6, .1)}
        for k, (name, a, b) in ctrls.items():
            tk = plant(toks, random.Random(SEED), a, b)
            r = boot(tk, fold, rnd); rows[k] = r; md.append(f"| {name} " + fmt(r))
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            it = itertools.cycle(st); pl = []
            for l in L: nl = dict(l); nl["words"] = [next(it) for _ in l["words"]]; pl.append(nl)
            tk = tokens(pl); fs = tables(toks, fold); tab = page_tab(tk, fold, fs); pages = sorted(tab)
            dp = d(tab, pages, "PRE", "PRE", "MIDe"); bs = sorted(d(tab, [pages[rnd.randrange(len(pages))] for _ in pages], "PRE", "PRE", "MIDe") for _ in range(NBOOT))
            rows[name] = (dp, bs[25], bs[974]); md.append(f"| {name} poured, Voynich's scores: D_PRE {dp:+.3f} ({bs[25]:+.3f} to {bs[974]:+.3f}) | | | | | |")
        ok = (rows["neg"]["Relo"] <= 0 <= rows["neg"]["Rehi"] and rows["pos"]["Re"] >= .3 and rows["pos"]["Relo"] > 0
              and rows["sym"]["Dlo"] <= 0 <= rows["sym"]["Dhi"] and rows["asym"]["Dlo"] > 0 and all(rows[n][1] <= 0 <= rows[n][2] for n in ("Naibbe", "Timm")))
        res[(v, "ctrl")] = ok; md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}.\n")
        if phase == "controls" or not ok: continue
        r = boot(toks, fold, rnd); res[(v, "V")] = r
        md += ["| Voynich | PG | PRE | R_start (95% CI) | R_end (95% CI) | Delta (95% CI) |", "|---|---:|---:|---|---|---|", f"| Voynich {v} " + fmt(r)]
        for lay in "AB":
            r2 = boot([t for t in toks if t[1] == lay], fold, rnd); md.append(f"| Voynich {v}, {lay} " + fmt(r2))
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["Dlo"] > 0 for v in ("ZL", "IT2a")): verdict = "supported (asymmetric): the scribe restarts after a stem but does not end before it as at a line end"
            elif all(res[(v, "V")]["Dhi"] < .15 for v in ("ZL", "IT2a")): verdict = "refuted (symmetric): the jump is planned"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434e_controls.md" if phase == "controls" else "t434e.md")).write_text("\n".join(md)); print("\n".join(md))
