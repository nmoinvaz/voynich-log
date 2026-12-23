"""Recounts the hand-added numbers under c_codenames.md "Why the null control fails". No T385 script prints them.
Usage (from the worktree root): t1037_null_plant.py REPO BIBLES WORK DL"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_c_codenames as CC  # noqa: E402

if __name__ == "__main__":
    repo, T = Path(sys.argv[1]).resolve(), CC.T; T.mx.setup(str(repo), sys.argv[4])
    P = T.build(T.zl_lines(repo), "B", T.headers(repo)); Pn, m, _ = CC.plant_on(P, CC.RATE, 91)
    # plant_on's gap draw is its first and only use of the seed before the words, so it can be repeated here
    gaps = [(pi, li, k) for pi, p in enumerate(P) for li, l in enumerate(p["lines"]) for k in range(1, len(l))]
    before, planted = collections.Counter(), set()
    for pi, li, k in sorted(random.Random(91).sample(gaps, m)):
        planted.add((pi, li, k + before[pi, li])); before[pi, li] += 1
    rest = [[[w for k, w in enumerate(l) if (pi, li, k) not in planted] for li, l in enumerate(p["lines"])] for pi, p in enumerate(Pn)]
    assert rest == [[list(l) for l in p["lines"]] for p in P]
    ts = CC.tokshare_of(Pn); high = [x for x, l in CC.scored(Pn) if l == "high"]
    mine = [x[4] for x in high if (x[1], x[2], x[3]) in planted]; real = [x[4] for x in high if (x[1], x[2], x[3]) not in planted]
    print(f"planted {m}; high tokens {len(high)}; planted among high {len(mine)} ({100 * len(mine) / len(high):.0f}%); "
          f"X/df planted {CC.xdf(ts, mine):.2f}; X/df real high {CC.xdf(ts, real):.2f}")
