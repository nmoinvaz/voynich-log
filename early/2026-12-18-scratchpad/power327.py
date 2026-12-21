import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import t327_oddity_screen2 as S
T = S.T
T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
for lang in "AB":
    feats, pr = S.pairings(T.build(rows, lang, hdr)); F, L = feats["F"], feats["L"]
    n = len(pr["line end -> next line start"]); mid = [q for q in pr["word i -> word i+1"] if q[2][2] in ("mid", "last")]
    zs = []
    for seed in range(5):
        r = random.Random(seed); sub = r.sample(mid, n); A = [a for a, _, _ in sub]; B = [b for _, b, _ in sub]
        g = collections.defaultdict(list)
        for i, (_, _, s) in enumerate(sub): g[s[0]].append(i)
        c = lambda bb: T.mi(collections.Counter(zip([L[a] for a in A], [F[b] for b in bb])))
        o = c(B); nul = []
        for _ in range(200):
            nb = B[:]
            for idx in g.values():
                v = [B[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            nul.append(c(nb))
        zs.append((o - statistics.mean(nul)) / statistics.pstdev(nul))
    print(lang, "line breaks", n, "in-line junction subsampled to that many pairs, MI z:", " ".join(f"{z:.1f}" for z in zs))
