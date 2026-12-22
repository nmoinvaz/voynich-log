"""T777 premise check, written apart from t777_junction.py. It keeps no first-line ending.

Usage: t777_premise.py REPO BIBLES SCRIPTS DL
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

repo, bib, scripts, dl = sys.argv[1:5]
sys.argv = [sys.argv[0], repo, bib, dl]
sys.path.insert(0, scripts)
import t762_rerun as W  # noqa: E402
sys.argv = [sys.argv[0], repo, bib, scripts, dl]
import t760_heads as H  # noqa: E402
from t418a_recto_head import paragraphs  # noqa: E402

for name in ("ZL3b", "IT2a"):
    path = Path(repo) / f"voynich_20261028/data/{name}-n.txt"
    rows, written = H.marked(path), W.loader("written")(path)
    assert [(r[0], r[1]) for r in rows] == [(x[0], x[1]) for x in written]
    first, later, drop = [], [], Counter()
    for para in paragraphs(rows):
        if not rows[para[0]][4]:
            drop["unmarked lines"] += len(para)
            continue
        for k, i in enumerate(para):
            lang, page, ws, gaps = written[i][:4]
            for j in range(len(ws) - 1):
                a, b = ws[j], ws[j + 1]
                if gaps[j + 1]:
                    drop["gap"] += 1
                elif len(a) < 2:
                    drop["one glyph"] += 1
                elif "?" in a or b[0] == "?":
                    drop["unreadable"] += 1
                elif k:
                    later.append((lang, page, tuple(a[:-1]), a[-1], b[0]))
                else:
                    first.append((lang, page, tuple(a[:-1]), b[0]))
    print(f"\n{name}: first-line pairs {len(first)}, later {len(later)}, dropped {dict(drop)}")
    for need in (1, 5):
        O = Counter(); F = Counter(); B = Counter(); L = Counter(); used = 0; var = defaultdict(float); lit_v = 0.0; rowsF = []
        S1, SL = Counter(), Counter()
        for lang in "AB":
            lat = [u for u in later if u[0] == lang]
            be, b_n, es, e_n, s_n = defaultdict(Counter), Counter(), defaultdict(Counter), Counter(), Counter()
            for _, _, b, e, s in lat:
                be[b][e] += 1; b_n[b] += 1; es[e][s] += 1; e_n[e] += 1; s_n[s] += 1
            N = sum(s_n.values())
            J = {e: {s: (es[e][s] + s_n[s] / N) / (e_n[e] + 1) for s in s_n} for e in e_n}
            toks = [(b, s) for l, _, b, s in first if l == lang and b_n[b] >= need and s in s_n]
            used += len(toks)
            P = {b: {e: c / b_n[b] for e, c in be[b].items()} for b, _ in toks}
            obs = Counter(s for _, s in toks)
            S1 += obs; SL += s_n
            w = {s: 1.0 for s in s_n}
            for _ in range(100):
                Z = {e: sum(J[e][s] * w[s] for s in s_n) for e in e_n}
                model = Counter()
                for b, n in Counter(b for b, _ in toks).items():
                    for e, p in P[b].items():
                        for s in s_n:
                            model[s] += n * p * J[e][s] * w[s] / Z[e]
                w = {s: w[s] * obs[s] / model[s] if model[s] else 0 for s in s_n}
            Z = {e: sum(J[e][s] * w[s] for s in s_n) for e in e_n}
            for b, s in toks:
                pb = {e: p * J[e][s] for e, p in P[b].items()}; t = sum(pb.values())
                pb = {e: v / t for e, v in pb.items()}
                pf = {e: v / Z[e] for e, v in pb.items()}; t = sum(pf.values())
                pf = {e: v / t for e, v in pf.items()}
                rowsF.append((P[b], pb, pf))
                for e in pb:
                    B[e] += pb[e]; F[e] += pf[e]; L[e] += P[b][e]
        D = {e: B[e] - F[e] for e in B}
        dd = sum(v * v for v in D.values())
        vF = sum(sum(p * D[e] ** 2 for e, p in pf.items()) - sum(p * D[e] for e, p in pf.items()) ** 2 for _, _, pf in rowsF)
        vB = sum(sum(p * D[e] ** 2 for e, p in pb.items()) - sum(p * D[e] for e, p in pb.items()) ** 2 for _, pb, _ in rowsF)
        # the filed statistic (forward = P(ending | rest)) when the truth is forward only and the word link stays
        num = sum((F[e] - L[e]) * (B[e] - L[e]) for e in B); den = sum((B[e] - L[e]) ** 2 for e in B)
        print(f" body seen >= {need}: first-line pairs used {used}; SE of s {vF**.5/dd:.3f} (forward) {vB**.5/dd:.3f} (both); "
              f"filed statistic reads {num/den:.2f} under forward only; predicted shift norm {dd**.5:.1f}")
        top = sorted(D, key=lambda e: -abs(D[e]))[:5]
        print("  largest predicted shifts, share points:", {e: round(100 * D[e] / used, 2) for e in top})
        if need == 1:
            tot1, totL = sum(S1.values()), sum(SL.values())
            top = sorted(SL, key=lambda s: -abs(S1[s] / tot1 - SL[s] / totL))[:6]
            print("  next first glyph, share first vs later:", {s: (round(100 * S1[s] / tot1, 1), round(100 * SL[s] / totL, 1)) for s in top})
