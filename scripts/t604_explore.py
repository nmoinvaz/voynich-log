"""T604 exploratory (chosen after seeing the verdict): the same five measures against a null drawn with the labels'
section mix. Section = page_info section of the page. Usage as t604_label_oneoffs.py."""
import json, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx
from t459_hands import page_info
from t599_name_syllables import load, pools, Pool
import t604_label_oneoffs as T

repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
vx.setup(repo, dl)
zl = repo / "voynich_20261028/data/ZL3b-n.txt"
labels, running, _ = load(zl)
info = page_info(zl)
pool = Pool([w for _, w in running]); idx = T.Index(pool)
bysec = defaultdict(list)
for s, w in running:
    bysec[s].append(w)
labsec = Counter()
lab_by = defaultdict(list)
for page, line, typ, words in labels:
    s = info.get(page, {}).get("section")
    labsec[s] += len(words); lab_by[s] += words
rows = [(s, labsec[s], len(bysec.get(s, []))) for s in sorted(labsec, key=lambda s: -labsec[s])]
print("section, label tokens, running tokens in section:", rows, flush=True)
# sections where running text holds at least 5x the label tokens
ok = [s for s, a, b in rows if b >= 5 * a]
lab = [w for s in ok for w in lab_by[s]]
need = {s: labsec[s] for s in ok}
print("matched sections", need, "label tokens", len(lab), flush=True)

def draw(rnd):
    s = []
    for sec, k in need.items():
        s += rnd.sample(bysec[sec], k)
    return s
rnd = random.Random(6051)
haps, nb = [], []
for _ in range(1000):
    s = draw(rnd); h = T.one_offs(s); haps.append(h); nb.append(T.basic(h, pool.count, Counter(s), idx))
m = min(map(len, haps))
ref = [Counter(), Counter()]
for h in haps:
    f, l = T.edges(h); ref[0].update(f); ref[1].update(l)
ref = [{k: v / sum(c.values()) for k, v in c.items()} for c in ref]
cr = random.Random(6052)
nulls = {k: [b[k] for b in nb] for k in ("length", "found", "neighbors")}
pr = [T.cut_stat(h, ref, cr, m) for h in haps]
nulls["edge_tv"], nulls["h2"] = [p[0] for p in pr], [p[1] for p in pr]
hap = [w for w, n in Counter(lab).items() if n == 1]
lr = T.scored(hap, pool.count, Counter(), idx, ref, m, random.Random(6053))
res = {"sections": need, "tokens": len(lab), "label_oneoffs": len(hap), "null_oneoff_median": statistics.median(map(len, haps)),
       "cut": m, "labels": T.versus(lr, nulls)}
# calibration of this stratified null (not a gate)
rnd, hits = random.Random(6054), Counter()
for _ in range(300):
    s = draw(rnd); v = T.versus(T.scored(T.one_offs(s), pool.count, Counter(s), idx, ref, m, random.Random(rnd.random())), nulls)
    for k in T.MEAS: hits[k] += v[k]["p"] < .05
res["calibration_p05_of_300"] = dict(hits)
# per section, same cut for each (labels in that section against running text of that section, size matched)
res["per_section"] = {}
for sec in ok:
    if labsec[sec] < 150: continue
    r2 = random.Random(6055); hh, nn = [], []
    for _ in range(500):
        s = r2.sample(bysec[sec], labsec[sec]); h = T.one_offs(s); hh.append(h); nn.append(T.basic(h, pool.count, Counter(s), idx))
    ws = [w for w, n in Counter(lab_by[sec]).items() if n == 1]
    b = T.basic(ws, pool.count, Counter(), idx)
    res["per_section"][sec] = {"label_tokens": labsec[sec], "label_oneoffs": len(ws), "null_oneoff_median": statistics.median(map(len, hh)),
        **{k: {"value": b[k], "null_median": statistics.median(x[k] for x in nn),
               "p": T.p_value(k, b[k], [x[k] for x in nn])} for k in ("length", "found", "neighbors")}}
(out / "t604_explore.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))
