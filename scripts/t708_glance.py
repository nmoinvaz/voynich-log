"""T708. Do words straight above each other pair like line openers? Plan: results/t708/plan.md.

Usage: t708_glance.py REPO BIBLES SCRIPTS DL OUTDIR fixture|eligible|controls|score|report [a|b|c|READING] [--mutate=NAME]
READING is ZL3b or IT2a. Mid-line table: T358's d = 0 pairs (non-first word under the word straight above it).
Opener table: T658's, through T702's code. Strata and null: T358 and T357.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t702_rho as R  # noqa: E402
import t705_break as B  # noqa: E402
import t658_screen as S  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t357_null_audit import collect  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, TRIALS, FLOOR, LEVEL, OPEN_P = 708, 10000, 20, 5, .05, .2
HIT_A, HIT_B, HIT_C, CUT, RATIO = 16, 18, 16, .3, 1.37
CODES, CI, PAIRS = R.CODES, R.CI, S.PAIRS
ALL = [(a, b) for a in CODES for b in CODES]
READINGS = ("ZL3b", "IT2a")


def idx(k):
    return CI[k[0]] * 12 + CI[k[1]]


def label(k):
    return R.label(k)


def midline_rows(L, seed=0):
    """(stratum, class of upper word's first glyph, class of lower word's first glyph) for T358's d = 0 pairs."""
    return [(k, S.classify(u[0]), S.classify(w[0])) for k, u, w in collect(L, Random(seed))["d0"]]


def mid_matrices(by, pageidx):
    n_pages = len(pageidx)
    O, E = np.zeros((n_pages, 144)), np.zeros((n_pages, 144))
    for key, (a, b) in by.items():
        i = pageidx[key[0] if MUTATE != "pagesum" else "all"]
        n, ca, cb = len(a), Counter(a), Counter(b)
        for x, cx in ca.items():
            for y, cy in cb.items():
                E[i, CI[x] * 12 + CI[y]] += cx * cy / n
        for (x, y), c in Counter(zip(a, b)).items():
            O[i, CI[x] * 12 + CI[y]] += c
    return O, E


def open_matrices(paras, pageidx):
    strings = R.openers(paras)
    ov, ev = R.vertical(strings, ALL)
    O, E = np.zeros((len(pageidx), 144)), np.zeros((len(pageidx), 144))
    for p, o, e in zip(paras, ov, ev):
        O[pageidx[p["page"]]] += [o[j] for j in range(144)]
        E[pageidx[p["page"]]] += [e[j] for j in range(144)]
    return O, E


def pair_mi(rows):
    c = Counter((a, b) for _, a, b in rows)
    n = sum(c.values())
    pa, pb = Counter(), Counter()
    for (a, b), v in c.items():
        pa[a] += v
        pb[b] += v
    return sum(v / n * math.log(v * n / (pa[a] * pb[b])) for (a, b), v in c.items())


def rows_by_page(rows):
    return sorted({k[0] for k, _, _ in rows})


def fixture():
    S.fixture(False)
    R.fixture()
    L = [("A", "f1r", [("q", "o"), ("ch", "y"), ("d",)], [False] * 3, True, False),
         ("A", "f1r", [("y",), ("o",), ("d", "a"), ("s",)], [False] * 4, False, False),
         ("A", "f1r", [("ch",), ("q",)], [False] * 2, False, True)]
    rows = midline_rows(L)
    if not rows or any(k[0] != "f1r" for k, _, _ in rows) or any(a not in CODES or b not in CODES for _, a, b in rows):
        raise ValueError(f"mid-line row fixture differs: {rows}")
    pageidx = {"f1r": 0, "f2r": 1, "all": 2}
    by = B.strata([(("f1r", 0, 0), "y", "q"), (("f1r", 0, 0), "o", "o"), (("f1r", 0, 0), "d", "q"), (("f2r", 1, 1), "q", "C"), (("f2r", 1, 1), "y", "d")])
    O, E = mid_matrices(by, pageidx)
    from itertools import permutations
    want = np.zeros(144)
    for k, (a, b) in by.items():
        if k[0] != "f1r":
            continue
        orders = list(permutations(b))
        for o in orders:
            for x, y in zip(a, o):
                want[CI[x] * 12 + CI[y]] += 1 / len(orders)
    if not np.allclose(E[0], want) or O[0].sum() != 3 or E[1].sum() != 2 or O[2].sum() != 0:
        raise ValueError("mid-line matrix fixture differs from enumeration")
    if abs(pair_mi([(0, "q", "o"), (0, "q", "o"), (0, "y", "d"), (0, "y", "d")]) - math.log(2)) > 1e-12:
        raise ValueError("MI fixture differs")
    rng = Random(2)
    t0 = B.total(by)
    text, ok = plant(by, t0 + 2 + (1 if MUTATE == "xplant" else 0), rng)
    B.check_plant(by, text)
    if not ok or B.total(text) != t0 + 2:
        raise ValueError("plant fixture differs")
    if any(a == b for a, b in PAIRS):
        raise ValueError("diagonal pair inside T658's pair list")


