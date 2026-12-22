"""T771 (exploratory). Does whole-word reuse follow the word physically above or the word with the same index? Plan: results/t771/plan.md.

Usage: t771_reuse.py REPO BIBLES SCRIPTS DL OUTDIR fixture|repro|count|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Units, loader and strata are T768's and T769's, imported unchanged.
Reuse: the lower word equals the partner or lies one glyph edit from it.
"""
import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t768_echo as T  # noqa: E402
import t769_gap as G  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, BOOT, TRIALS, GOAL = 771, 2000, 20, 1.30
HITS = 15 if MUTATE == "thr15" else 16
SECTIONS, READINGS = T.SECTIONS, T.READINGS


def rows(L):
    """T769's units with the words: (key, lo glyph, offset glyph, g, offset length, lower, offset, index, offset-1, offset+1)."""
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not T.same_para(L, i - 1, i) or not (T.ok(a) and T.ok(b)):
            continue
        oa, _ = G.offs(a[2])
        ob, nb = G.offs(b[2])
        for k in range(1, len(b[2]) - 1):
            c = T.cover(a[2], oa, ob[k])
            if k >= len(a[2]) or c == k:
                continue
            off, idx = tuple(a[2][c]), tuple(a[2][k])
            if MUTATE == "swap":
                off, idx = idx, off
            out.append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), b[2][k][0], off[0], ob[k] - oa[c], len(off), tuple(b[2][k]), off, idx,
                        tuple(a[2][c - 1]) if c > 0 else None, tuple(a[2][c + 1]) if c + 1 < len(a[2]) else None))
    return out


def one_edit_pairs(words):
    """Ordered id pairs of words one glyph substitution, insertion or deletion apart."""
    ids = {w: i for i, w in enumerate(words)}
    pairs = set()
    buckets = defaultdict(list)
    for w, i in ids.items():
        for j in range(len(w)):
            buckets[w[:j] + (None,) + w[j + 1:]].append(i)
            if MUTATE != "noindel":
                s = ids.get(w[:j] + w[j + 1:])
                if s is not None:
                    pairs.add((s, i))
                    pairs.add((i, s))
    for members in buckets.values():
        for a, b in itertools.permutations(members, 2):
            pairs.add((a, b))
    return pairs


class Vocab:
    def __init__(self, words):
        self.words = sorted(set(words))
        self.id = {w: i for i, w in enumerate(self.words)}
        self.V = len(self.words)
        pr = sorted(one_edit_pairs(self.words))
        a = np.array([p[0] for p in pr], dtype=np.int64)
        b = np.array([p[1] for p in pr], dtype=np.int64)
        self.edit_keys = np.sort(a * self.V + b)
        self.edit_ptr = np.zeros(self.V + 1, dtype=np.int64)
        np.add.at(self.edit_ptr, a + 1, 1)
        self.edit_ptr = np.cumsum(self.edit_ptr)
        order = np.lexsort((b, a))
        self.edit_ids = b[order]


def rel_of(kind):
    return "exact" if MUTATE == "exactonly" else kind


def hit_of(voc, p, lo, kind):
    kind = rel_of(kind)
    eq = p == lo
    if kind == "exact":
        return eq
    q = p.astype(np.int64) * voc.V + lo
    pos = np.clip(np.searchsorted(voc.edit_keys, q), 0, max(len(voc.edit_keys) - 1, 0))
    ed = (voc.edit_keys[pos] == q) if len(voc.edit_keys) else np.zeros(len(q), dtype=bool)
    return ed if kind == "edit" else (eq | ed)


def expand(voc, p, kind):
    """Pairs (unit, related word id) for every word related to each unit's partner."""
    kind = rel_of(kind)
    n = len(p)
    parts_u, parts_w = [], []
    if kind in ("exact", "both"):
        parts_u.append(np.arange(n))
        parts_w.append(p.astype(np.int64))
    if kind in ("edit", "both"):
        cnt = voc.edit_ptr[p + 1] - voc.edit_ptr[p]
        rep = np.repeat(np.arange(n), cnt)
        start = np.repeat(voc.edit_ptr[p], cnt)
        step = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        parts_u.append(rep)
        parts_w.append(voc.edit_ids[start + step])
    return np.concatenate(parts_u), np.concatenate(parts_w)


