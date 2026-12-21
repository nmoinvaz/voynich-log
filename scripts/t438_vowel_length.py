"""T438: are the e and i runs long and short vowels (one stroke short, two strokes long)?
Scribe's process tested: the scribe writes a long vowel by doubling its sign, as Roman inscriptions did ca. 134-78 BC (paastores)
and Czech scribes sometimes did before Hus's reform of ca. 1406 (when they marked length at all). A word's vowels have fixed
lengths, so the rest of the word should fix the number of strokes. T412b (F444) found the Voynich e and i run lengths mostly free
of the word (frame share R .09-.17), but its controls were doubled consonants (Latin, Italian, German), not vowel length.
Controls here: vowel length written by doubling, in Bible words poured into the Voynich's ZL lines as in T412b. Finnish and
Estonian double long vowels natively; Czech, Slovak and Hungarian mark them with an accent, rewritten as a doubled letter
(a-acute -> aa, u-ring -> uu, o-double-acute -> oo, ...). Then letters as in T412b (accents dropped). R, runs and null as in T412b.
Rule, fixed before running. Every vowel (a e i o u y) with >= 400 runs of length 2+ in each control is a cell. If every cell has
R >= .5, consistent length marking fixes the count by word, and a Voynich glyph whose R (both transcriptions) is below the lowest
cell is "not consistently marked length". If any cell has R < .5, vowel length was not covered by T412b: "undecided".
Exploratory (sloppy scribes): (a) pre-Hus style, each long vowel written double with probability q, otherwise single (q = 1, .5,
.25): R and the doubled share, on Czech and Hungarian; (b) T412b's redraw: a share f of runs given a length drawn at random from
the letter's own distribution (f = .5, .75, .9), on each control's most-doubled vowel; (c) runs of 3+ per control vs the Voynich.
Usage: t438_vowel_length.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t412b_run_lengths as B  # noqa: E402

SEED, VOW = 4380, "aeiouy"
ACC = {"Czech": dict(zip("áéíóúůý", "aeiouuy")), "Slovak": dict(zip("áéíóúý", "aeiouy")),
       "Hungarian": dict(zip("áéíóúőű", "aeiouöü"))}
NATIVE = {"Finnish": "Finnish", "Estonian": "Estonian-PART"}


def marked(w, lang, q, rnd):
    if lang in ACC:
        return "".join((ACC[lang][c] * (2 if rnd.random() < q else 1)) if c in ACC[lang] else c for c in w)
    return re.sub(r"([aeiouyäöüõ])\1", lambda m: m[1] * (2 if rnd.random() < q else 1), w)


def corpus(bib, lang, q, rnd):
    raw = B.bible_u(bib, NATIVE.get(lang, lang))
    return [w for w in (B.norm(marked(x, lang, q, rnd)) for x in raw) if w]


def cells(P):
    cnt = collections.Counter(m[1] for l in P for w in l[2] for m in re.finditer(r"(.)\1+", "".join(w)))
    return [(g, k) for g, k in cnt.most_common() if g in VOW and k >= B.MINRUN]


def long_share(T):
    c = collections.Counter(t[2] for t in T); n = sum(c.values()); return sum(v for k, v in c.items() if k >= 3) / n


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    LZ = B.lines(repo / B.FILES["ZL"]); LI = B.lines(repo / B.FILES["IT"])
    md = ["## T438: e and i runs as long and short vowels?\n",
          "Frame share R as in T412b (excess I(length; frame) / H(length), null = length shuffled within page). Bible words poured into the ZL lines.\n",
          "### Controls: vowel length written by doubling\n", "| Language | Vowel | Runs | Lengths 1/2/3/4+ | R (95%) |", "|---|---|---:|---|---|"]
    nat, top, P1 = {}, {}, {}
    for lang in ("Finnish", "Estonian", "Czech", "Slovak", "Hungarian"):
        P = B.pour(LZ, corpus(bib, lang, 1.0, random.Random(SEED))); P1[lang] = P; cs = cells(P)
        for g, k in cs:
            T = B.runs(P, g); R, lo, hi = B.share(T, rnd); nat[(lang, g)] = R
            md.append(f"| {lang} | {g} | {len(T):,} | {B.lengths(T)} | {R:.3f} ({lo:.3f} to {hi:.3f}) |")
        if cs: top[lang] = cs[0][0]
        print(lang, file=sys.stderr, flush=True)
    nmin = min(nat.values()); covered = nmin >= .5
    md.append(f"\nLowest vowel-length R {nmin:.3f} ({'every cell >= .5: length marking fixes the count by word' if covered else 'a cell is below .5: vowel length not covered'}).\n")
    md += ["### Voynich (recomputed as in T412b)\n", "| Text | Glyph | Runs | Lengths 1/2/3/4+ | R (95%) | Reading |", "|---|---|---:|---|---|---|"]
    res = {}
    for k, L in (("ZL", LZ), ("IT", LI)):
        for lg in "AB":
            for g in "ei":
                T = B.runs([l for l in L if l[0] == lg], g); R, lo, hi = B.share(T, rnd)
                res[(k, lg, g)] = R < nmin if covered else None
                md.append(f"| {k} {lg} | {g} | {len(T):,} | {B.lengths(T)} | {R:.3f} ({lo:.3f} to {hi:.3f}) | {'below every length control' if R < nmin else 'within the controls'} |")
    out = []
    for g in "ei":
        for lg in "AB":
            a, b = res[("ZL", lg, g)], res[("IT", lg, g)]
            out.append(f"{g} {lg}: " + ("undecided (length not covered)" if a is None else "not consistently marked length" if a and b else "consistent with length" if not a and not b else "undecided (transcriptions differ)"))
    md += ["", "Verdict: " + "; ".join(out) + ".", "", "### Exploratory (a): a scribe who doubles only some long vowels (pre-Hus style)\n",
           "| Language | Vowel | q (long vowels written double) | Doubled share | R |", "|---|---|---:|---:|---:|"]
    for lang in ("Czech", "Hungarian"):
        for q in (1.0, .5, .25):
            P = P1[lang] if q == 1 else B.pour(LZ, corpus(bib, lang, q, random.Random(SEED)))
            for g in ("e", "i", "a"):
                T = B.runs(P, g)
                if not T: continue
                c = collections.Counter(t[2] for t in T); md.append(f"| {lang} | {g} | {q:.2f} | {1 - c[1] / sum(c.values()):.3f} | {B.share(T, rnd, boot=False)[0]:.3f} |")
    md += ["", "### Exploratory (b): run lengths redrawn at random in a share f of runs\n", "| Language | Vowel | f = 0 | f = .5 | f = .75 | f = .9 |", "|---|---|---:|---:|---:|---:|"]
    for lang, g in top.items():
        md.append(f"| {lang} | {g} | {nat[(lang, g)]:.3f} | " + " | ".join(f"{B.share(B.runs(B.redraw(P1[lang], g, f, random.Random(SEED)), g), rnd, boot=False)[0]:.3f}" for f in (.5, .75, .9)) + " |")
    md += ["", "### Exploratory (c): runs of 3 or more\n", "| Text | Glyph | Share of runs with 3+ |", "|---|---|---:|"]
    md += [f"| {lang} | {g} | {long_share(B.runs(P1[lang], g)):.4f} |" for lang, g in top.items()]
    md += [f"| ZL {lg} | {g} | {long_share(B.runs([l for l in LZ if l[0] == lg], g)):.4f} |" for lg in "AB" for g in "ei"]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
