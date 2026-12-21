"""T418c: does B's last word shrink in lines that stop short of the margin?
Scribe's process: B's line-final words are shorter than mid-line words (+6.9%, F171), more so in crowded lines (F085). Two habits give
that. Fitting the margin: as the pen nears the right edge the scribe picks a shorter form so the word fits; a line that ends early (a
paragraph's last line, where the text simply runs out) feels no edge and keeps full-length last words. A line-end form: the last word
of every line takes a shorter shape (as m stands for r at the line end, F383), whether or not the edge is near.
Falsifier of margin fitting: short paragraph-final lines shrink their last word as much as full lines with the same number of words.
Lines: paragraph lines without drawing gaps, last word readable, 3+ readable words, paragraphs of 2+ lines. Fill = EVA characters plus
spaces, over the median fill of the page's non-final lines (same layout). Full lines: non-final, not paragraph-first lines. Short
lines: paragraph-final lines with fill <= .6. Per line s = mean glyph-unit length of words 2 .. n-1 minus the last word's length
(the line's first word left out). Strata by readable word count (3, 4, 5, 6, 7, 8+); F = mean s of full lines weighted to the short
lines' strata (strata with 10+ full lines), Sh = mean s of the short lines in those strata; R = Sh / F. 95% CIs: pages resampled
(2000 draws).
Controls (Latin Bible poured into the ZL lines, 10 pours at evenly spaced offsets): margin plant: in full lines (and all non-final
lines) the last word is replaced with probability .2 by a Latin word two letters shorter; line-end plant: the same in every line.
Negative: no plant.
Rule, fixed before running (scored in B; A, whose last words are not shorter (F171), is descriptive unless F's CI is above 0).
Scored only if F's CI lies above 0. Margin fitting if R's CI upper end is below .5; a line-end form if R's CI lower end is above .5;
else undecided. Control-failed unless the margin plant reads margin fitting and the line-end plant a line-end form in 8+ of 10 pours
each, and the unplanted pours are scored (F's CI above 0) in at most 1 of 10.
Secondary, descriptive: the same with last words ending in m or g left out; full paragraph-final lines (fill >= .9) as a third group.
Usage: t418c_short_line_end.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
NBOOT, NPOUR, SEED, STRATA = 2000, 10, 4183, (3, 4, 5, 6, 7, 8)


def full_lines(path):
    """Paragraph lines: dict(lg, page, toks=[(sep_before, glyph list or None)], chars, start, end, gap). sep: '', '.', ',' or 'gap'."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = LOC.match(raw)
        if not m or not lang.get(m[1]): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        toks, sep, gap = [], "", False
        for x in re.split(r"([.,])", t):
            if x in (".", ","): sep = sep if sep in ("gap", ".") and x == "," else ("gap" if sep == "gap" else x); continue
            if not x: continue
            if x == "GAP": sep = "gap" if toks else ""; gap = gap or bool(toks); continue
            toks.append((sep if toks else "", vx.glyphs(x) if re.fullmatch(r"[a-z]+", x) else None)); sep = ""
        if toks:
            chars = sum(len(re.sub(r"[^a-z?]", "", x)) for x in re.split(r"[.,]", t) if x != "GAP") + len(toks) - 1
            out.append(dict(lg=lang[m[1]], page=m[1], toks=toks, chars=chars, start=start, end=end, gap=gap))
    for i, l in enumerate(out):  # paragraph index and first/last flags, split at flags and page changes
        l["pfirst"] = l["start"] or i == 0 or out[i - 1]["page"] != l["page"] or out[i - 1]["end"]
        l["plast"] = l["end"] or i == len(out) - 1 or out[i + 1]["page"] != l["page"] or out[i + 1]["start"]
    return out


def classify(L, lg):
    """Return (full, short, finalfull): lists of (page, n, s, last word)."""
    med = {}
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] == lg and not l["plast"]: by[l["page"]].append(l["chars"])
    med = {p: statistics.median(v) for p, v in by.items()}
    full, short, ff = [], [], []
    for l in L:
        if l["lg"] != lg or l["gap"] or l["page"] not in med or (l["pfirst"] and l["plast"]): continue
        ws = [w for _, w in l["toks"]]
        if ws[-1] is None: continue
        rd = [w for w in ws if w is not None]
        if len(rd) < 3: continue
        mid = [w for w in ws[1:-1] if w is not None]
        if not mid: continue
        rec = (l["page"], min(len(rd), STRATA[-1]), statistics.mean(len(w) for w in mid) - len(ws[-1]), tuple(ws[-1]))
        fill = l["chars"] / med[l["page"]]
        if not l["plast"] and not l["pfirst"]: full.append(rec)
        elif l["plast"] and fill <= .6: short.append(rec)
        elif l["plast"] and fill >= .9: ff.append(rec)
    return full, short, ff


def stat(full, short):
    fs, ss = collections.defaultdict(list), collections.defaultdict(list)
    for p, n, s, _ in full: fs[n].append(s)
    for p, n, s, _ in short: ss[n].append(s)
    ok = [n for n in ss if len(fs[n]) >= 10]; tot = sum(len(ss[n]) for n in ok)
    if not tot: return float("nan"), float("nan"), 0
    F = sum(len(ss[n]) / tot * statistics.mean(fs[n]) for n in ok); Sh = sum(s for n in ok for s in ss[n]) / tot
    return F, Sh, tot


