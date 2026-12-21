"""T421d2 (post hoc control fix, written after T421d's control failed and after its Voynich numbers were seen): T421d with the
bar set per nearest unit instead of pooled over all 20 units.
Scribe's process and features as T421d. T421d pooled its letter baseline over all units; their log-likelihood scales differ with
how narrow each unit's contexts are, so the pooled bars overlapped. Here every bar is taken at the glyph's nearest unit c*.
Controls, per glyph and transcription at the glyph's own count n (200 draws each):
 - slips of c* (positive): n random tokens of c* relabeled and removed from its model; c* must be named in >= 80% of draws; their
   LL under c* gives the slip bar (5th percentile).
 - other letters at c* (negative): n random tokens of one real unit d != c* (chosen uniformly), as written, scored under c*; at
   least 90% of draws must fall under the slip bar.
Rule (unchanged in spirit, bars moved): "slip of c*" if c* wins with support >= .80 and LL_c* >= the slip bar; "not a slip of its
nearest unit" if LL_c* < the slip bar; else undecided. Verdict per glyph: the same reading in ZL and IT2a, else undecided; glyphs
with n >= 10 in one transcription only are read from it. A cell whose controls fail is not scored.
Caveat: a planted slip is a random sample of c*'s places. Real slips crowded into c*'s rarest places would also score low.
Usage: t421d2_rare_contexts_bar.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import t421a_g_as_m as A  # noqa: E402
import t421d_rare_contexts as D  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

SEED, NDRAW, K = 42142, 200, D.K

if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T421d2 (post hoc control fix): rare glyphs against slips of their nearest unit\n",
          f"Features and models as T421d. Bars per nearest unit c*: slip bar = 5th percentile of LL_c* over {NDRAW} planted slips of c*; negative = real other units scored under c*.\n",
          "| Transcription | Glyph | n | c* (support) | Slips of c*: named (LL mean, 5th pct) | Other units under c*: share under the slip bar (closest unit) | Pass | LL_c*(glyph) | Reading |",
          "|---|---|---:|---|---|---|---|---:|---|"]
    reads = {}
    for k, f in D.FILES.items():
        T = D.tokens(lines(repo / f)); units = collections.Counter(t["final"] for t in T)
        cands = [u for u, v in units.most_common() if v >= 200 and u not in D.RARE][:20]
        M = {K: A.Models(T, cands)}; C = {K: cands}; ref = {K: collections.defaultdict(list)}
        for t in T:
            if t["final"] in cands: ref[K][t["final"]].append(t)
        for u in D.RARE:
            G = [(K, t) for t in T if t["final"] == u]; n = len(G)
            if n < D.MINN: continue
            sc = A.score(G, M, cands); w = A.winner(sc); sup = A.boot(G, M, cands, r)[w] / A.NBOOT; need = {K: n}
            rec, sl = 0, []
            for _ in range(NDRAW):
                s = A.plant(None, M, C, need, lambda lg: ref[K][w], r); rec += A.winner(s) == w; sl.append(s[w])
            bar = A.pct(sl, .05); neg, near = [], collections.defaultdict(list)
            for _ in range(NDRAW):
                d = r.choice([c for c in cands if c != w]); S = [(K, t) for t in r.sample(ref[K][d], n)]; v = A.score(S, M, [w])[w]; neg.append(v < bar); near[d].append(v)
            close = max(near, key=lambda d: statistics.mean(near[d]))
            ok = rec / NDRAW >= .8 and sum(neg) / NDRAW >= .9
            rd = "slip of " + w if sup >= .8 and sc[w] >= bar else "not a slip of its nearest unit" if sc[w] < bar else "undecided"
            reads[(k, u)] = rd if ok else "control-failed"
            md.append(f"| {k} | `{u}` | {n} | `{w}` ({sup:.2f}) | {rec / NDRAW:.2f} ({statistics.mean(sl):.2f}, {bar:.2f}) | {sum(neg) / NDRAW:.2f} (`{close}` {statistics.mean(near[close]):.2f}) | "
                      f"{'pass' if ok else 'FAIL'} | {sc[w]:.2f} | {rd if ok else 'not scored'} |")
            print(k, u, w, rd, ok, file=sys.stderr, flush=True)
    out = []
    for u in D.RARE:
        a, b = reads.get(("ZL", u)), reads.get(("IT", u))
        if a and b: out.append(f"`{u}`: {a if a == b else 'undecided'} (ZL {a}, IT2a {b})")
        elif a or b: out.append(f"`{u}`: {a or b} ({'ZL' if a else 'IT2a'} only)")
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