def load_eligible(out):
    return json.loads((out / "eligible.json").read_text())


def pairs_of(e, key):
    return [tuple(p) for p in e[key]]


def prepare(dl, name):
    path = dl / "ivtff" / f"{name}-n.txt"
    L = lines(path)
    paras = R.prep(path)
    hdr = S.pos.study.roles.headers(path)
    by = B.strata(midline_rows(L))
    pages = sorted({p["page"] for p in paras} | {k[0] for k in by})
    if MUTATE == "pagesum":
        pages = pages + ["all"]
    lang = {g: hdr[g].get("L") for g in pages if g in hdr}
    return dict(path=path, L=L, paras=paras, by=by, pages=pages, pageidx={g: i for i, g in enumerate(pages)}, lang=lang, hdr=hdr)


def run_eligible(dl, out):
    fixture()
    d = prepare(dl, "ZL3b")
    strings = R.openers(d["paras"])
    exp_open = S.means(strings)
    blind = S.means(S.load(d["path"]))
    if not (S.ROOT / "plan.md").read_text().endswith(S.listing(blind) + "\n"):
        raise ValueError("T658 eligibility list changed")
    vert = [k for k in PAIRS if blind[k] >= FLOOR]
    O, E = mid_matrices(d["by"], d["pageidx"])
    em = E.sum(0)
    mid = [k for k in PAIRS if em[idx(k)] >= FLOOR]
    diag = [(c, c) for c in CODES if exp_open[c, c] >= FLOOR and em[idx((c, c))] >= FLOOR]
    both = [k for k in vert if k in mid]
    res = dict(vertical=vert, midline=mid, shared=both, diagonal=diag, seven_in_both=all(k in both for k in R.SEVEN),
               rows=sum(len(a) for a, _ in d["by"].values()), strata=len(d["by"]), pages=len(d["pages"]),
               seven_expected=float(sum(em[idx(k)] for k in R.SEVEN)), opener_mi=R.opening_mi(strings), midline_mi=pair_mi(midline_rows(d["L"])))
    res = {k: ([list(p) for p in v] if k in ("vertical", "midline", "shared", "diagonal") else v) for k, v in res.items()}
    (out / "eligible.json").write_text(json.dumps(res, indent=1))
    print({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}, flush=True)


def sharpen(open_o, open_e, marg, s):
    pools = {}
    for a in CODES:
        pools[a] = ([b for b in CODES if marg[b]], [marg[b] * (((open_o[idx((a, b))] + .5) / (open_e[idx((a, b))] + .5)) ** s) for b in CODES if marg[b]])
    return pools


def synth_rows(rows, pools, rng):
    return [(k, a, rng.choices(*pools[a])[0]) for k, a, _ in rows]


def fit_exponent(rows, open_o, open_e, marg, target):
    mi = lambda s: sum(pair_mi(synth_rows(rows, sharpen(open_o, open_e, marg, s), Random(SEED + i))) for i in range(3)) / 3
    lo, hi = 0.0, 8.0
    if mi(hi) < target:
        return hi, mi(hi)
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mi(mid) < target else (lo, mid)
    return (lo + hi) / 2, mi((lo + hi) / 2)


def interval(d, e, by, open_mats, key="shared", pages=None):
    O, E = mid_matrices(by, d["pageidx"])
    cols = [idx(k) for k in pairs_of(e, key)]
    ov, ev = open_mats
    return R.rho_interval(ov[:, cols], ev[:, cols], O[:, cols], E[:, cols], np.random.default_rng(SEED)), (O, E)


