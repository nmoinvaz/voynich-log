"""T434f: does a word written after a pen jump, with no line above it, open with o rather than q?

Scribe's process. Inside a line the previous word's last glyph steers the next word's first glyph (the junction); at a
line start the opening of the line above steers it (T330). T434c found that a word after a plant stem, which has
neither, opens with the line-start lead-ins d, y, s, but q, t and k nearly vanish and o rises (page-matched: q .04 vs
.11 mid-line and .16 at line starts; o .24 vs .17 and .17; T434r section 5), and labels lean the same way (q .01,
o .52). Lead, exploratory: with no steering at all, the scribe's default start is o, and q comes only from steering.
Untouched units to test it: the first word of each radial (R) and circular (C) text locus, where the pen starts a new
run along a radius or ring with no text line above. ("=" P loci were set aside before scoring: on f49v and f76r they are
ordinary line starts after a margin glyph.)

Statistic. F = the first word of each R or C locus; W = the other words of the same loci; both clean, at least two
glyphs (some rings hold runs of single glyphs, as on f57v). Page-matched shares: on each page with F and W words, the
share of F words starting with q (or o) minus the share of W words, weighted by the page's F count. Dq, Do with 95% CIs
from 1,000 page bootstraps. A line-start-like F (steered from an adjacent ring or radius) would have Dq >= 0, since line
starts carry more q than mid-line words.

Falsifier: Dq >= 0 or Do <= 0. Competing mechanisms: (1) ring and radius starts sit at fixed places (a marker or the
top of a circle) and could open with a set word; looked at descriptively by the commonest first words. (2) The ring's
later words are steered by the junction (it holds around circles, T384c), so W is a fair mid-line reference.

Controls (run first). Negative: F words replaced by random W words of other loci on the same page: both CIs include 0.
Positive: those replaced again, with probability .5, by random post-stem words (T434c's PG tokens): Dq CI upper < 0 and
Do CI lower > 0. Naibbe and Timm poured into the loci word for word: both CIs include 0.

Decision rule (fixed before any Voynich number). Supported (unsteered starts open with o, not q) if Dq CI upper < 0 and
Do CI lower > 0 in both ZL and IT2a; refuted if Dq CI lower > -0.03 and Do CI upper < 0.03 in both; otherwise undecided.

Usage: t434f_unsteered_starts.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, itertools, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4346


def rc_loci(repo, variant):
    out = []
    for raw in open(Path(repo) / "voynich_20261028/data" / T.FILES[variant], encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([RC]\w?)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        toks = [x for x in t.split(".") if x]
        out.append((m[1], m[4], toks))
    return out


def units(loci):
    """(page, 'F' or 'W', word) for clean words of >= 2 glyphs; F only if the locus's first token is such a word."""
    out = []
    for pg, typ, toks in loci:
        for i, w in enumerate(toks):
            if re.fullmatch(r"[a-z]+", w) and len(C.G1.findall(w)) >= 2: out.append((pg, "F" if i == 0 else "W", w))
    return out


def shares(us, pages, g):
    num = den = 0.0
    for p in pages:
        f = [u for u in us[p] if u[0] == "F"]; w = [u for u in us[p] if u[0] == "W"]
        if not f or not w: continue
        a = sum(C.first(x[1]) == g for x in f) / len(f); b = sum(C.first(x[1]) == g for x in w) / len(w)
        num += len(f) * (a - b); den += len(f)
    return num / den if den else float("nan")


def stat(un, rnd):
    by = collections.defaultdict(list)
    for p, k, w in un: by[p].append((k, w))
    pages = sorted(p for p in by if any(k == "F" for k, _ in by[p]) and any(k == "W" for k, _ in by[p]))
    dq, do = shares(by, pages, "q"), shares(by, pages, "o"); bq, bo = [], []
    for _ in range(NBOOT):
        bp = [pages[rnd.randrange(len(pages))] for _ in pages]; bq.append(shares(by, bp, "q")); bo.append(shares(by, bp, "o"))
    bq.sort(); bo.sort()
    nf = sum(1 for p in pages for k, _ in by[p] if k == "F"); nw = sum(1 for p in pages for k, _ in by[p] if k == "W")
    return dict(pages=len(pages), nf=nf, nw=nw, dq=dq, qlo=bq[25], qhi=bq[974], do=do, olo=bo[25], ohi=bo[974])