def boot(full, short, r):
    pages = sorted({x[0] for x in full + short}); bf, bs = collections.defaultdict(list), collections.defaultdict(list)
    for x in full: bf[x[0]].append(x)
    for x in short: bs[x[0]].append(x)
    Fs, Rs = [], []
    for _ in range(NBOOT):
        pk = [r.choice(pages) for _ in pages]
        F, Sh, _ = stat([x for p in pk for x in bf[p]], [x for p in pk for x in bs[p]])
        if F == F: Fs.append(F); Rs.append(Sh / F if F else float("inf"))
    Fs.sort(); Rs.sort(); k = len(Fs)
    return (Fs[int(.025 * k)], Fs[int(.975 * k) - 1]), (Rs[int(.025 * k)], Rs[int(.975 * k) - 1])


def verdict(Fci, Rci):
    if Fci[0] <= 0: return "not scored (no shortening in full lines)"
    return "margin fitting" if Rci[1] < .5 else "line-end form" if Rci[0] > .5 else "undecided"


def poured(L, lat, plant, r):
    """Latin words poured into the readable word slots; plant 'margin' (non-final lines) or 'form' (all lines) shortens last words."""
    bylen = collections.defaultdict(list)
    for w in set(lat): bylen[len(w)].append(tuple(w))
    it = iter(lat); out = []
    for l in L:
        toks = [(s, tuple(next(it)) if w is not None else None) for s, w in l["toks"]]
        last = toks[-1][1]
        if plant and last and (plant == "form" or not l["plast"]) and len(last) >= 4 and r.random() < .2:
            toks[-1] = (toks[-1][0], r.choice(bylen[len(last) - 2]))
        out.append(dict(l, toks=toks))
    return out


def row(name, lg, full, short, ff, r):
    F, Sh, n = stat(full, short); Fci, Rci = boot(full, short, r); F2, S2, _ = stat(full, ff)
    v = verdict(Fci, Rci)
    return v, (f"| {name} | {lg} | {len(full)} / {n} / {len(ff)} | {F:+.3f} ({Fci[0]:+.3f} to {Fci[1]:+.3f}) | {Sh:+.3f} | "
               f"{Sh / F if F else float('nan'):.2f} ({Rci[0]:.2f} to {Rci[1]:.2f}) | {S2:+.3f} vs {F2:+.3f} | {v} |")


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; off = len(lat) // NPOUR
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = full_lines(repo / "voynich_20261028/data/IT2a-n.txt")
    hdr = ["| Text | Layout | Lines full / short (matched) / full final | F full lines (CI) | Sh short final lines | R = Sh / F (CI) | "
           "Full final lines vs matched full | Reading |", "|---|---|---|---|---|---|---|---|"]
    md = ["## T418c: does the last word shrink in lines that stop short of the margin?\n",
          "s = mean length of words 2 .. n-1 minus the last word's length (glyph units). F: non-final, non-first paragraph lines weighted to the "
          "short lines' word counts; Sh: paragraph-final lines with fill <= .6. CIs: pages resampled.\n", "### Controls (Latin in the ZL lines)\n"] + hdr
    tally = collections.Counter()
    for plant in (None, "margin", "form"):
        for k in range(NPOUR):
            P = poured(ZL, lat[k * off:] + lat[:k * off], plant, random.Random(SEED + k))
            for lg in "B":
                v, line = row(f"Latin, {plant or 'no'} plant, pour {k + 1}", lg, *classify(P, lg), r); tally[(plant, v)] += 1
                if k < 3: md.append(line)
                print(line, file=sys.stderr, flush=True)
    ctl = tally[("margin", "margin fitting")] >= 8 and tally[("form", "line-end form")] >= 8 and \
        NPOUR - tally[(None, "not scored (no shortening in full lines)")] <= 1
    md += ["", "Control tallies over 10 pours (B layout): " + ", ".join(f"{p or 'no'} plant -> {v}: {c}" for (p, v), c in sorted(tally.items(), key=str)),
           f"\nControls: {'pass' if ctl else 'FAIL'} (margin plant read as margin fitting 8+/10, line-end plant as a line-end form 8+/10, "
           "no plant scored at most 1/10).\n", "### Voynich\n"] + hdr
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            full, short, ff = classify(L, lg); v, line = row(f"Voynich {name}", lg, full, short, ff, r); res[(name, lg)] = v; md.append(line)
            nm = lambda X: [x for x in X if x[3][-1] not in ("m", "g")]
            v2, line2 = row(f"Voynich {name}, last words in m/g left out", lg, nm(full), nm(short), nm(ff), r); md.append(line2)
            print(line, line2, sep="\n", file=sys.stderr, flush=True)
    a, b = res[("ZL", "B")], res[("IT2a", "B")]
    v = "control-failed" if not ctl else a if a == b else "undecided (transcriptions disagree)"
    md += ["", f"- B: ZL {a}; IT2a {b}: {v}.", f"- A (descriptive unless scored): ZL {res[('ZL', 'A')]}; IT2a {res[('IT2a', 'A')]}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
