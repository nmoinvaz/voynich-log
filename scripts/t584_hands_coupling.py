"""T584: do the scribal hands differ in coupling and split share? Plan: results/t584/plan.md.
Usage: python3 -I -B -u t584_hands_coupling.py REPO BIBLES WORK DL OUTDIR STAGE   (OUTDIR results/t584, STAGE controls | score)"""
import json, multiprocessing, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gates  # noqa: E402
import mx  # noqa: E402
import t459_hands as H  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t252_joins import joins  # noqa: E402

FLOOR, DRAWS, SUB, SEED, SPLITS, SEED_SPLIT, SEED_POS, REPS = 3000, 1000, 200, 584, 100, 5840, 5841, 20
LO, HI = 5, 95
TOL = 1e-9


class Unit:
    """Pages of one hand (and language) in source order, with arrays for fast resampling."""

    def __init__(self, name, pages, lines, glyph):
        self.name, self.pages = name, list(pages)
        self.lines = {p: lines[p] for p in self.pages}
        ws = [w for p in self.pages for ln in self.lines[p] for w in ln]
        self.tokens = len(ws)
        self.vocab = sorted(set(ws)); idx = {w: i for i, w in enumerate(self.vocab)}
        self.M = np.zeros((len(self.pages), len(self.vocab)), dtype=np.int64)
        self.X, self.Y = [], []
        for k, p in enumerate(self.pages):
            xs, ys = [], []
            for ln in self.lines[p]:
                for w in ln: self.M[k, idx[w]] += 1
                for a, b in zip(ln, ln[1:]): xs.append(glyph[a[-1]]); ys.append(glyph[b[0]])
            self.X.append(np.array(xs, dtype=np.int64)); self.Y.append(np.array(ys, dtype=np.int64))
        self.K = len(glyph)
        pt, pp, ps = [], [], []
        for t, w in enumerate(self.vocab):
            for i in range(1, len(w)):
                a, b = idx.get(w[:i]), idx.get(w[i:])
                if a is not None and b is not None: pt.append(t); pp.append(a); ps.append(b)
        self.pt, self.pp, self.ps = (np.array(v, dtype=np.int64) for v in (pt, pp, ps))

    def flat_lines(self): return [ln for p in self.pages for ln in self.lines[p]]

    def words(self): return [w for ln in self.flat_lines() for w in ln]

    def mi(self, x, y):
        n = len(x)
        j = np.bincount(x * self.K + y, minlength=self.K * self.K).reshape(self.K, self.K).astype(float)
        a, b = j.sum(1), j.sum(0); nz = j > 0
        return float((j[nz] / n * np.log2(j[nz] * n / (a[:, None] * b[None, :])[nz])).sum())

    def edge(self, idx, rng, reps=REPS):
        x = np.concatenate([self.X[i] for i in idx]); y = np.concatenate([self.Y[i] for i in idx])
        null = sum(self.mi(x, y[rng.permutation(len(y))]) for _ in range(reps)) / reps
        return self.mi(x, y) - null

    def counts(self, idx): return self.M[idx].sum(0)

    @staticmethod
    def single(c): return float((c == 1).sum() / (c > 0).sum())

    def split(self, c):
        common, hap = c >= 5, c == 1
        ok = common[self.pp] & common[self.ps]
        sp = np.zeros(len(c), dtype=bool); sp[self.pt[ok]] = True
        return float((sp & hap).sum() / hap.sum()) if hap.any() else float("nan")

    def types(self, c, m, rng):
        m = min(m, int(c.sum()))
        return float((rng.multivariate_hypergeometric(c, m) > 0).sum() * 10000 / m)

    def point(self, nmin, seed=SEED):
        """Exact measures from gates and joins on all tokens, plus the vectorized edge and 200-draw types."""
        ln = self.flat_lines(); ws = self.words(); c = self.counts(np.arange(len(self.pages))); rng = np.random.default_rng([seed, 1])
        return {"tokens": self.tokens, "pages": len(self.pages), "edge": gates.edge_excess(ln), "single": gates.singleton_share(ln),
                "split": joins(ws)[1], "hapax": joins(ws)[0], "edge_np": self.edge(np.arange(len(self.pages)), rng),
                "single_np": self.single(c), "split_np": self.split(c),
                "types": float(np.mean([self.types(c, nmin, rng) for _ in range(SUB)]))}

    def boot(self, seed, draws=DRAWS, full=True, nmin=None):
        rng = np.random.default_rng(seed); P = len(self.pages); out = {"edge": [], "split": [], "single": [], "types": []}
        for _ in range(draws):
            idx = rng.integers(0, P, P); c = self.counts(idx)
            out["edge"].append(self.edge(idx, rng)); out["split"].append(self.split(c))
            if full: out["single"].append(self.single(c)); out["types"].append(self.types(c, nmin, rng))
        return {k: v for k, v in out.items() if v}


