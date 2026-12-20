"""T340: a specificity control for the N1c null screen that has language underneath but Voynich-like glyphs: Pliny's Latin, each letter
replaced by one fixed glyph group (the Voynich's own pair-merge groups, matched to letters by frequency rank after a seeded shuffle of
ties), poured into the Voynich's lines. N1c's rule is applied unchanged.
Usage: t340_verbose_latin.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_n1c as N  # noqa: E402
from t350_chunk_premise import bpe, segment  # noqa: E402

T = N.T
OFFSETS, SEEDS = {"A": 80000, "B": 100000}, (1, 2)


def verbose(V, words, start, seed):
    """Letter -> glyph group; groups ranked by count and letters by count, each rank band of 3 shuffled so the match is not exact."""
    r = random.Random(seed); vw = [w for p in V for l in p["lines"] for w in l]; mg = bpe(vw, 100); segs = [segment(w, mg) for w in vw]
    gc = collections.Counter(c for s in segs for c in s); lc = collections.Counter(c for w in words for c in w)
    groups = [g for g, _ in gc.most_common()]; letters = [c for c, _ in lc.most_common()]
    for i in range(0, len(groups), 3): band = groups[i:i + 3]; r.shuffle(band); groups[i:i + 3] = band
    key = {c: groups[i] for i, c in enumerate(letters)}
    coded = [tuple(g for c in w for g in key[c]) for w in words]
    return T.latin(V, coded, start)


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rows = T.zl_lines(repo); hdr = T.headers(repo)
    pl = T.pliny(dl, range(20, 28)); md = ["## T340: N1c with a verbose-cipher Latin negative\n",
                                           "Pliny's Latin, each letter one fixed Voynich glyph group (100 pair merges learned on the layout), poured into the Voynich's lines. "
                                           "N1c flag: >= 10 mid-line tokens, Lambda_a >= 10 and all three sides > 0.\n",
                                           "| Layout | Text | Types >= 10 tokens | N1c flags | Flagged types |", "|---|---|---:|---:|---|"]
    res = {}
    for lg in "AB":
        V = T.build(rows, lg, hdr)
        for s in SEEDS:
            P = verbose(V, pl, OFFSETS[lg], s); F = N.flags(P, []); acc = N.lik3(P); fl = [t["w"] for t in F if t["n1c"]]; res[(lg, s)] = len(fl)
            md.append(f"| {lg} | verbose Latin, seed {s} | {sum(1 for a in acc.values() if a[0] >= N.NMIN)} | {len(fl)} | {', '.join(fl) or '-'} |")
    ok = {lg: all(res[(lg, s)] <= 1 for s in SEEDS) for lg in "AB"}
    md += ["", "- Rule, fixed before the run: the negative passes in a layout if every seed flags at most 1 type. Where it passes, N1c is re-read with "
           "this negative in place of Latin-in-layout (labeled: chosen after that control failed): B had positives 12/12 and T331 s9 0 flags, so B "
           "would read 'no post-hoc null word types above the detection limit'; A stays control-failed (positives 10/12).",
           f"- Negative: A {'pass' if ok['A'] else 'FAIL'}, B {'pass' if ok['B'] else 'FAIL'}. Verdict: "
           + ("B: no post-hoc null word types above the detection limit (control replaced post hoc); A: control-failed (power)" if ok["B"] else
              "control-failed: language under a verbose cipher also raises false flags") + "\n"]
    Path(sys.argv[5]).write_text("\n".join(md)); print("\n".join(md))
