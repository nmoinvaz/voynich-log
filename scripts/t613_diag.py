"""T613 diagnosis of the failed planted control (no label values read). Usage: t613_diag.py REPO BIBLES WORK DL OUTDIR"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t599_name_syllables import load, pools, Pool  # noqa: E402
import t613_label_o as T  # noqa: E402

repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
vx.setup(repo, dl)
_, running, _ = load(repo / "voynich_20261028/data/ZL3b-n.txt")
pool = Pool(pools(running)[0]); n = 964
otoks = [w for w in pool.words if T.isO(w)]
tok_tab = T.table((w, pool.count[w[1:]] > 0) for w in otoks)
rate = sum(f for f, _ in tok_tab.values()) / sum(m for _, m in tok_tab.values())
r = random.Random(6139); fr = []
for _ in range(200):
    s = r.sample(pool.words, n); c = Counter(s)
    fr.append(sum(pool.count[w] - c[w] > 0 for w in s) / n)
res = {"o_word_remainder_found_rate": rate, "random_token_found_outside_sample": statistics.mean(fr), "detect_by_plant": {}}
for frac in (.3, .5, 1.0):
    det, dr = 0, random.Random(6130)
    for i in range(TRIALS := 20):
        r = random.Random(6133 + i); s = r.sample(pool.words, n); c0 = Counter(s)
        ok = [j for j, w in enumerate(s) if ("o",) + w not in pool.count]
        t = s[:]
        for j in r.sample(ok, min(len(ok), round(frac * n))):
            t[j] = ("o",) + s[j]
        a = T.score([w for w in t if T.isO(w)], lambda w: pool.count[w[1:]] - c0[w[1:]] > 0, tok_tab, T.ROWS[:1], dr)["o"]
        det += a["p"] < .01
    res["detect_by_plant"][str(frac)] = det
(out / "diag.json").write_text(json.dumps(res, indent=1) + "\n"); print(json.dumps(res, indent=1))