def interval(v):
    """5th and 95th percentile of the defined draws. Split share is undefined in a draw with no word used once."""
    return [float(np.nanpercentile(v, LO)), float(np.nanpercentile(v, HI))]


def undefined(v): return int(np.isnan(np.asarray(v, dtype=float)).sum())
def overlap(a, b): return a[0] <= b[1] and b[0] <= a[1]


def load(repo, dl):
    info = H.page_info(dl / "ivtff/ZL3b-n.txt")
    rows = zl_lines(repo); lines, order, bad = {}, [], 0
    for lang, pg, ws, st, en in rows:
        bad += lang != info[pg]["language"]
        if pg not in lines: lines[pg] = []; order.append(pg)
        lines[pg].append([tuple(w) for w in ws])
    glyph = {g: i for i, g in enumerate(sorted({g for ls in lines.values() for ln in ls for w in ln for g in w}))}
    return info, lines, order, glyph, bad


def hand_units(info, lines, order, glyph):
    cell = {}
    for p in order:
        h, lg = info[p]["hand"], info[p]["language"]
        if h in (None, "@") or lg is None: continue
        cell.setdefault((h, lg), []).append(p)
    tok = {k: sum(len(ln) for p in ps for ln in lines[p]) for k, ps in cell.items()}
    keep = sorted(k for k in cell if tok[k] >= FLOOR)
    return {f"{h} {lg}": Unit(f"{h} {lg}", cell[h, lg], lines, glyph) for h, lg in keep}, tok, cell


def pooled(info, lines, order, glyph, lang):
    return Unit(f"all {lang}", [p for p in order if info[p]["language"] == lang], lines, glyph)