def encode(rs, voc, mode="s"):
    """mode s: strata (page, fifth, parity); g: the same with T769's near / mid / far bin."""
    st = {}

    def key(r):
        return (r[0], G.bin3(r[3])) if mode == "g" else r[0]

    S = np.array([st.setdefault(key(r), len(st)) for r in rs])
    order = np.argsort(S, kind="stable")
    pg = {}
    P = np.array([pg.setdefault(r[0][0], len(pg)) for r in rs])[order]

    def ids(j):
        return np.array([voc.id[r[j]] if r[j] is not None else -1 for r in rs], dtype=np.int64)[order]

    c = dict(S=S[order], P=P, n_units=len(rs), npg=len(pg), ns=len(st), voc=voc, exp={},
             low=ids(5), off=ids(6), idx=ids(7), offm=ids(8), offp=ids(9),
             B=np.array([G.bin3(r[3]) for r in rs])[order], g=np.array([r[3] for r in rs])[order])
    c["n"] = np.bincount(c["S"], minlength=c["ns"]).astype(float)
    return c


def tally(c, lo, partner, kind="both"):
    """Per-unit hits and exact exchange expectations of reuse with the partner."""
    p = c[partner]
    voc = c["voc"]
    hit = hit_of(voc, p, lo, kind).astype(float)
    ck = (partner, rel_of(kind))
    if ck not in c["exp"]:
        c["exp"][ck] = expand(voc, p, kind)
    rep, nb = c["exp"][ck]
    keys, cnt = np.unique(c["S"].astype(np.int64) * voc.V + lo, return_counts=True)
    q = c["S"][rep].astype(np.int64) * voc.V + nb
    pos = np.clip(np.searchsorted(keys, q), 0, len(keys) - 1)
    w = np.where(keys[pos] == q, cnt[pos], 0)
    e = np.bincount(rep, weights=w, minlength=len(p)) / c["n"][c["S"]]
    return hit, e


def pages(c, v, mask=None):
    if mask is None:
        return np.bincount(c["P"], weights=v, minlength=c["npg"])
    return np.bincount(c["P"][mask], weights=v[mask], minlength=c["npg"])


def draw_counts(npg, rng, draws=BOOT):
    ix = rng.integers(0, npg, (draws, npg))
    M = np.zeros((draws, npg))
    for j in range(npg):
        M[:, j] = (ix == j).sum(1)
    return M


def diff(a, b):
    return b - a if MUTATE == "flip" else a - b


def part(c, lo, partner, kind="both", mask=None):
    h, e = tally(c, lo, partner, kind)
    return pages(c, h, mask), pages(c, e, mask)


def stat(po, pi):
    oe_o, oe_i = po[0].sum() / po[1].sum(), pi[0].sum() / pi[1].sum()
    return dict(off=dict(o=float(po[0].sum()), e=float(po[1].sum()), oe=float(oe_o)), idx=dict(o=float(pi[0].sum()), e=float(pi[1].sum()), oe=float(oe_i)),
                d=float(diff(oe_o, oe_i)))


def interval(po, pi, rng):
    M = draw_counts(len(po[0]), rng)
    d = diff((M @ po[0]) / (M @ po[1]), (M @ pi[0]) / (M @ pi[1]))
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def interval1(pp, rng):
    M = draw_counts(len(pp[0]), rng)
    r = (M @ pp[0]) / (M @ pp[1])
    return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def verdict(testable, lo, hi):
    if not testable:
        return "untestable"
    return "glance" if lo > 0 else ("index" if hi < 0 else "neither")


def enough(h):
    return h >= HITS


def exchange(c, rng):
    return c["low"][np.argsort(c["S"] + rng.random(len(c["S"])))]


def plant(c, lo, q, rng, which):
    src = c["idx"] if (which == "idx" and MUTATE != "plantswap") or (which == "off" and MUTATE == "plantswap") else c["off"]
    return np.where(rng.random(len(lo)) < q, src, lo)


