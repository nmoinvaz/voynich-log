"""T386 test 7 follow-up (exploratory, no decision rule): do herbal A and B differ in the adaptable end glyphs or in the word cores?
Token-mass overlap of herbal A vs herbal B with words cut four ways (whole, first glyph off, last glyph off, both off; words too short
to cut stay whole), as a share of the same-language ceiling (A half vs A half, B half vs B half, mean). Reference pairs: Latin Bible
part 1 vs part 2 (ceiling) and Latin vs Italian Bible (two related languages). N tokens per side, DRAWS page draws.
Usage: t386_ab_ends.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t386_common import bible_words, load  # noqa: E402
from t386_two_keys import N, sample  # noqa: E402

DRAWS, SEED = 10, 3861
CUTS = {"whole": (0, 0), "first glyph off": (1, 0), "last glyph off": (0, 1), "both off (core)": (1, 1)}


def cut(c, a, b):
    out = collections.Counter()
    for w, k in c.items(): out[("cut",) + w[a:len(w) - b] if len(w) > a + b else ("whole",) + w] += k
    return out


def ov(x, y):
    nx, ny = sum(x.values()), sum(y.values()); return sum(min(c / nx, y[w] / ny) for w, c in x.items() if w in y)


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src); pages = {"A": collections.defaultdict(list), "B": collections.defaultdict(list)}
    for l, s in zip(L, sec):
        if s == "H" and l[0] in pages: pages[l[0]][l[1]] += [tuple(w) for w in l[2]]
    res = collections.defaultdict(list)
    for _ in range(DRAWS):
        a, ua = sample(pages["A"], N, r); b, ub = sample(pages["B"], N, r); a2, _ = sample(pages["A"], N, r, ua); b2, _ = sample(pages["B"], N, r, ub)
        for name, (x, y) in CUTS.items():
            res[("AB", name)].append(ov(cut(a, x, y), cut(b, x, y)))
            res[("ceil", name)].append((ov(cut(a, x, y), cut(a2, x, y)) + ov(cut(b, x, y), cut(b2, x, y))) / 2)
    lat, ita = bible_words(bib, "Latin"), bible_words(bib, "Italian")
    for _ in range(DRAWS):
        i, j, k = (r.randrange(0, 50000) for _ in range(3))
        L1, L2, I2 = (collections.Counter(tuple(w) for w in t[s:s + N]) for t, s in ((lat, i), (lat, j), (ita, k)))
        for name, (x, y) in CUTS.items():
            res[("LI", name)].append(ov(cut(L1, x, y), cut(I2, x, y))); res[("LL", name)].append(ov(cut(L1, x, y), cut(L2, x, y)))
    m = lambda k: statistics.mean(res[k])
    md = [f"## T386 test 7 follow-up: do A and B differ at the word ends or in the cores? ({src}; exploratory)\n",
          f"Token-mass overlap, {N} tokens per side, {DRAWS} draws. Share = pair overlap / same-language ceiling.\n",
          "| Cut | Herbal A vs B | A/A and B/B ceiling | Share | Latin vs Italian | Latin vs Latin | Share |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name in CUTS:
        md.append(f"| {name} | {m(('AB', name)):.3f} | {m(('ceil', name)):.3f} | {m(('AB', name)) / m(('ceil', name)):.2f} | "
                  f"{m(('LI', name)):.3f} | {m(('LL', name)):.3f} | {m(('LI', name)) / m(('LL', name)):.2f} |")
    md += ["", "- Exploratory: no decision rule. If A and B were one language whose end glyphs follow different conventions, the share would "
           "climb toward 1 as the ends are cut, while two related languages (Latin, Italian) stay low.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
