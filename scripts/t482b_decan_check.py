"""T482b (exploratory, after seeing T482 scores): is the excess of size-10 groups specific to 10, or does it follow a decan/day-count
scheme (zodiac pages total 30, 15 or 29 labels; ring sizes in multiples of 5)? Same composition null as T482 (N and k kept per page),
zodiac pages only. Statistics: pages holding a size-10 group; groups of size 5, 10, 15, 20 or 30; groups of size 5, 15, 20 (10 left out).
Usage: t482b_decan_check.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t482_tetractys import parse, page_info, composition  # noqa: E402

dl, outp = Path(sys.argv[4]), Path(sys.argv[5]); rnd = random.Random(4821)
zl = dl / "ivtff/ZL3b-n.txt"; info = page_info(zl)
for name, f in (("ZL3b", zl), ("IT2a", dl / "ivtff/IT2a-n.txt")):
    P = parse(f, {p for p, v in info.items() if v["section"] == "Z"})
    S = [[len(g) for g in d] for d in P.values()]
    st = [lambda S: sum(10 in z for z in S), lambda S: sum(s in (5, 10, 15, 20, 30) for z in S for s in z),
          lambda S: sum(s in (5, 15, 20) for z in S for s in z)]
    obs = [f(S) for f in st]; hit = [0, 0, 0]; N = 10000
    for _ in range(N):
        R = [composition(sum(z), len(z), rnd) for z in S]
        for i, f in enumerate(st): hit[i] += f(R) >= obs[i]
    print(name, "zodiac pages", len(S), "groups", sum(map(len, S)))
    for i, n in enumerate(("pages with a size-10 group", "groups of size 5/10/15/20/30", "groups of size 5/15/20")):
        print(f"  {n}: observed {obs[i]}, p {(1 + hit[i]) / (1 + N):.4f}")