def reach(c, lo, which):
    h, e = tally(c, lo, which)
    return h.sum() / e.sum()


def calibrate(c, which):
    bases = [exchange(c, np.random.default_rng(SEED * 1000 + 900 + j)) for j in range(3)]

    def got(q):
        return sum(reach(c, plant(c, b, q, np.random.default_rng(SEED * 1000 + 950 + j), which), which) for j, b in enumerate(bases)) / 3

    if got(1.0) < GOAL:
        return 1.0, got(1.0)
    lo, hi = 0.0, 1.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if got(mid) < GOAL:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, got((lo + hi) / 2)


def cell_units(dl, name, section):
    return rows(T.cell_rows(dl, name, section))


def make(rs):
    voc = Vocab([w for r in rs for w in (r[5], r[6], r[7], r[8], r[9]) if w is not None])
    return voc


def run_count(dl, out, names):
    res = {}
    for n in names:
        res[n] = {}
        for s in SECTIONS:
            rs = cell_units(dl, n, s)
            c = encode(rs, make(rs))
            row = G.split_row([(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in rs])
            row["expected"] = {}
            for kind in ("both", "exact", "edit"):
                row["expected"][kind] = {p: float(tally(c, c["low"], p, kind)[1].sum()) for p in ("off", "idx")}
            row["both_neighbors"] = int(sum(1 for r in rs if r[8] is not None and r[9] is not None))
            res[n][s] = row
            print(n, s, row["units"], row["near"], row["mid"], row["far"], {k: {p: round(x, 1) for p, x in v.items()} for k, v in row["expected"].items()},
                  row["both_neighbors"], flush=True)
    (out / "count.json").write_text(json.dumps(res, indent=1))


def run_gate(dl, out, names):
    fixture()
    for name in names:
        res = {}
        for section in SECTIONS:
            rs = cell_units(dl, name, section)
            c = encode(rs, make(rs))
            row = dict(units=len(rs), pages=c["npg"])
            for which in ("off", "idx"):
                q, got = calibrate(c, which)
                copies = []
                for i in range(TRIALS):
                    lo = plant(c, exchange(c, np.random.default_rng(SEED * 1000 + i)), q, np.random.default_rng(SEED * 1000 + 100 + i), which)
                    po, pi = part(c, lo, "off"), part(c, lo, "idx")
                    s = stat(po, pi)
                    lo_, hi_ = interval(po, pi, np.random.default_rng(SEED * 1000 + 200 + i))
                    copies.append(dict(d=s["d"], oe_off=s["off"]["oe"], oe_idx=s["idx"]["oe"], lo=lo_, hi=hi_,
                                       detected=bool(lo_ > 0) if which == "off" else bool(hi_ < 0)))
                row[which] = dict(q=q, calibrated=got, detected=sum(x["detected"] for x in copies), copies=copies,
                                  mean_d=float(np.mean([x["d"] for x in copies])), mean_off=float(np.mean([x["oe_off"] for x in copies])),
                                  mean_idx=float(np.mean([x["oe_idx"] for x in copies])))
            plain = []
            for i in range(TRIALS):
                lo = exchange(c, np.random.default_rng(SEED * 1000 + 500 + i))
                po, pi = part(c, lo, "off"), part(c, lo, "idx")
                plain.append(interval(po, pi, np.random.default_rng(SEED * 1000 + 600 + i)))
            row["false_up"], row["false_down"] = sum(x[0] > 0 for x in plain), sum(x[1] < 0 for x in plain)
            row["testable"] = enough(row["off"]["detected"]) and enough(row["idx"]["detected"])
            res[section] = row
            print(name, section, {k: v for k, v in row.items() if k not in ("off", "idx")}, {k: row[k]["detected"] for k in ("off", "idx")}, flush=True)
        (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))


def measure(c, lo, kind, seed, mask=None):
    po, pi = part(c, lo, "off", kind, mask), part(c, lo, "idx", kind, mask)
    s = stat(po, pi)
    s["lo"], s["hi"] = interval(po, pi, np.random.default_rng(seed))
    return s


