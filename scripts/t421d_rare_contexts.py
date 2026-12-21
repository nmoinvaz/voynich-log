"""T421d: are the rare glyphs slips of a common glyph? T419a's question, asked of the glyph's neighbors instead of whole words.
Scribe's process tested: (slip) the scribe meant a common glyph c and the pen made an odd shape, or the transcriber read an odd
shape. A slip sits where c sits: after the same glyphs, before the same glyphs, in the same place in the line. (own sign) a sign
with places of its own, which fits even its nearest common glyph's places no better than one real letter fits another's.
Why not T419a's test: there a real glyph's best substitute already made an ordinary word 56-60% of the time, so slips and letters
overlapped. Here the score is the glyph's own neighbors, which the dense one-edit word pairs do not touch.
Falsified (slip of c) if: the glyph's neighbors fit c's no better than a real letter's neighbors fit another letter's.
Units: paragraph words (t328 lines), vx glyph units, A and B pooled (rare glyphs are too few to split; A/B counts descriptive).
Features per glyph token: the unit before it in the word (`^` at the start), the unit after it (`$` at the end), the word's place
in the line (first, middle, last). Candidates: the 20 commonest units with >= 200 tokens, not rare. Model per candidate: naive
Bayes over its tokens, add-0.5 (T421a's Models). LL_c = mean log-likelihood of the glyph's tokens under c; c* = argmax; support
= share of 1000 page bootstraps won by c*.
Controls, per glyph and transcription at the glyph's own count n (200 draws):
 - planted slip (positive): n random tokens of one candidate (chosen uniformly) relabeled and removed from its model; the true
   source must win in >= 80% of draws. Its LL under the source gives the slip distribution.
 - letter baseline (negative): n random tokens of one real candidate as written, scored against the other candidates; its best LL
   is what a real letter scores against another letter.
 Controls pass if the slip source is named in >= 80% and the slips' 5th percentile LL exceeds the letter baseline's 95th.
Rule, fixed before running, per glyph with n >= 10: "slip of c*" if c* wins with support >= .80 and LL_c* >= the 5th percentile
of slips planted from c* itself (200 draws); "own sign" if LL_c* <= the letter baseline's 95th percentile; else "between".
Verdict per glyph: the same reading in ZL and IT2a, else undecided; glyphs with n >= 10 in one transcription only are read from it.
Usage: t421d_rare_contexts.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import t421a_g_as_m as A  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
RARE = ("g", "x", "b", "j", "u", "z", "v", "c", "h")
SEED, NDRAW, MINN = 4214, 200, 10
A.FEATS = ("prev", "next", "place")
K = "AB"


def tokens(L):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for k, w in enumerate(ws):
            w = tuple(w); place = "first" if k == 0 else "last" if k == len(ws) - 1 else "mid"
            for i, u in enumerate(w):
                out.append(dict(lg=K, layout=lg, pg=pg, final=u, f=dict(pen="#", prev=w[i - 1] if i else "^", next=w[i + 1] if i + 1 < len(w) else "$", place=place)))
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T421d: are the rare glyphs slips of a common glyph, judged by their neighbors?\n",
          "Features: unit before, unit after, word's place in the line; naive Bayes per common unit (20 commonest with >= 200 tokens). "
          f"LL = mean log-likelihood of the glyph's tokens; {NDRAW} draws per control at the glyph's own count; support from 1000 page bootstraps.\n",
          "### Controls", "", "| Transcription | Glyph | n | Slip source named | Slip LL mean (5th pct) | Letter best-other LL mean (95th pct) | Pass |", "|---|---|---:|---:|---:|---:|---|"]
    vrows, reads, okall = [], {}, {}
    for k, f in FILES.items():
        T = tokens(lines(repo / f)); units = collections.Counter(t["final"] for t in T)
        cands = [u for u, v in units.most_common() if v >= 200 and u not in RARE][:20]
        M = {K: A.Models(T, cands)}; C = {K: cands}; ref = {K: collections.defaultdict(list)}
        for t in T:
            if t["final"] in cands: ref[K][t["final"]].append(t)
        for u in RARE:
            G = [(K, t) for t in T if t["final"] == u]; n = len(G)
            if n < MINN: continue
            need = {K: n}; rec, sl, le = 0, [], []
            for _ in range(NDRAW):
                c = r.choice(cands); sc = A.plant(None, M, C, need, lambda lg: ref[K][c], r); rec += A.winner(sc) == c; sl.append(sc[c])
                c = r.choice(cands); S = [(K, t) for t in r.sample(ref[K][c], n)]; le.append(max(A.score(S, M, [x for x in cands if x != c]).values()))
            s5, l95 = A.pct(sl, .05), A.pct(le, .95); ok = rec / NDRAW >= .8 and s5 > l95; okall[(k, u)] = ok
            md.append(f"| {k} | `{u}` | {n} | {rec / NDRAW:.2f} | {statistics.mean(sl):.2f} ({s5:.2f}) | {statistics.mean(le):.2f} ({l95:.2f}) | {'pass' if ok else 'FAIL'} |")
            sc = A.score(G, M, cands); w = A.winner(sc); sup = A.boot(G, M, cands, r)[w] / A.NBOOT
            own = [A.plant(None, M, C, need, lambda lg: ref[K][w], r)[w] for _ in range(NDRAW)]; bar = A.pct(own, .05)
            rd = "slip of " + w if sup >= .8 and sc[w] >= bar else "own sign" if sc[w] <= l95 else "between"
            reads[(k, u)] = rd if ok else "control-failed"
            top = sorted(sc.items(), key=lambda kv: -kv[1])[:3]
            ab = collections.Counter(t["layout"] for _, t in G)
            ctx = lambda key: ", ".join(f"`{x}` {v / n:.2f}" for x, v in collections.Counter(t["f"][key] for _, t in G).most_common(3))
            vrows.append(f"| {k} | `{u}` | {n} (A {ab['A']}, B {ab['B']}) | " + ", ".join(f"`{x}` {v:.2f}" for x, v in top) + f" | {sup:.2f} | {bar:.2f} | {l95:.2f} | {ctx('prev')} | {ctx('next')} | {rd if ok else 'not scored'} |")
            print(k, u, rd, ok, file=sys.stderr, flush=True)
    md += ["", "### Voynich", "", "| Transcription | Glyph | Tokens | Best units (LL) | Support | Slip-of-c* bar (5th pct) | Letter 95th pct | Before (top 3) | After (top 3) | Reading |",
           "|---|---|---|---|---:|---:|---:|---|---|---|"] + vrows
    out = []
    for u in RARE:
        a, b = reads.get(("ZL", u)), reads.get(("IT", u))
        if a and b: out.append(f"`{u}`: {a if a == b else 'undecided'} (ZL {a}, IT2a {b})")
        elif a or b: out.append(f"`{u}`: {a or b} ({'ZL' if a else 'IT2a'} only)")
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