def _half(job):
    u, s, side = job
    rng = np.random.default_rng([SEED_SPLIT, UNITS[u].tokens, s]); P = len(UNITS[u].pages)
    perm = rng.permutation(P); half = perm[:P // 2] if side == 0 else perm[P // 2:]
    sub = Unit.__new__(Unit); src = UNITS[u]
    sub.__dict__.update(src.__dict__); sub.pages = [src.pages[i] for i in half]
    sub.M, sub.X, sub.Y = src.M[half], [src.X[i] for i in half], [src.Y[i] for i in half]
    b = sub.boot([SEED_SPLIT, s, side, 1], DRAWS, full=False)
    return job, {"edge": interval(b["edge"]), "split": interval(b["split"]), "undef": undefined(b["split"])}


UNITS = {}

if __name__ == "__main__":
    repo, dl, out, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    out.mkdir(parents=True, exist_ok=True); mx.setup(repo, dl)
    info, lines, order, glyph, bad = load(repo, dl)
    UNITS.update(hand_units(info, lines, order, glyph)[0])
    nmin = min(u.tokens for u in UNITS.values())
    t544 = json.loads((HERE.parent / "results/t544/t544.json").read_text())["voynich"]
    md = ["## T584 controls", ""]
    if (out / "controls_run1_FAILED.md").exists():
        md += ["Run 1 (kept in `controls_run1_FAILED.md`) failed control 3 for hand 3 B on split share (10 of 100). Cause: a page bootstrap of 14 pages "
               "can draw every page twice, so no word is used once and split share is 0/0; the percentile became NaN and read as no overlap. "
               "This run drops undefined draws and counts them. The change was made after seeing the failure.", ""]
    res = {"nmin": nmin, "units": {k: {"pages": len(u.pages), "tokens": u.tokens} for k, u in UNITS.items()}}

    def say(*a):
        md.extend(a); print(*a, flush=True)

    if stage == "controls":
        ok = True
        say(f"Units over the {FLOOR:,}-token floor: " + "; ".join(f"{k}: {u.tokens:,} tokens, {len(u.pages)} pages" for k, u in UNITS.items()),
            f"Smallest unit {nmin:,} tokens. Pages whose zl_lines language differs from ZL3b `$L`: {bad}.", "")
        res["lang_mismatch"] = bad; ok &= bad == 0
        say("### 1. Loader reproduces T544's Voynich A and B", "")
        res["c1"] = {}
        for L in "AB":
            pu = pooled(info, lines, order, glyph, L); ln = pu.flat_lines(); g = t544[L]["gates"]; sp = joins(pu.words())[1]
            d = {"tokens": (gates_t := sum(map(len, ln))) - g["tokens"], "edge": gates.edge_excess(ln) - g["edge"],
                 "single": gates.singleton_share(ln) - g["single"], "split": sp - t544[L]["split"]}
            good = all(abs(v) <= TOL for v in d.values()); ok &= good; res["c1"][L] = {"diff": d, "tokens": gates_t, "ok": good}
            say(f"- {L}: tokens {gates_t:,}, edge {gates.edge_excess(ln):+.6f}, singleton {gates.singleton_share(ln):.6f}, split {sp:.6f}; "
                f"differences from T544 {', '.join(f'{k} {v:+.1e}' for k, v in d.items())}: {'ok' if good else 'FAIL'}")
        say("", "### 2. Vectorized measures against the originals", "")
        res["c2"] = {}
        pool = {f"all {L}": pooled(info, lines, order, glyph, L) for L in "AB"}
        for name, u in {**UNITS, **pool}.items():
            p = u.point(nmin)
            good = p["single"] == p["single_np"] and abs(p["split"] - p["split_np"]) <= TOL and abs(p["edge"] - p["edge_np"]) <= .01
            ok &= good; res["c2"][name] = {"single": [p["single"], p["single_np"]], "split": [p["split"], p["split_np"]],
                                          "edge": [p["edge"], p["edge_np"]], "ok": good}
            say(f"- {name}: singleton {p['single']:.6f} / {p['single_np']:.6f}; split {p['split']:.6f} / {p['split_np']:.6f}; "
                f"edge {p['edge']:+.5f} / {p['edge_np']:+.5f}: {'ok' if good else 'FAIL'}")
        say("", f"### 3. Registered control: a unit's two random page halves, {SPLITS} splits, {DRAWS:,} draws per half", "")
        jobs = [(u, s, side) for u in UNITS for s in range(SPLITS) for side in (0, 1)]
        got = {}
        with multiprocessing.get_context("fork").Pool(4) as pool_:
            for j, x in pool_.imap_unordered(_half, jobs, 8): got[j] = x
        res["c3"] = {}
        for u in UNITS:
            row = {m: sum(overlap(got[u, s, 0][m], got[u, s, 1][m]) for s in range(SPLITS)) for m in ("edge", "split")}
            drop = sum(got[u, s, k]["undef"] for s in range(SPLITS) for k in (0, 1))
            good = all(v >= 95 for v in row.values()); ok &= good; res["c3"][u] = {**row, "undefined_draws": drop, "ok": good}
            say(f"- {u}: halves overlap on edge excess {row['edge']}/{SPLITS}, on split share {row['split']}/{SPLITS} (need 95); "
                f"draws with no word used once, dropped: {drop} of {SPLITS * 2 * DRAWS:,}: {'ok' if good else 'FAIL'}")
        say("", "### 4. Positive control: hand 1 A against hand 2 B on edge excess (added in the plan)", "")
        a, b = (UNITS[k] for k in ("1 A", "2 B"))
        ia = interval(a.boot([SEED_POS, 1], DRAWS, full=False)["edge"]); ib = interval(b.boot([SEED_POS, 2], DRAWS, full=False)["edge"])
        good = not overlap(ia, ib); res["c4"] = {"1 A": ia, "2 B": ib, "disjoint": good}
        say(f"- 1 A edge 90% interval {ia[0]:+.4f} to {ia[1]:+.4f}; 2 B {ib[0]:+.4f} to {ib[1]:+.4f}: {'disjoint, detects' if good else 'overlap, cannot detect a known difference'}")
        res["controls_ok"] = ok
        say("", f"Controls: {'passed' if ok else 'FAILED, hands not scored'}.")
        (out / "controls.md").write_text("\n".join(md) + "\n"); (out / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
        sys.exit(0 if ok else "control-failed")

    assert stage == "score"
    ctl = json.loads((out / "controls.json").read_text())
    if not ctl["controls_ok"]: sys.exit("control-failed: not scoring")
    res = {"nmin": nmin, "units": {}, "language_hands": {}}
    for n, (k, u) in enumerate(UNITS.items()):
        p = u.point(nmin); b = u.boot([SEED, n], DRAWS, True, nmin)
        res["units"][k] = {**p, "interval": {m: interval(v) for m, v in b.items()}, "boot_median": {m: float(np.nanmedian(v)) for m, v in b.items()},
                           "undefined_split_draws": undefined(b["split"]),
                           "boot": {m: [round(x, 6) for x in v] for m, v in b.items()}}
        print(k, {m: (round(p[m], 4), [round(x, 4) for x in res["units"][k]["interval"][m]]) for m in b}, flush=True)
    for lang in "AB":
        hs = [k for k in UNITS if k.endswith(f" {lang}")]
        res["language_hands"][lang] = hs; pairs = []
        for i, a in enumerate(hs):
            for b_ in hs[i + 1:]:
                row = {"pair": [a, b_]}
                for m in ("edge", "split", "single", "types"):
                    row[m] = {"disjoint": not overlap(res["units"][a]["interval"][m], res["units"][b_]["interval"][m])}
                row["differ"] = row["edge"]["disjoint"] or row["split"]["disjoint"]
                for m in ("edge", "split"):
                    d = np.array(res["units"][a]["boot"][m]) - np.array(res["units"][b_]["boot"][m]); d = d[~np.isnan(d)]
                    row[m]["diff_point"] = res["units"][a][m] - res["units"][b_][m]
                    row[m]["diff_interval"] = interval(d)
                pairs.append(row)
        res.setdefault("pairs", {})[lang] = pairs
        res.setdefault("language_result", {})[lang] = ("untestable: one hand over the floor" if not pairs else
                                                      "differ" if any(r["differ"] for r in pairs) else "alike")
    res["verdict"] = {"B": res["language_result"]["B"]}
    res["verdict"]["overall"] = ("untestable" if res["language_result"]["B"].startswith("untestable") else
                                  "favored (B only, hand and section confounded)" if res["language_result"]["B"] == "differ" else
                                  "refuted (B only)")
    ex = {}
    sec = {k: [p for p in u.pages] for k, u in UNITS.items()}
    parts = {"2 B bath section": [p for p in sec["2 B"] if info[p]["section"] == "B"], "2 B other sections": [p for p in sec["2 B"] if info[p]["section"] != "B"],
             "1 A herbal": [p for p in sec["1 A"] if info[p]["section"] == "H"], "1 A pharma": [p for p in sec["1 A"] if info[p]["section"] == "P"]}
    for n, (k, ps) in enumerate(parts.items()):
        u = Unit(k, ps, lines, glyph); p = u.point(nmin); b = u.boot([SEED, 100 + n], DRAWS, True, nmin)
        ex[k] = {**p, "interval": {m: interval(v) for m, v in b.items()}, "undefined": undefined(b["split"])}
        print("exploratory", k, p["tokens"], flush=True)
    res["exploratory"] = ex
    (out / "t584.json").write_text(json.dumps(res, indent=1) + "\n"); print("scored", res["verdict"], flush=True)