def plant(by, goal, rng):
    """T705's plant, with cached swap lists per stratum: swaps of lower classes inside a stratum that raise the seven-pair total."""
    by = {k: (list(a), list(b)) for k, (a, b) in by.items()}
    keys = list(by)
    have = B.total(by)
    cache = {}

    def swaps(k):
        out = {1: [], 2: []}
        for i, j, g in B.gains(*by[k]):
            out[g].append((i, j))
        return out

    for k in keys:
        cache[k] = swaps(k)
    while have < goal:
        room = goal - have
        weights = [len(cache[k][1]) + (len(cache[k][2]) if room >= 2 else 0) for k in keys]
        tot = sum(weights)
        if not tot:
            return by, False
        pick = rng.randrange(tot)
        for k, w in zip(keys, weights):
            if pick < w:
                break
            pick -= w
        pool = [(1, x) for x in cache[k][1]] + ([(2, x) for x in cache[k][2]] if room >= 2 else [])
        g, (i, j) = pool[pick]
        b = by[k][1]
        b[i], b[j] = b[j], b[i]
        cache[k] = swaps(k)
        have += g
    return by, True


def run_controls(dl, out, which):
    fixture()
    e = load_eligible(out)
    d = prepare(dl, "ZL3b")
    om = open_matrices(d["paras"], d["pageidx"])
    rows0 = [(k, a, b) for k, (aa, bb) in d["by"].items() for a, b in zip(aa, bb)]
    res = dict(control=which, trials=[])
    if which == "a":
        marg = Counter(b for _, _, b in rows0)
        target = e["opener_mi"]
        oo, oe = om[0].sum(0), om[1].sum(0)
        s, mi = fit_exponent(rows0, oo, oe, marg, target)
        pools = sharpen(oo, oe, marg, s)
        res.update(target_mi=target, exponent=s, fitted_mi=mi, real_midline_mi=e["midline_mi"])
    if which == "c":
        by = d["by"]
        rng = Random(SEED)
        ex = sum(B.expected(by))
        null = B.null_of(by, rng)
        mean = sum(null) / DRAWS
        sd = (sum((x - mean) ** 2 for x in null) / DRAWS) ** .5
        if abs(mean - ex) > 4 * sd / DRAWS ** .5 + 1e-9:
            raise ValueError(f"null mean {mean} differs from exact {ex}")
        target = int(ex * RATIO + .5) + (1 if MUTATE == "xplant" else 0)
        cut = next(x for x in range(len(rows0) + 1) if B.T.tail(null, x) < LEVEL)
        done = found = false = 0
        for t in range(TRIALS):
            fresh = B.exchanged(by, rng)
            false += B.T.tail(null, B.total(fresh)) < LEVEL
            text, ok = plant(fresh, target, rng)
            B.check_plant(fresh, text)
            hit = bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
            done += ok
            found += hit
            res["trials"].append(dict(trial=t + 1, completed=bool(ok), planted=B.total(text), detected=hit))
            print("c", res["trials"][-1], flush=True)
        res.update(expected=ex, null_mean=mean, null_sd=sd, target=target, cut=cut, completed=done, passed=found, false=false, **{"pass": found >= HIT_C})
        (out / "controls_c.json").write_text(json.dumps(res, indent=1))
        print("c", found, "of", TRIALS, "pass" if found >= HIT_C else "FAIL", flush=True)
        return
    for t in range(TRIALS):
        r = Random(SEED * 1000 + t)
        if which == "a":
            rows = synth_rows(rows0, pools, r)
            by = B.strata(rows)
        else:
            L2 = []
            for l in d["L"]:
                ws = list(l[2])
                r.shuffle(ws)
                L2.append((l[0], l[1], ws, l[3], l[4], l[5]))
            by = B.strata(midline_rows(L2, t))
        iv, _ = interval(d, e, by, om)
        iv.update(trial=t + 1, rows=sum(len(a) for a, _ in by.values()), mi=pair_mi([(k, a, b) for k, (aa, bb) in by.items() for a, b in zip(aa, bb)]))
        res["trials"].append(iv)
        print(which, iv, flush=True)
    if which == "a":
        res["passed"] = sum(t["lo"] > CUT for t in res["trials"])
        res["pass"] = res["passed"] >= HIT_A
    else:
        res["passed"] = sum(t["lo"] <= 0 <= t["hi"] for t in res["trials"])
        res["pass"] = res["passed"] >= HIT_B
    (out / f"controls_{which}.json").write_text(json.dumps(res, indent=1))
    print(which, res["passed"], "of", TRIALS, "pass" if res["pass"] else "FAIL", flush=True)


def subset(d, lang):
    pages = [g for g in d["pages"] if d["lang"].get(g) == lang]
    idx_ = [d["pageidx"][g] for g in pages]
    return idx_


