"""T784 paragraph sizes: do adjacent paragraphs on a page match in line count? Plan: results/t784/plan.md.
Usage: t784_pairsize.py IVTFF_DIR OUTDIR PHASE [READING]    PHASE: selftest | gate | score    READING: ZL3b | IT2a
gate writes counts_READING.json and gate_READING_BASE_CELL.json; it never counts observed pairs.
score refuses unless plan.sha256 matches plan.md and every gate file of the reading exists."""
import collections, hashlib, json, random, re, sys
from pathlib import Path

SEED, NRUN, Q, NEED, BIN = 784, 20, .15, 16, 3
FILE = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CELLS = {"pooled": lambda r: True, "1/A": lambda r: r[1][:2] == ("1", "A"), "2/B": lambda r: r[1][:2] == ("2", "B")}


def load(path):
    pages, hdr = collections.OrderedDict(), {}
    for ln in open(path):
        m = re.match(r"<(f[0-9a-z]+)>\s+<!(.*)>", ln)
        if m:
            cur = m.group(1); pages[cur] = []
            hdr[cur] = dict(kv.split("=", 1) for kv in m.group(2).split() if "=" in kv)
            continue
        m = re.match(r"<(f[0-9a-z]+)\.(\d+),[@+*=&-]([A-Za-z]\w)>\s*(.*)", ln)
        if m and m.group(1) in pages: pages[m.group(1)].append((m.group(3), m.group(4)))
    rows = []
    for p, ls in pages.items():
        sizes, open_ = [], False
        for t, x in ls:
            if t[0] != "P": continue
            if "<%>" in x: sizes.append(0); open_ = True
            if open_: sizes[-1] += 1
            if "<$>" in x: open_ = False
        h = hdr[p]
        rows.append((p, (h.get("$H"), h.get("$L"), h.get("$I")), sizes, h.get("$Q")))
    return rows


def eligible(rows):
    return [(p, k, s) for p, k, s, q in rows if k[0] in set("12345") and k[1] in ("A", "B") and q != "T" and len(s) >= 2]


def key(row, mode):
    p, k, s = row
    return k if mode == 1 else k + (sum(s) // BIN,)


def base(rows, mode, rng):
    pool = collections.defaultdict(list)
    for r in rows: pool[key(r, mode)] += r[2]
    for k in sorted(pool): rng.shuffle(pool[k])
    it = {k: iter(v) for k, v in pool.items()}
    return [(p, k, [next(it[key((p, k, s), mode)]) for _ in s]) for p, k, s in rows]


def lag(rows, d): return sum(a == b for _, _, s in rows for a, b in zip(s, s[d:]))
def plant(rows, q, rng):
    out = []
    for p, k, s in rows:
        s = s[:]
        for i in range(1, len(s)):
            if rng.random() < q: s[i] = s[i - 1]
        out.append((p, k, s))
    return out


def pct95(v):
    s = sorted(v); x = .95 * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def pairs(rows): return sum(len(s) - 1 for _, _, s in rows)


def counts(rows):
    out = {}
    for cell, sel in CELLS.items():
        c = [r for r in rows if sel(r)]
        d = dict(pages=len(c), pairs=pairs(c), pairs_two_apart=sum(max(len(s) - 2, 0) for _, _, s in c), strata=len({r[1] for r in c}))
        for mode in (1, 2):
            g = collections.Counter(key(r, mode) for r in c)
            d[f"base{mode}_pools"] = len(g); d[f"base{mode}_pages_alone"] = sum(1 for r in c if g[key(r, mode)] == 1)
        out[cell] = d
    return out


def gate(rows, mode, sel):
    c = [r for r in rows if sel(r)]; rng = random.Random(SEED)
    neg1, neg2 = [], []
    for _ in range(NRUN):
        b = base(c, mode, rng); neg1.append(lag(b, 1)); neg2.append(lag(b, 2))
    bar = pct95(neg1); pl = []
    for _ in range(NRUN):
        b = base(c, mode, rng); pl.append(lag(plant(b, Q, rng), 1))
    det = sum(v > bar for v in pl)
    return dict(pairs=pairs(c), neg=neg1, neg_two_apart=neg2, bar=bar, bar_two_apart=pct95(neg2), planted=pl, detected=det, gate=det >= NEED)


def need_gate(out, reading):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"{b}/{c}" for b in (1, 2) for c in CELLS if not (out / f"gate_{reading}_{b}_{c.replace('/', '')}.json").exists()]
    if miss: raise SystemExit(f"gate files missing: {miss}")


