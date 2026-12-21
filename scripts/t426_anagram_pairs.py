"""T426 (exploratory): can a cipher of fixed chess-like moves inside the word (e.g. a rook letter slides to the far end)
make the Voynich? Fixed moves rearrange letters deterministically, so each letter multiset yields one order and the text
has no anagram pairs (two word types with the same glyphs in different orders). Counts, in the first 15,000 tokens of each
text, the share of word types (2+ tokens, length 2+) with an anagram partner type (2+ tokens), and the tokens in such types.
Compares the Voynich (ZL, IT2a; A, B) with eight Bibles and with Latin whose words are sorted by a fixed letter rank.
Exploratory: no rule fixed in advance; no null for alphabet size and word length (Hebrew's short consonantal words also
pair often).
Usage: t426_anagram_pairs.py REPO BIBLES WORK DL OUTDIR"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as J  # noqa: E402
import t227_228 as B  # noqa: E402
import t231_naibbe_hybrid as N  # noqa: E402

N_TOK = 15000


def stats(ws):
    ws = ws[:N_TOK]; c = collections.Counter(ws); cls = collections.defaultdict(list)
    for w in c:
        if len(w) >= 2: cls[tuple(sorted(w))].append(w)
    types2 = [w for w in c if c[w] >= 2 and len(w) >= 2]
    part = [w for w in types2 if any(v != w and c[v] >= 2 for v in cls[tuple(sorted(w))])]
    return len(part) / len(types2), sum(c[w] for w in part) / sum(c[w] for w in c if len(w) >= 2)


if __name__ == "__main__":
    bib, od = Path(sys.argv[2]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True); rows = []
    for f, nm in (("voynich_20261028/data/ZL3b-n.txt", "ZL"), ("voynich_20261028/data/IT2a-n.txt", "IT2a")):
        by = collections.defaultdict(list)
        for lay, page, words, *_ in J.lines(f): by[lay] += [tuple(w) for w in words]
        rows += [(f"Voynich {nm} {lay}", *stats(by[lay])) for lay in "AB"]
    rnd = random.Random(1)
    for lg in ("Latin", "Italian", "German", "French", "Spanish", "Croatian", "Hebrew", "Greek"):
        ws = [tuple(N.clean(w)) for w in B.bible_u(bib, lg)]; ws = [w for w in ws if w][5000:]
        rows.append((f"{lg} Bible", *stats(ws)))
        if lg == "Latin":
            al = sorted({g for w in ws for g in w}); rnd.shuffle(al); rk = {g: i for i, g in enumerate(al)}
            rows.append(("Latin, every word sorted by a fixed rank", *stats([tuple(sorted(w, key=rk.get)) for w in ws])))
    md = ["## T426 (exploratory): anagram pairs, a test of fixed in-word moves\n", "| Text | Types (2+ tokens) with an anagram partner | Tokens in such types |", "|---|---:|---:|"]
    md += [f"| {r[0]} | {r[1]:.3f} | {r[2]:.3f} |" for r in rows]
    (od / "t426.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
