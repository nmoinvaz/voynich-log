"""T411: convert the glyphs to sounds and see which language appears.
Two sound keys. (1) Shape reading: each glyph read as the Latin letter it resembles (the EVA letters as written; ch = c+h, cth =
c+t+h). (2) Frequency key per language: Sukhotin splits the Voynich glyphs and the language's letters into vowels and consonants; within
each class the k-th commonest glyph gets the k-th commonest letter (extra glyphs get the class's rarest letter).
Score: letter-trigram model per language (first 40,000 Bible words; add-0.5; word edges marked). Deficit D = per-letter log-likelihood
of held-out real text of that language (words 40,000-50,000) minus that of the converted Voynich text. Lower D reads more like the
language. Languages: alphabetic Bible translations with >= 50,000 words; shape reading only for Latin-script languages (>= 95% a-z).
Control: held-out text of 10 panel languages (every 8th), each enciphered with a random one-symbol-per-letter key and decoded by the
frequency key into every language; the true language must have the lowest D in >= 7 of 10. Bar = the median D of those true-language
decodes (how well a real cipher reads after this decoding).
Rule, fixed before running. Per key and layout (A, B): a language appears if the lowest-D language is the same in ZL and IT2a and its D
is <= the bar in both; else no language appears. Control-failed if the control fails. Top languages and a sample are descriptive.
Usage: t411_phonetic.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402

NTR, NHO, SEED = 40000, 10000, 411


class Model:
    def __init__(self, ws):
        self.tri, self.bi = collections.Counter(), collections.Counter(); al = set("#")
        for w in ws:
            s = ("#", "#") + tuple(w) + ("#",); al.update(w)
            for i in range(2, len(s)): self.tri[s[i - 2:i + 1]] += 1; self.bi[s[i - 2:i]] += 1
        self.A = len(al); self.cache = {}
        c = collections.Counter(x for w in ws for x in w); self.V = sukhotin(ws)
        self.vow = [x for x, _ in c.most_common() if x in self.V]; self.con = [x for x, _ in c.most_common() if x not in self.V]

    def lp(self, t):
        if t not in self.cache: self.cache[t] = math.log((self.tri[t] + .5) / (self.bi[t[:2]] + .5 * self.A))
        return self.cache[t]


def trigrams(ws):
    c = collections.Counter()
    for w in ws:
        s = ("#", "#") + tuple(w) + ("#",)
        for i in range(2, len(s)): c[s[i - 2:i + 1]] += 1
    return c


def score(tc, m, key=None):
    n = sum(tc.values()); f = (lambda t: t) if key is None else (lambda t: tuple(key.get(x, x) for x in t))
    return sum(c * m.lp(f(t)) for t, c in tc.items()) / n


def rank_key(ws, m):
    c = collections.Counter(x for w in ws for x in w); V = sukhotin(ws); key = {"#": "#"}
    for cls, letters in ((True, m.vow), (False, m.con)):
        units = [x for x, _ in c.most_common() if (x in V) == cls]
        for i, u in enumerate(units): key[u] = letters[min(i, len(letters) - 1)] if letters else u
    return key


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    models, real, latin = {}, {}, set()
    for p in sorted(bib.glob("*.xml")):
        if p.stem in SKIP: continue
        ws = [x for x in (norm(w) for w in bible_u(bib, p.stem)) if x]
        if len(ws) < NTR + NHO or not alphabetic(ws): continue
        m = Model(ws[:NTR]); models[p.stem] = m; ho = ws[NTR:NTR + NHO]; real[p.stem] = (ho, score(trigrams(ho), m))
        az = collections.Counter(x for w in ws[:5000] for x in w)
        if sum(v for x, v in az.items() if "a" <= x <= "z") / sum(az.values()) >= .95: latin.add(p.stem)
        print(p.stem, file=sys.stderr, flush=True)
    langs = sorted(models)
    def D(ws, lg, key): return real[lg][1] - score(trigrams(ws), models[lg], key)
    ctl, hits = [], 0
    for x in langs[::8][:10]:
        ho = real[x][0]; letters = sorted({c for w in ho for c in w}); sym = list(range(len(letters))); rnd.shuffle(sym)
        enc = [tuple(f"s{sym[letters.index(c)]}" for c in w) for w in ho]
        ds = {y: D(enc, y, rank_key(enc, models[y])) for y in langs}; best = min(ds, key=ds.get); hits += best == x
        ctl.append((x, ds[x], best, sorted(ds.values()).index(ds[x]) + 1))
    bar = statistics.median(d for _, d, _, _ in ctl); ok = hits >= 7
    md = ["## T411: glyphs read as sounds: which language appears?\n",
          "D = per-letter log-likelihood of real held-out text minus that of the converted Voynich (lower reads more like the language).\n",
          "### Control: real ciphers decoded by the frequency key\n", "| Language | D for its own language | Lowest-D language | Rank of the true one |", "|---|---:|---|---:|"]
    md += [f"| {x} | {d:.3f} | {b} | {k} |" for x, d, b, k in ctl]
    md += ["", f"True language first in {hits} of 10 ({'pass' if ok else 'FAIL'}). Bar = median true-language D = {bar:.3f}.\n",
           "### Voynich\n", "| Key | Transcription | Layout | Lowest D: top 5 languages | Bar |", "|---|---|---|---|---:|"]
    G = {}; best = {}
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB":
            ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]; G[(k, lg)] = ws
            shape = [tuple("".join(w)) for w in ws]
            for keyname, ds in (("frequency", {y: D(ws, y, rank_key(ws, models[y])) for y in langs}),
                                ("shape", {y: D(shape, y, None) for y in sorted(latin)})):
                top = sorted(ds, key=ds.get)[:5]; best[(keyname, k, lg)] = (top[0], ds[top[0]])
                md.append(f"| {keyname} | {k} | {lg} | " + ", ".join(f"{y} {ds[y]:.2f}" for y in top) + f" | {bar:.2f} |")
    md.append("")
    for keyname in ("frequency", "shape"):
        for lg in "AB":
            (y1, d1), (y2, d2) = best[(keyname, "ZL", lg)], best[(keyname, "IT", lg)]
            v = "control-failed" if not ok else f"{y1} appears" if y1 == y2 and d1 <= bar and d2 <= bar else "no language appears"
            md.append(f"- {keyname} key, {lg}: {v} (ZL {y1} {d1:.2f}, IT2a {y2} {d2:.2f}; bar {bar:.2f}).")
    y, _ = best[("frequency", "ZL", "B")]; key = rank_key(G[("ZL", "B")], models[y])
    sample = " ".join("".join(key.get(x, x) for x in w) for w in G[("ZL", "B")][:16])
    md += ["", f"Sample, ZL B read with {y}'s frequency key: `{sample}`",
           f"\nSample, ZL B read by shape: `{' '.join(''.join(w) for w in G[('ZL', 'B')][:16])}`"]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