def score(rows, out, reading):
    res = {}
    for c, sel in CELLS.items():
        cell = [r for r in rows if sel(r)]; k = c.replace("/", ""); res[c] = dict(pairs=pairs(cell), lag1=lag(cell, 1), lag2=lag(cell, 2))
        for b in (1, 2):
            g = json.loads((out / f"gate_{reading}_{b}_{k}.json").read_text())
            res[c][f"base{b}"] = dict(bar=g["bar"], bar_two_apart=g["bar_two_apart"], null_mean=sum(g["neg"]) / NRUN, gate=g["gate"], detected=g["detected"],
                                      present=res[c]["lag1"] > g["bar"], two_apart_present=res[c]["lag2"] > g["bar_two_apart"])
    return res, call(res)


def call(res):
    p = res["pooled"]
    if not (p["base1"]["gate"] and p["base2"]["gate"]): return "untestable"
    if not p["base1"]["present"]: return "absent"
    if not p["base2"]["present"]: return "page scale"
    hands = [c for c in ("1/A", "2/B") if res[c]["base1"]["gate"] and res[c]["base2"]["gate"] and res[c]["base1"]["present"] and res[c]["base2"]["present"]]
    testable = [c for c in ("1/A", "2/B") if res[c]["base1"]["gate"] and res[c]["base2"]["gate"]]
    if len(testable) == 2 and len(hands) == 2: return "planned blocks"
    if len(hands) == 1: return "one hand's"
    return "untestable"


def selftest():
    k1, k2 = ("1", "A", "H"), ("1", "A", "B")
    rows = [("a", k1, [3, 3, 3]), ("b", k1, [2, 5]), ("c", k1, [4, 4]), ("d", k1, [9, 2, 9, 2]), ("e", k2, [6, 6])]
    for mode in (1, 2):
        for seed in range(30):
            b = base(rows, mode, random.Random(seed))
            assert [len(r[2]) for r in b] == [len(r[2]) for r in rows], "page paragraph counts kept"
            held, drawn = collections.defaultdict(list), collections.defaultdict(list)
            for o, r in zip(rows, b):
                assert o[:2] == r[:2]
                held[key(o, mode)] += o[2]; drawn[key(o, mode)] += r[2]
            assert all(sorted(held[g]) == sorted(drawn[g]) for g in held), "sizes stay in their pool"
    assert key(rows[0], 2)[-1] == 3 and key(rows[1], 2)[-1] == 2 and key(rows[3], 2)[-1] == 7
    assert len({key(r, 2) for r in rows}) == 4 and len({key(r, 1) for r in rows}) == 2
    full = plant(rows, 1.0, random.Random(0)); assert lag(full, 1) == pairs(rows) and lag(plant(rows, 0.0, random.Random(0)), 1) == lag(rows, 1)
    assert (lag(rows, 1), lag(rows, 2)) == (4, 3), (lag(rows, 1), lag(rows, 2))
    assert pct95(list(range(21))) == 19
    c = counts(rows); assert c["pooled"]["pages"] == 5 and c["pooled"]["pairs"] == 8 and c["pooled"]["pairs_two_apart"] == 3
    assert c["pooled"]["base2_pages_alone"] == 3 and c["1/A"]["base1_pages_alone"] == 1
    ok = dict(pooled=dict(base1=dict(gate=True, present=True), base2=dict(gate=True, present=True)),
              **{c: dict(base1=dict(gate=True, present=True), base2=dict(gate=True, present=True)) for c in ("1/A", "2/B")})
    def mk(**ch):
        r = json.loads(json.dumps(ok))
        for path, v in ch.items():
            c, b, f = path.split("_"); r[c.replace("-", "/")][b][f] = v
        return r
    assert call(ok) == "planned blocks"
    assert call(mk(pooled_base2_gate=False)) == "untestable"
    assert call(mk(pooled_base1_present=False)) == "absent"
    assert call(mk(pooled_base2_present=False)) == "page scale"
    assert call(mk(**{"1-A_base2_present": False})) == "one hand's"
    assert call(mk(**{"1-A_base2_present": False, "2-B_base1_present": False})) == "untestable"
    assert call(mk(**{"2-B_base1_gate": False})) == "one hand's"
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[3] == "selftest": selftest(); raise SystemExit
    ivtff, out, phase, reading = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    rows = eligible(load(ivtff / FILE[reading]))
    if phase == "gate":
        cn = counts(rows); (out / f"counts_{reading}.json").write_text(json.dumps(cn, indent=1)); print(reading, json.dumps(cn))
        for b in (2, 1):
            for c, sel in CELLS.items():
                g = gate(rows, b, sel); (out / f"gate_{reading}_{b}_{c.replace('/', '')}.json").write_text(json.dumps(g, indent=1))
                print(reading, "base", b, c, "pairs", g["pairs"], "bar", round(g["bar"], 2), "detected", g["detected"], "gate", g["gate"], flush=True)
    elif phase == "score":
        need_gate(out, reading); res, cl = score(rows, out, reading)
        (out / f"score_{reading}.json").write_text(json.dumps(dict(cells=res, call=cl), indent=1)); print(reading, cl, json.dumps(res))
