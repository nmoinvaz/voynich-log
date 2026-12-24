"""T392: which language's commonest words have the Voynich's vowel/consonant patterns? A letter-for-letter cipher (plain or
homophonic) keeps every word's pattern, so the CV templates of the Voynich's commonest words (Sukhotin split, T391) should match those
of the source language's commonest words, once the Voynich's known positional changes are set aside.
Profile: the TOP commonest word types, each as its CV template, weighted by token count. Distance: Jensen-Shannon divergence (bits).
Each text's vowel/consonant split is Sukhotin's on its own whole words.
Modes: "full" templates whole words; "core" takes words of 3+ symbols and drops the first and last symbol, on both sides, because the
Voynich's first and last glyph adapt to the neighboring words (junction; one glyph adapts at each end).
Voynich variants: raw (all words, full); midline (drop each line's first and last word, where the positional forms live: line-final
m for r, the sh lead-in, the line-start rise; full); core (midline words, core mode). Cells: ZL and IT2a, A and B.
References: each Bible language's first HALF words. Languages: every Bible text with >= 2 x HALF words whose letters are >= 95% in an
alphabet (Latin, Greek, Cyrillic, Armenian, Georgian, Hebrew, Arabic, Syriac, Coptic); tokenized duplicates, English-WEB and
K'iche'-NT-SIL left out.
Rule, fixed before running. Control per mode: each language's next HALF words under a random homophonic key onto Voynich glyph
units, split by Sukhotin on the coded text, ranks its own language first in >= 70% of languages and in the top 3 in >= 90%.
Calibration per mode: own-language JSD q95 and max, median margin to second when first. Per layout (A, B) and variant (midline, core):
"match L" if ZL and IT2a both rank L first with JSD <= q95 and margin >= the median margin; "no language matches" if both best JSDs
exceed the mode's max own-language JSD; otherwise undecided. raw is reported only.
Usage: t392_cv_language.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import homophonic, sukhotin  # noqa: E402

TOP, HALF, SEED = 200, 40000, 392
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
ALPHA = ("LATIN", "GREEK", "CYRILLIC", "ARMENIAN", "GEORGIAN", "HEBREW", "ARABIC", "SYRIAC", "COPTIC")
SKIP = {"English-WEB", "K'iche'-NT-SIL"}
VARIANTS = {"raw": "full", "midline": "full", "core": "core"}


def norm(w):
    return tuple(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c).startswith("L"))


def alphabetic(ws):
    c = collections.Counter(s for w in ws[:5000] for s in w); n = sum(c.values())
    return n and sum(v for s, v in c.items() if unicodedata.name(s, "").startswith(ALPHA)) / n >= .95


def tmpl(w, V, mode):
    t = "".join("V" if s in V else "C" for s in w); return t if mode == "full" else t[1:-1]


def profile(words, mode, V=None):
    V = V or sukhotin(words); c = collections.Counter(w for w in words if mode == "full" or len(w) >= 3)
    top = c.most_common(TOP); n = sum(v for _, v in top); p = collections.Counter()
    for w, v in top: p[tmpl(w, V, mode)] += v / n
    return p, V, top


def jsd(p, q):
    out = 0.
    for k in sorted(set(p) | set(q), key=repr):
        a, b = p.get(k, 0.), q.get(k, 0.); m = (a + b) / 2
        if a: out += a / 2 * math.log2(a / m)
        if b: out += b / 2 * math.log2(b / m)
    return out


def rank(p, refs):
    return sorted((jsd(p, q[0]), lg) for lg, q in refs.items())


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    langs = {}
    for f in sorted(bib.glob("*.xml")):
        if f.stem.endswith("-tok") or f.stem in SKIP: continue
        ws = [w for w in (norm(x) for x in bible_u(bib, f.stem)) if w]
        if len(ws) >= 2 * HALF and alphabetic(ws): langs[f.stem] = ws
    refs = {m: {lg: profile(ws[:HALF], m) for lg, ws in langs.items()} for m in ("full", "core")}
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB":
            vy[(k, lg, "raw")] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
            vy[(k, lg, "midline")] = vy[(k, lg, "core")] = [tuple(w) for l in L if l[0] == lg for w in l[2][1:-1]]
    units = [g for g, _ in collections.Counter(g for ws in vy.values() for w in ws for g in w).most_common(28)]
    cal, ctl, ok = {}, {m: {} for m in refs}, True
    for lg, ws in langs.items():
        coded = homophonic(ws[HALF:2 * HALF], units, rnd); V = sukhotin(coded)
        for m in refs:
            d = rank(profile(coded, m, V)[0], refs[m]); r = [l for _, l in d].index(lg) + 1
            ctl[m][lg] = dict(rank=r, own=d[r - 1][0], margin=d[1][0] - d[0][0] if r == 1 else 0., best=d[0][1])
    md = ["## T392: languages whose commonest words share the Voynich's vowel/consonant patterns\n",
          f"{len(langs)} alphabetic Bible languages (>= {2 * HALF:,} words). Profile: top {TOP} word types as CV templates, token-weighted; "
          "JSD in bits. core = words of 3+ symbols with the first and last symbol dropped, on both sides.\n",
          "### Control: each language's held-out half under a random homophonic key onto Voynich glyph units\n",
          "| Mode | Own first | Own top 3 | Own JSD median | q95 | max | Median margin | Control |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for m, c in ctl.items():
        f1 = sum(x["rank"] == 1 for x in c.values()) / len(c); f3 = sum(x["rank"] <= 3 for x in c.values()) / len(c)
        owns = sorted(x["own"] for x in c.values()); q95 = owns[min(len(owns) - 1, int(.95 * len(owns)))]
        mm = statistics.median(x["margin"] for x in c.values() if x["rank"] == 1); good = f1 >= .7 and f3 >= .9; ok &= good
        cal[m] = (q95, owns[-1], mm, good)
        md.append(f"| {m} | {f1:.0%} | {f3:.0%} | {statistics.median(owns):.3f} | {q95:.3f} | {owns[-1]:.3f} | {mm:.3f} | {'pass' if good else 'FAIL'} |")
    md += ["\nControl misses (own language not first):\n", "| Mode | Language | Own rank | Best match |", "|---|---|---:|---|"]
    md += [f"| {m} | {lg} | {x['rank']} | {x['best']} |" for m, c in ctl.items() for lg, x in sorted(c.items()) if x["rank"] > 1]
    md += ["\n### Voynich\n", "| Cell | Variant | Vowel-like | 1st | JSD | 2nd | JSD | 3rd | JSD | 4th | JSD | 5th | JSD |",
           "|---|---|---|---|---:|---|---:|---|---:|---|---:|---|---:|"]
    best = {}
    for (k, lg, var), ws in vy.items():
        p, V, top = profile(ws, VARIANTS[var]); d = rank(p, refs[VARIANTS[var]]); best[(k, lg, var)] = d
        md.append(f"| {k} {lg} | {var} | {' '.join(sorted(V))} | " + " | ".join(f"{l} | {x:.3f}" for x, l in d[:5]) + " |")
    verdicts = {}
    for lg in "AB":
        for var in ("midline", "core"):
            q95, omax, mm, good = cal[VARIANTS[var]]; z, i = best[("ZL", lg, var)], best[("IT", lg, var)]
            if not good: v = "control-failed"
            elif z[0][1] == i[0][1] and all(d[0][0] <= q95 and d[1][0] - d[0][0] >= mm for d in (z, i)): v = f"match {z[0][1]}"
            elif all(d[0][0] > omax for d in (z, i)): v = "no language matches"
            else: v = "undecided"
            verdicts[(lg, var)] = v
    md += ["\n### Commonest words beside the best language's (ZL, midline)\n"]
    for lg in "AB":
        p, V, top = profile(vy[("ZL", lg, "midline")], "full"); bl = best[("ZL", lg, "midline")][0][1]; _, LV, ltop = refs["full"][bl]
        md += [f"**{lg}** (best: {bl})\n", f"| Rank | Voynich | Template | {bl} | Template |", "|---:|---|---|---|---|"]
        md += [f"| {r + 1} | {''.join(w)} | {tmpl(w, V, 'full')} | {''.join(lw)} | {tmpl(lw, LV, 'full')} |"
               for r, ((w, _), (lw, _)) in enumerate(zip(top[:20], ltop[:20]))]
        md.append("")
    md.append("Verdict: " + "; ".join(f"{lg} {var}: {v}" for (lg, var), v in verdicts.items()) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