def plant(un, rnd, pg_words, rate):
    w_by = collections.defaultdict(list)
    for p, k, w in un:
        if k == "W": w_by[p].append(w)
    out = []
    for p, k, w in un:
        if k == "F":
            if w_by[p]: w = rnd.choice(w_by[p])
            if rnd.random() < rate: w = rnd.choice(pg_words)
        out.append((p, k, w))
    return out


def fmt(r): return (f"| {r['pages']} | {r['nf']} | {r['nw']} | {r['dq']:+.3f} ({r['qlo']:+.3f} to {r['qhi']:+.3f}) | "
                    f"{r['do']:+.3f} ({r['olo']:+.3f} to {r['ohi']:+.3f}) |")


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434f: do words written after a pen jump, with no line above, open with o rather than q?\n",
          "F = first word of each radial or circular text locus; W = its other words. Dq, Do = page-matched share of F words starting with q "
          "(or o) minus that of W words. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        loci = rc_loci(repo, v); un = units(loci); rnd = random.Random(SEED)
        pg_words = [t[3] for t in C.tokens(T.vlines(repo, v)) if t[2] == "PG" and len(C.G1.findall(t[3])) >= 2]
        md += [f"### {v}: {len(loci)} R and C loci\n", "| Text | Pages | F | W | Dq (95% CI) | Do (95% CI) |", "|---|---:|---:|---:|---|---|"]
        rows = {}
        for name, u in (("Negative: F swapped for W words of the page", plant(un, random.Random(SEED), pg_words, 0.0)),
                        ("Positive: then half swapped for post-stem words", plant(un, random.Random(SEED), pg_words, .5))):
            r = stat(u, rnd); rows[name] = r; md.append(f"| {name} " + fmt(r))
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            it = itertools.cycle(st); pl = [(pg, typ, [next(it) if re.fullmatch(r"[a-z]+", x) else x for x in toks]) for pg, typ, toks in loci]
            r = stat(units(pl), rnd); rows[name] = r; md.append(f"| {name} poured into the loci " + fmt(r))
        neg, pos = rows["Negative: F swapped for W words of the page"], rows["Positive: then half swapped for post-stem words"]
        inc = lambda r: r["qlo"] <= 0 <= r["qhi"] and r["olo"] <= 0 <= r["ohi"]
        ok = inc(neg) and pos["qhi"] < 0 and pos["olo"] > 0 and inc(rows["Naibbe"]) and inc(rows["Timm"])
        res[(v, "ctrl")] = ok; md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}.\n")
        if phase == "controls" or not ok: continue
        r = stat(un, rnd); res[(v, "V")] = r
        md += ["| Voynich | Pages | F | W | Dq (95% CI) | Do (95% CI) |", "|---|---:|---:|---:|---|---|", f"| Voynich {v} " + fmt(r)]
        for typ in "RC":
            r2 = stat(units([l for l in loci if l[1][0] == typ]), rnd); md.append(f"| Voynich {v}, {typ} loci only " + fmt(r2))
        fw = collections.Counter(w for p, k, w in un if k == "F"); fg = collections.Counter(C.first(w) for p, k, w in un if k == "F")
        wg = collections.Counter(C.first(w) for p, k, w in un if k == "W"); nf, nw = sum(fg.values()), sum(wg.values())
        md += ["", "Commonest first words: " + ", ".join(f"{w} {c}" for w, c in fw.most_common(8)) + ".",
               "First glyphs, F vs W (pooled): " + ", ".join(f"{g} {fg[g] / nf:.2f}/{wg[g] / nw:.2f}" for g in ("o", "q", "d", "y", "s", "ch", "sh", "t", "k")) + ".", ""]
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            V = [res[(v, "V")] for v in ("ZL", "IT2a")]
            if all(r["qhi"] < 0 and r["olo"] > 0 for r in V): verdict = "supported: unsteered starts open with o, not q"
            elif all(r["qlo"] > -.03 and r["ohi"] < .03 for r in V): verdict = "refuted: they open like the loci's later words"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434f_controls.md" if phase == "controls" else "t434f.md")).write_text("\n".join(md)); print("\n".join(md))