def run_score(dl, out, names):
    for name in names:
        gate = json.loads((out / f"gate_{name}.json").read_text())
        res = {}
        for section in SECTIONS:
            rs = cell_units(dl, name, section)
            voc = make(rs)
            c = encode(rs, voc)
            row = G.split_row([(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in rs])
            row["testable"] = gate[section]["testable"]
            row["main"] = measure(c, c["low"], "both", SEED)
            row["call"] = verdict(row["testable"], row["main"]["lo"], row["main"]["hi"])
            row["exact"] = measure(c, c["low"], "exact", SEED + 1)
            row["edit"] = measure(c, c["low"], "edit", SEED + 2)
            keep = [r for r in rs if r[8] is not None and r[9] is not None]
            c2 = encode(keep, voc)
            ref = {}
            for k, p in enumerate(("offm", "off", "offp", "idx")):
                pp = part(c2, c2["low"], p)
                lo_, hi_ = interval1(pp, np.random.default_rng(SEED + 10 + k))
                ref[p] = dict(o=float(pp[0].sum()), e=float(pp[1].sum()), oe=float(pp[0].sum() / pp[1].sum()), lo=lo_, hi=hi_)
            row["ref"] = dict(units=len(keep), **ref)
            cg = encode(rs, voc, "g")
            bins = []
            for b in range(3):
                m = cg["B"] == b
                s = measure(cg, cg["low"], "both", SEED + 20 + b, m)
                bins.append(dict(n=int(m.sum()), **s))
            row["bins"] = bins
            res[section] = row
            print(name, section, row["call"], flush=True)
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))


def run_repro(dl, out, names):
    res = {}
    for name in names:
        for section in SECTIONS:
            L = T.cell_rows(dl, name, section)
            mine = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in rows(L)]
            theirs = G.rows(L)
            res[f"{name}_{section}"] = dict(units=len(mine), equal=mine == theirs)
            print(name, section, res[f"{name}_{section}"], flush=True)
    (out / "repro.json").write_text(json.dumps(res, indent=1))


def fmt(x, n=3):
    return f"{x:.{n}f}"


