"""T421b: is ZL's `b` (always word-final, always after an e-run) a form of another closer written after e strokes, and is there
power to tell?
Scribe's process tested: after a run of e strokes the scribe closes the word; `b` would be the shape his closing stroke takes there,
standing for a closer he writes elsewhere (IT2a, which has no `b`, reads `n` at 5 of 9 aligned spots; T419a's best one-glyph
substitute is `y`). If so, `b` words look like that closer's words in everything but the strokes before the closer.
Falsified if: another closer's words fit `b`'s words better than the named closer's, with page-bootstrap support.
Units: ZL paragraph words (any position) ending in each final glyph. Candidates: final glyph units with >= 200 tokens. Features: the
word's first glyph (`#` for one-glyph words), length in glyph units (1..6+), place in the line (first, middle, last word), the line's
word count (<= 5, 6-7, 8-9, 10+). The glyph before the closer is left out, since `b` follows `e` by definition. Model and score as
T421a (naive Bayes, add-0.5; LL = mean log-likelihood of `b`'s words; winner = argmax; support = share of 1000 page bootstraps).
Pooled A+B (A has 13 of the 15 tokens), each token scored against its own layout's models.
Power control, at `b`'s own count (200 draws): n random words ending in `n`, in `y`, or in one other candidate chosen uniformly,
removed from their model and scored; each must be named by its true source in >= 80% of draws. Also descriptive: the same
recovery at n = 30, 60, 120 (how many tokens the test would need).
Rule, fixed before running: if any of the three plants falls under 80% at `b`'s own count, the cell is control-failed (too few
tokens) and the Voynich is not scored. Else: "form of X" if X wins with support >= .80; else undecided. IT2a has no `b`.
Descriptive: which closers follow an e-run in ZL and IT2a, and how often.
Usage: t421b_b_after_e.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import t421a_g_as_m as A  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
SEED, NDRAW, MINX, NS = 4212, 200, 200, (30, 60, 120)
A.FEATS = ("first", "len", "line", "crowd")


def words(L):
    out, per = [], collections.defaultdict(int)
    for lg, pg, ws, gaps, st, en in L:
        j = per[pg]; per[pg] += 1
        for k, w in enumerate(ws):
            w = tuple(w)
            f = dict(pen="#", first=w[0] if len(w) > 1 else "#", len=str(min(len(w), 6)),
                     line="first" if k == 0 else "last" if k == len(ws) - 1 else "mid", crowd=A.crowd(len(ws)))
            out.append(dict(lg=lg, pg=pg, j=j, k=k, final=w[-1], f=f, w=w))
    return out


def recover(M, C, ref, need, x, r, layouts):
    common = sorted(set.intersection(*[set(C[lg]) for lg in layouts]))
    return A.winner(A.plant(None, M, C, need, lambda lg: ref[lg][x], r)) == x if x in common else False


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    T = words(LS["ZL"]); layouts = ("A", "B")
    by = collections.defaultdict(collections.Counter)
    for t in T: by[t["lg"]][t["final"]] += 1
    C = {lg: [x for x, v in by[lg].items() if v >= MINX and x != "b"] for lg in layouts}
    M = {lg: A.Models([t for t in T if t["lg"] == lg], C[lg]) for lg in layouts}
    common = sorted(set.intersection(*[set(C[lg]) for lg in layouts]))
    ref = {lg: collections.defaultdict(list) for lg in layouts}
    for t in T:
        if t["final"] in C[t["lg"]]: ref[t["lg"]][t["final"]].append(t)
    Bt = [(t["lg"], t) for t in T if t["final"] == "b"]; need = collections.Counter(lg for lg, _ in Bt); nb = len(Bt)
    md = ["## T421b: is ZL's `b` a closer written after e strokes, and is there power to tell?\n",
          f"ZL paragraph words, any position. Features: first glyph, length, place in the line, line word count (the glyph before the closer left out). "
          f"Candidates: final glyphs with >= {MINX} tokens ({', '.join(f'`{c}`' for c in common)}). `b` tokens: {nb} (A {need['A']}, B {need['B']}). {NDRAW} draws per plant.\n",
          "### Power control: share of draws in which a planted sample is named by its true source", "", "| Plant | n = " + " | n = ".join(str(n) for n in (nb,) + NS) + " |",
          "|---|" + "---:|" * (1 + len(NS))]
    ok = True
    for name in ("n", "y", "other"):
        row = []
        for n in (nb,) + NS:
            nd = {lg: max(1, round(n * need[lg] / nb)) for lg in layouts}; hit = 0
            for _ in range(NDRAW if n == nb else NDRAW // 2):
                x = name if name != "other" else r.choice([c for c in common if c not in ("n", "y")])
                hit += recover(M, C, ref, nd, x, r, layouts)
            rate = hit / (NDRAW if n == nb else NDRAW // 2); row.append(f"{rate:.2f}")
            if n == nb: ok &= rate >= .8
        md.append(f"| `{name}` | " + " | ".join(row) + " |")
        print(name, row, file=sys.stderr, flush=True)
    md.append(f"\nControls at `b`'s own count: {'pass' if ok else 'FAIL (too few tokens)'}.\n")
    sc = A.score(Bt, M, common); w = A.winner(sc); top = sorted(sc.items(), key=lambda kv: -kv[1])[:4]
    if ok:
        sup = A.boot(Bt, M, common, r)[w] / A.NBOOT
        md.append(f"Voynich: best candidates " + ", ".join(f"`{x}` {v:.2f}" for x, v in top) + f"; winner `{w}` (support {sup:.2f}).")
        verdict = f"form of {w}" if sup >= .8 else "undecided"
    else:
        md.append("Voynich not scored (exploratory only): best candidates " + ", ".join(f"`{x}` {v:.2f}" for x, v in top) + ".")
        verdict = "control-failed (too few tokens)"
    md += ["", "### Descriptive: what closes a word after an e-run (word-final glyph right after the last e)", "", "| Transcription | Words with e right before the last glyph | Last glyph (share) |", "|---|---:|---|"]
    for k, L in LS.items():
        c = collections.Counter(tuple(w)[-1] for l in L for w in l[2] if len(w) >= 2 and w[-2] == "e"); n = sum(c.values())
        md.append(f"| {k} | {n} | " + ", ".join(f"`{x}` {v / n:.3f} ({v})" for x, v in c.most_common(9)) + " |")
    md += ["", "ZL `b` words: " + ", ".join(sorted("".join(t["w"]) for _, t in Bt)) + ".", f"\nVerdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