def verdict(iv, p):
    if iv["lo"] > CUT and p < LEVEL:
        return "general glance"
    if iv["lo"] <= 0 <= iv["hi"] and p > OPEN_P:
        return "opener habit"
    return "mixed"


def run_score(dl, out, name):
    for c in "abc":
        f = out / f"controls_{c}.json"
        if not f.exists() or not json.loads(f.read_text())["pass"]:
            raise SystemExit("control-failed: manuscript scores withheld")
    e = load_eligible(out)
    d = prepare(dl, name)
    ov, ev = open_matrices(d["paras"], d["pageidx"])
    O, E = mid_matrices(d["by"], d["pageidx"])
    if name == "ZL3b":
        o658 = Counter(e_ for s in R.openers(d["paras"]) for e_ in zip(s, s[1:]))
        got = [o658[k] for k in R.SEVEN]
        if got != [94, 114, 130, 119, 75, 63, 52]:
            raise ValueError(f"opener counts differ from T658: {got}")
    res = dict(reading=name, rows=sum(len(a) for a, _ in d["by"].values()), pages=len(d["pages"]))

    def rho(key_pairs, rows_mask=None, floor_both=False):
        pairs = key_pairs
        mask = np.ones(len(d["pages"]), bool) if rows_mask is None else rows_mask
        if floor_both:
            pairs = [k for k in pairs if ev[mask][:, idx(k)].sum() >= FLOOR and E[mask][:, idx(k)].sum() >= FLOOR]
        cols = [idx(k) for k in pairs]
        iv = R.rho_interval(ov[mask][:, cols], ev[mask][:, cols], O[mask][:, cols], E[mask][:, cols], np.random.default_rng(SEED))
        iv["pairs"] = len(pairs)
        return iv

    shared, diag = pairs_of(e, "shared"), pairs_of(e, "diagonal")
    res["rho_left_out"] = rho(shared)
    res["rho_kept"] = rho(shared + diag)
    for lang in "AB":
        m = np.array([d["lang"].get(g) == lang for g in d["pages"]])
        res[f"rho_{lang}"] = rho(shared, m, True)
    by = d["by"]
    obs = B.total(by)
    ex = sum(B.expected(by))
    null = B.null_of(by, Random(SEED))
    res["seven"] = dict(total=obs, expected=ex, p=B.T.tail(null, obs), counts=B.counts(by), exp_by_pair=B.expected(by))
    for lang in "AB":
        sub = {k: v for k, v in by.items() if d["lang"].get(k[0]) == lang}
        o, x = B.total(sub), sum(B.expected(sub))
        res[f"seven_{lang}"] = dict(total=o, expected=x, p=B.T.tail(B.null_of(sub, Random(SEED)), o))
    res["verdict"] = verdict(res["rho_left_out"], res["seven"]["p"])
    res["opener"] = {label(k): dict(o=float(ov.sum(0)[idx(k)]), e=float(ev.sum(0)[idx(k)])) for k in pairs_of(e, "vertical")}
    res["midline"] = {label(k): dict(o=float(O.sum(0)[idx(k)]), e=float(E.sum(0)[idx(k)])) for k in pairs_of(e, "midline")}
    res["diagonal"] = {label(k): dict(open=dict(o=float(ov.sum(0)[idx(k)]), e=float(ev.sum(0)[idx(k)])), mid=dict(o=float(O.sum(0)[idx(k)]), e=float(E.sum(0)[idx(k)]))) for k in diag}
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
    i = res["rho_left_out"]
    print(name, res["verdict"], f"rho {i['rho']:.3f} [{i['lo']:.3f}, {i['hi']:.3f}]", res["seven"]["total"], round(ex, 1), res["seven"]["p"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def lg(o, e):
    return f"{math.log(o / e):.2f}" if o > 0 and e > 0 else "-"


def run_report(out):
    md = ["# T708: do words straight above each other pair like line openers?\n"]
    s = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    if "ZL3b" in s:
        z = s["ZL3b"]
        i = z["rho_left_out"]
        md.append(f"ZL3b verdict: **{z['verdict']}**. Spearman rho {i['rho']:.3f} over {i['pairs']} pairs, 95% page-bootstrap interval {i['lo']:.3f} to {i['hi']:.3f}; "
                  f"seven-pair total {z['seven']['total']} against {z['seven']['expected']:.1f} expected (O/E {z['seven']['total'] / z['seven']['expected']:.2f}, p {z['seven']['p']:.4f}).\n")
    e = load_eligible(out)
    md.append(f"Eligible pairs on ZL3b (expected at least {FLOOR}): opener {len(e['vertical'])}, mid-line {len(e['midline'])}, shared {len(e['shared'])}, same-glyph pairs eligible in both {len(e['diagonal'])}. "
              f"{e['rows']} mid-line pairs in {e['strata']} strata on {e['pages']} pages. Opening MI {e['opener_mi']:.4f} nats; real mid-line MI {e['midline_mi']:.4f}.\n")
    md.append("## Controls\n")
    c = {k: json.loads((out / f"controls_{k}.json").read_text()) for k in "abc"}
    md.append(f"(a) Synthetic mid-line lower words from the opener table at the opening MI ({c['a']['target_mi']:.4f}; fitted exponent {c['a']['exponent']:.3f}, fitted MI {c['a']['fitted_mi']:.4f}): "
              f"lower bound above .3 in **{c['a']['passed']} of {TRIALS}** (needs {HIT_A}). (b) Words shuffled within lines: interval includes 0 in **{c['b']['passed']} of {TRIALS}** (needs {HIT_B}). "
              f"(c) Seven pairs planted at 1.37 (total {c['c']['target']}, cut {c['c']['cut']}, exact E {c['c']['expected']:.1f}): detected **{c['c']['passed']} of {TRIALS}** (needs {HIT_C}), false positives {c['c']['false']} of {TRIALS}.\n")
    for k in "ab":
        md += table(["Trial", "rho", "Lower", "Upper", "Share above .3", "Pairs", "MI"],
                    [(t["trial"], f"{t['rho']:.3f}", f"{t['lo']:.3f}", f"{t['hi']:.3f}", f"{t['above']:.3f}", t["rows"], f"{t['mi']:.4f}") for t in c[k]["trials"]]) + [""]
    for n, z in s.items():
        md.append(f"## {n}\n")
        md += table(["Statistic", "Pairs", "rho", "Lower", "Upper"],
                    [(lab, z[k]["pairs"], f"{z[k]['rho']:.3f}", f"{z[k]['lo']:.3f}", f"{z[k]['hi']:.3f}")
                     for lab, k in (("Same-glyph pairs left out (primary)", "rho_left_out"), ("Same-glyph pairs kept", "rho_kept"), ("Currier A", "rho_A"), ("Currier B", "rho_B"))]) + [""]
        md += table(["Seven-pair total", "Observed", "Expected", "O/E", "p"],
                    [(lab, z[k]["total"], f"{z[k]['expected']:.1f}", f"{z[k]['total'] / z[k]['expected']:.2f}", f"{z[k]['p']:.4f}")
                     for lab, k in (("A and B", "seven"), ("A", "seven_A"), ("B", "seven_B"))]) + [""]
        md.append("### The seven pairs, mid-line\n")
        md += table(["Pair", "Observed", "Expected", "O/E"], [(f"{a}>{b}", c_, f"{x:.1f}", f"{c_ / x:.2f}" if x else "-")
                                                           for (a, b), c_, x in zip(R.SEVEN_NAMES, z["seven"]["counts"], z["seven"]["exp_by_pair"])]) + [""]
        md.append("### Every pair: log O/E, opener and mid-line\n")
        rows = []
        for k, v in z["opener"].items():
            m = z["midline"].get(k)
            rows.append((k, f"{v['o']:.0f}", f"{v['e']:.1f}", lg(v["o"], v["e"]), *(("-", "-", "-") if m is None else (f"{m['o']:.0f}", f"{m['e']:.1f}", lg(m["o"], m["e"])))))
        md += table(["Pair", "Opener obs", "Opener exp", "Opener log O/E", "Mid obs", "Mid exp", "Mid log O/E"], rows) + [""]
        md.append("### Same-glyph pairs\n")
        md += table(["Class", "Opener obs", "Opener exp", "Opener log O/E", "Mid obs", "Mid exp", "Mid log O/E"],
                    [(k, f"{v['open']['o']:.0f}", f"{v['open']['e']:.1f}", lg(v["open"]["o"], v["open"]["e"]), f"{v['mid']['o']:.0f}", f"{v['mid']['e']:.1f}", lg(v["mid"]["o"], v["mid"]["e"]))
                     for k, v in z["diagonal"].items()]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t708.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "eligible":
        run_eligible(dl, out)
    elif phase == "controls":
        run_controls(dl, out, rest[0])
    elif phase == "score":
        run_score(dl, out, rest[0])
    else:
        run_report(out)