def run_report(out):
    cnt = json.loads((out / "count.json").read_text())
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS if (out / f"gate_{n}.json").exists()}
    scores = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    md = ["## Units, split by T769's gap bins, and expected reuse counts under exchange (before any observed reuse)", "",
          "| Cell | Units | Near | Mid | Far | E offset (both / exact / one edit) | E index (both / exact / one edit) |", "|---|---:|---:|---:|---:|---|---|"]
    for n, v in cnt.items():
        for s, r in v.items():
            e = r["expected"]
            md.append(f"| {n} {s} | {r['units']} | {r['near']} | {r['mid']} | {r['far']} | " +
                      " / ".join(f"{e[k]['off']:.0f}" for k in ("both", "exact", "edit")) + " | " + " / ".join(f"{e[k]['idx']:.0f}" for k in ("both", "exact", "edit")) + " |")
    if gates:
        md += ["", "## Gates: reuse O/E 1.30 planted on one partner, 20 copies each", "",
               "| Cell | Offset plant found | Index plant found | Testable | q offset | q index | Mean d, offset plant | Mean d, index plant | False up | False down |",
               "|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|"]
        for n, g in gates.items():
            for s, r in g.items():
                md.append(f"| {n} {s} | {r['off']['detected']} | {r['idx']['detected']} | {'yes' if r['testable'] else 'no'} | {r['off']['q']:.3f} | {r['idx']['q']:.3f} | "
                          f"{r['off']['mean_d']:+.3f} | {r['idx']['mean_d']:+.3f} | {r['false_up']} | {r['false_down']} |")
    if scores:
        def table(title, key):
            t = ["", title, "", "| Cell | Hits offset | E offset | O/E offset | Hits index | E index | O/E index | Offset - index | 95% interval |" + (" Call |" if key == "main" else ""),
                 "|---|---:|---:|---:|---:|---:|---:|---:|---|" + ("---|" if key == "main" else "")]
            for n, sc in scores.items():
                for s, r in sc.items():
                    m = r[key]
                    t.append(f"| {n} {s} | {m['off']['o']:.0f} | {m['off']['e']:.1f} | {fmt(m['off']['oe'])} | {m['idx']['o']:.0f} | {m['idx']['e']:.1f} | {fmt(m['idx']['oe'])} | "
                             f"{m['d']:+.3f} | [{m['lo']:+.3f}, {m['hi']:+.3f}] |" + (f" {r['call']} |" if key == "main" else ""))
            return t
        md += table("## Reuse (exact or one edit): offset partner against index partner", "main")
        md += table("## Beside: exact repeats alone", "exact")
        md += table("## Beside: one edit alone", "edit")
        md += ["", "## Beside: reuse O/E by word position in the line above (units with both neighbors of the offset partner)", "",
               "| Cell | Units | Offset -1 | Offset | Offset +1 | Index |", "|---|---:|---:|---:|---:|---:|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                f = r["ref"]
                md.append(f"| {n} {s} | {f['units']} | " + " | ".join(f"{fmt(f[p]['oe'])} [{f[p]['lo']:.2f}, {f[p]['hi']:.2f}]" for p in ("offm", "off", "offp", "idx")) + " |")
        md += ["", "## Beside: by gap bin (T769's cuts)", "", "| Cell | Bin | Units | O/E offset | O/E index | Offset - index | 95% interval |", "|---|---|---:|---:|---:|---:|---|"]
        for n, sc in scores.items():
            for s, r in sc.items():
                for nm, b in zip(("near g<=1", "mid g=2", "far g>=3"), r["bins"]):
                    md.append(f"| {n} {s} | {nm} | {b['n']} | {fmt(b['off']['oe'])} | {fmt(b['idx']['oe'])} | {b['d']:+.3f} | [{b['lo']:+.3f}, {b['hi']:+.3f}] |")
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def fixture():
    # unit rows by hand: upper qo ka tol da, lower o tol ka dal so (offsets qo 0, ka 3, tol 6, da 10; lower tol 2, ka 6, dal 9)
    L = [G.line("p1", ["qo", "ka", "tol", "da"], start=True), G.line("p1", ["o", "tol", "ka", "dal", "so"], end=True)]
    rs = rows(L)
    want = [(("p1", 1, 1), "tol", "qo", None, "ka"), (("p1", 4, 1), "dal", "tol", "ka", "da")]
    got = [(r[0], "".join(r[5]), "".join(r[6]), ("".join(r[8]) if r[8] else None), "".join(r[9])) for r in rs]
    if len(rs) != 2 or [(g[1], g[2], g[3], g[4]) for g in got] != [(w[1], w[2], w[3], w[4]) for w in want]:
        raise ValueError(f"rows differ: {got}")
    if ["".join(r[7]) for r in rs] != ["ka", "da"]:
        raise ValueError("index partners differ")
    if [r[:7] for r in rs] != [r[:7] for r in G.rows(L)]:
        raise ValueError("units differ from T769's")
    # the one-edit builder against brute force over every pair of a small vocabulary
    rng = np.random.default_rng(5)
    words = sorted({tuple(rng.choice(list("abc"), int(rng.integers(1, 5)))) for _ in range(140)})
    voc = Vocab(words)
    brute = {(i, j) for i, a in enumerate(voc.words) for j, b in enumerate(voc.words) if lev(a, b) == 1}
    fast = {(int(k // voc.V), int(k % voc.V)) for k in voc.edit_keys}
    if brute != fast:
        raise ValueError(f"one-edit pairs differ: {len(brute)} {len(fast)}")
    ptrs = {(i, int(j)) for i in range(voc.V) for j in voc.edit_ids[voc.edit_ptr[i]:voc.edit_ptr[i + 1]]}
    if ptrs != brute:
        raise ValueError("one-edit lists differ")
    # exchange expectation against every arrangement of the lower words in two strata
    W = lambda s: tuple(s)
    parts = [W("ab"), W("abc"), W("b"), W("ab"), W("ca"), W("cb")]
    lows = [W("a"), W("ab"), W("cab"), W("b"), W("cb"), W("ca")]
    rs2 = [((f"p{i // 3}", 0, 0), "x", "y", 0, 1, lows[i], parts[i], parts[(i + 1) % 6], None, None) for i in range(6)]
    voc2 = Vocab([w for r in rs2 for w in (r[5], r[6], r[7])])
    c2 = encode(rs2, voc2)
    for kind in ("both", "exact", "edit"):
        for p in ("off", "idx"):
            h, e = tally(c2, c2["low"], p, kind)
            R = lambda a, b: (a == b if kind == "exact" else (lev(a, b) == 1 if kind == "edit" else lev(a, b) <= 1))
            pw = [voc2.words[i] for i in c2["off" if p == "off" else "idx"]]
            lw = [voc2.words[i] for i in c2["low"]]
            sid = c2["S"]
            tot, obs = 0.0, 0
            for s in set(sid):
                m = [u for u in range(6) if sid[u] == s]
                pr = list(itertools.permutations(m))
                tot += sum(sum(R(pw[u], lw[v]) for u, v in zip(m, q)) for q in pr) / len(pr)
                obs += sum(R(pw[u], lw[u]) for u in m)
            if abs(e.sum() - tot) > 1e-9 or h.sum() != obs:
                raise ValueError(f"tally differs ({kind}, {p}): {e.sum()} {tot} {h.sum()} {obs}")
    # d and its interval by hand: pages 1, 2 with offset (O 2, E 1) and (O 2, E 1); index (O 1, E 1) and (O 1, E 1): d = 2 - 1
    po, pi = (np.array([2., 2.]), np.array([1., 1.])), (np.array([1., 1.]), np.array([1., 1.]))
    s = stat(po, pi)
    lo_, hi_ = interval(po, pi, np.random.default_rng(1))
    if abs(s["d"] - 1.0) > 1e-12 or abs(lo_ - 1.0) > 1e-12 or abs(hi_ - 1.0) > 1e-12:
        raise ValueError(f"stat differs: {s} {lo_} {hi_}")
    # plants on a synthetic Zipf text: a full plant gives the partner's word, calibration reaches the goal
    rng = np.random.default_rng(3)
    zipf = [tuple(w) for w in ("a", "b", "ab", "ba", "aab", "bb", "abb", "bab", "aa", "c", "ca", "cb")]
    pr = 1 / np.arange(1, len(zipf) + 1)
    pr /= pr.sum()
    big = [((f"p{i % 20}", i % 5, i % 2), "x", "y", 0, 1, zipf[rng.choice(len(zipf), p=pr)], zipf[rng.choice(len(zipf), p=pr)], zipf[rng.choice(len(zipf), p=pr)], None, None)
           for i in range(4000)]
    cb = encode(big, Vocab(zipf))
    if (plant(cb, cb["low"], 1.0, np.random.default_rng(1), "off") != cb["off"]).any() or (plant(cb, cb["low"], 1.0, np.random.default_rng(1), "idx") != cb["idx"]).any():
        raise ValueError("plant differs")
    for which in ("off", "idx"):
        q, got = calibrate(cb, which)
        if abs(got - GOAL) > .02 or not 0 < q < 1:
            raise ValueError(f"calibration differs ({which}): {q} {got}")
    cases = [(False, .1, .3, "untestable"), (True, .01, .3, "glance"), (True, -.3, -.01, "index"), (True, -.1, .2, "neither"), (True, 0.0, .2, "neither")]
    got = [verdict(*x[:3]) for x in cases]
    if got != [x[3] for x in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if enough(15) or not enough(16):
        raise ValueError("gate threshold differs")
    if diff(1.5, 1.0) != .5:
        raise ValueError("difference sign differs")


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    names = rest[0].split(",") if rest else list(READINGS)
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "repro":
        run_repro(dl, out, names)
    elif phase == "count":
        run_count(dl, out, names)
    elif phase == "gate":
        run_gate(dl, out, names)
    elif phase == "score":
        run_score(dl, out, names)
    else:
        run_report(out)
