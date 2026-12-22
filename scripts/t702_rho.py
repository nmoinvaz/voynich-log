"""T702. Do line openings pair like neighboring words in a line? Plan: results/t702/plan.md.

Usage: t702_rho.py REPO BIBLES SCRIPTS DL OUTDIR eligible|controls|score|report|fixture [READING|a|b] [--mutate=NAME]
READING is ZL3b or IT2a. Vertical table: T658. Horizontal and junction tables: words 2 onward of each line.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t658_screen as S  # noqa: E402
from t658_screen import CODE, NAME, PAIRS, ROOT, classify, listing, means  # noqa: E402
sys.argv = ARGS

pos = S.pos
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, DRAWS, SIM, FLOOR, LEVEL = 702, 2000, 10000, 5, .05
TRIALS, HIT_A, HIT_B, CUT = 20, 16, 18, .3
SEVEN_NAMES = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
SEVEN = [(CODE[a], CODE[b]) for a, b in SEVEN_NAMES]
CODES = list(CODE.values())
CI = {c: i for i, c in enumerate(CODES)}
IDX = {p: CI[p[0]] * 12 + CI[p[1]] for p in PAIRS}
READINGS = ("ZL3b", "IT2a")


def label(pair):
    return f"{NAME[pair[0]]}>{NAME[pair[1]]}"


def prep(path):
    """[{page, lines}] with each word as (class of first glyph, class of last glyph)."""
    rows, hdr = pos.study.roles.lines_from(path), pos.study.roles.headers(path)
    paras = []
    for lang in "AB":
        for p in pos.study.roles.original.T.build(rows, lang, hdr):
            paras.append(dict(page=p["page"], lines=[[(classify(w[0]), classify(w[-1])) for w in line] for line in p["lines"]]))
    if ["".join(line[0][0] for line in p["lines"]) for p in paras] != S.load(path, False):
        raise ValueError("opening stream differs from T658's loader")
    return paras


def openers(paras):
    return ["".join(line[0][0] for line in p["lines"]) for p in paras]


def domain(line):
    return line if MUTATE == "opener" else line[1:]


def line_tables(line):
    """Observed and exact expected adjacent first-glyph and junction pairs among words 2 onward of one line."""
    ws = domain(line)
    m = len(ws)
    oh, ej_, eh, oj = Counter(), Counter(), Counter(), Counter()
    if m < 2:
        return oh, eh, oj, ej_
    for u, v in zip(ws, ws[1:]):
        oh[u[0], v[0]] += 1
        oj[u[1], v[0]] += 1
    cf, cl, d = Counter(w[0] for w in ws), Counter(w[1] for w in ws), Counter((w[1], w[0]) for w in ws)
    for a, ca in cf.items():
        for b, cb in cf.items():
            eh[a, b] += ca * (cb - (0 if MUTATE == "self" else int(a == b))) / m
    for a, ca in cl.items():
        for b, cb in cf.items():
            ej_[a, b] += (ca * cb - d[a, b]) / m
    return oh, eh, oj, ej_


def horizontal(paras):
    """Per-paragraph [observed, expected] for the first-glyph and junction tables, as 144-vectors."""
    out = np.zeros((len(paras), 4, 144))
    for i, p in enumerate(paras):
        for line in p["lines"]:
            for k, t in enumerate(line_tables(line)):
                for (a, b), v in t.items():
                    out[i, k, CI[a] * 12 + CI[b]] += v
    return out


def vertical(strings, pairs, expected=True):
    """Per-paragraph observed (and T658's exact expected) counts for the listed pairs."""
    obs = np.zeros((len(strings), len(pairs)))
    exp = np.zeros_like(obs)
    for i, s in enumerate(strings):
        c = Counter(zip(s, s[1:]))
        obs[i] = [c[k] for k in pairs]
        if expected:
            m = means([s])
            exp[i] = [float(m[k]) for k in pairs]
    return obs, exp


def by_page(paras, matrix):
    pages = sorted({p["page"] for p in paras})
    where = {g: i for i, g in enumerate(pages)}
    out = np.zeros((len(pages),) + matrix.shape[1:])
    np.add.at(out, [where[p["page"]] for p in paras], matrix)
    return out


def ranks(x):
    u, inv, c = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(c) - (c - 1) / 2)[inv]


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ra, rb = ra - ra.mean(), rb - rb.mean()
    d = math.sqrt(float((ra * ra).sum() * (rb * rb).sum()))
    return float((ra * rb).sum() / d) if d else float("nan")


def rho_interval(vo, ve, ho, he, rng):
    """Spearman rho of the two O/E tables, and its 2,000-draw page-bootstrap percentile interval."""
    point = spearman(vo.sum(0) / ve.sum(0), ho.sum(0) / he.sum(0))
    n, out = len(vo), []
    for _ in range(DRAWS):
        w = np.bincount(rng.integers(0, n, n), minlength=n)
        a, b, c, d = w @ vo, w @ ve, w @ ho, w @ he
        if (b > 0).all() and (d > 0).all():
            out.append(spearman(a / b, c / d))
    lo, hi = np.percentile(out, [2.5, 97.5])
    return dict(rho=point, lo=float(lo), hi=float(hi), above=float(np.mean(np.array(out) > CUT)), draws=len(out))


class Shuffles:
    def __init__(self, paras):
        groups = defaultdict(list)
        for p in paras:
            for line in p["lines"]:
                if len(domain(line)) >= 2:
                    groups[len(domain(line))].append(domain(line))
        self.g = {m: (np.array([[CI[w[0]] for w in ws] for ws in L]), np.array([[CI[w[1]] for w in ws] for ws in L])) for m, L in groups.items()}

    def draw(self, rng):
        h, j = np.zeros(144, int), np.zeros(144, int)
        for f0, l0 in self.g.values():
            perm = rng.random(f0.shape).argsort(axis=1)
            f, l = np.take_along_axis(f0, perm, 1), np.take_along_axis(l0, perm, 1)
            h += np.bincount((f[:, :-1] * 12 + f[:, 1:]).ravel(), minlength=144)
            j += np.bincount((l[:, :-1] * 12 + f[:, 1:]).ravel(), minlength=144)
        return h, j


def fixture():
    S.fixture(False)
    line = [("q", "o"), ("C", "y"), ("q", "X"), ("o", "o"), ("C", "o")]
    oh, eh, oj, ej_ = line_tables(line)
    orders = list(permutations(line[1:]))
    bh, bj = Counter(), Counter()
    for o in orders:
        for u, v in zip(o, o[1:]):
            bh[u[0], v[0]] += 1
            bj[u[1], v[0]] += 1
    for got, want in ((eh, bh), (ej_, bj)):
        for k in set(got) | set(want):
            if abs(got[k] - want[k] / len(orders)) > 1e-9:
                raise ValueError("within-line expectation differs from enumeration")
    if oh != Counter({("C", "q"): 1, ("q", "o"): 1, ("o", "C"): 1}):
        raise ValueError("observed horizontal pairs differ")
    if sum(oh.values()) != 3 or sum(line_tables(line[:1])[1].values()) != 0 or sum(line_tables(line[:2])[1].values()) != 0:
        raise ValueError("short line fixture differs")
    a = np.array([1., 2, 2, 5, 9])
    if list(ranks(a)) != [1, 2.5, 2.5, 4, 5] or abs(spearman(a, a) - 1) > 1e-12 or abs(spearman(a, -a) + 1) > 1e-12:
        raise ValueError("rank fixture differs")
    if abs(spearman(np.array([1., 2, 3, 4]), np.array([2., 1, 4, 3])) - .6) > 1e-12:
        raise ValueError("spearman fixture differs")
    paras = [dict(page="f1r", lines=[line, line[:3]]), dict(page="f1r", lines=[line[:4]]), dict(page="f2r", lines=[line])]
    h = horizontal(paras)
    pg = by_page(paras, h)
    if pg.shape != (2, 4, 144) or not np.allclose(pg.sum(0), h.sum(0)) or not np.allclose(pg[0], h[:2].sum(0)):
        raise ValueError("page aggregation fixture differs")
    with_all = sum(Shuffles(paras).draw(np.random.default_rng(1))[0])
    if with_all != sum(len(domain(l)) - 1 for p in paras for l in p["lines"] if len(domain(l)) >= 2):
        raise ValueError("shuffle bookkeeping differs")


def eligible(path_zl):
    paras = prep(path_zl)
    expected = means(openers(paras))
    if not (ROOT / "plan.md").read_text().endswith(listing(expected) + "\n"):
        raise ValueError("T658 eligibility list changed")
    vert = [k for k in PAIRS if expected[k] >= FLOOR]
    h = horizontal(paras).sum(0)
    hor = [k for k in PAIRS if h[1, IDX[k]] >= FLOOR]
    jun = [k for k in PAIRS if h[3, IDX[k]] >= FLOOR]
    return paras, vert, hor, jun, h


def run_eligible(dl, out):
    fixture()
    paras, vert, hor, jun, h = eligible(dl / "ivtff" / "ZL3b-n.txt")
    rng, sh, n = np.random.default_rng(SEED), Shuffles(paras), 2000
    draws = np.array([np.concatenate(sh.draw(rng)) for _ in range(n)])
    mean, sd = draws.mean(0), draws.std(0)
    bad = []
    for k, (name, pairs) in enumerate((("horizontal", hor), ("junction", jun))):
        for p in pairs:
            e, i = h[1 + 2 * k, IDX[p]], k * 144 + IDX[p]
            if abs(mean[i] - e) > 5 * sd[i] / math.sqrt(n) + 1e-9:
                bad.append((name, label(p), float(e), float(mean[i])))
    if bad:
        raise ValueError(f"simulated within-line mean differs from exact: {bad}")
    both_h = [k for k in vert if k in hor]
    both_j = [k for k in vert if k in jun]
    res = dict(vertical=[list(k) for k in vert], horizontal=[list(k) for k in hor], junction=[list(k) for k in jun],
               vertical_and_horizontal=[list(k) for k in both_h], vertical_and_junction=[list(k) for k in both_j],
               seven_in_both=all(k in both_h for k in SEVEN),
               exact_horizontal={label(k): float(h[1, IDX[k]]) for k in hor}, exact_junction={label(k): float(h[3, IDX[k]]) for k in jun})
    (out / "eligible.json").write_text(json.dumps(res, indent=1))
    print(f"vertical {len(vert)}, horizontal {len(hor)}, junction {len(jun)}, vertical and horizontal {len(both_h)}, vertical and junction {len(both_j)}; "
          f"seven in both {res['seven_in_both']}; simulated means agree", flush=True)


def load_eligible(out):
    e = json.loads((out / "eligible.json").read_text())
    return {k: [tuple(p) for p in v] for k, v in e.items() if isinstance(v, list)}


def columns(pairs):
    return [IDX[p] for p in pairs]


def opening_mi(strings):
    pairs = Counter(e for s in strings for e in zip(s, s[1:]))
    n = sum(pairs.values())
    a, b = Counter(), Counter()
    for (x, y), c in pairs.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())


def sharpen(oh, eh, marg, s):
    """Row pools: marginal weight times (O/E of the horizontal table) to the power s."""
    pools = {}
    for a in CODES:
        row = {b: marg[b] * (((oh[a, b] + .5) / (eh[a, b] + .5)) ** s) for b in CODES if marg[b]}
        pools[a] = row
    return pools


def synthetic(strings, pools, rng):
    out = []
    for s in strings:
        t = [s[0]]
        for _ in s[1:]:
            codes, weights = zip(*pools[t[-1]].items())
            t.append(rng.choices(codes, weights)[0])
        out.append("".join(t))
    return out


def fit_exponent(strings, oh, eh, marg, target):
    lo, hi = 0.0, 8.0
    mi = lambda e: sum(opening_mi(synthetic(strings, sharpen(oh, eh, marg, e), Random(SEED + i))) for i in range(3)) / 3
    if mi(hi) < target:
        return hi, mi(hi)
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mi(mid) < target else (lo, mid)
    return (lo + hi) / 2, mi((lo + hi) / 2)


def run_controls(dl, out, which):
    fixture()
    paras, vert, hor, jun, h = eligible(dl / "ivtff" / "ZL3b-n.txt")
    both = [k for k in vert if k in hor]
    vcol = [vert.index(k) for k in both]
    hcol = columns(both)
    real = openers(paras)
    hp = by_page(paras, horizontal(paras))
    ho, he = hp[:, 0][:, hcol], hp[:, 1][:, hcol]
    ov0, ev0 = vertical(real, vert)
    ev_real = by_page(paras, ev0)[:, vcol]
    rng = np.random.default_rng(SEED)
    res = dict(control=which, pairs=len(both), trials=[])
    if which == "a":
        tot = horizontal(paras).sum(0)
        oh = {(a, b): tot[0, CI[a] * 12 + CI[b]] for a in CODES for b in CODES}
        eh = {(a, b): tot[1, CI[a] * 12 + CI[b]] for a in CODES for b in CODES}
        marg = Counter(c for s in real for c in s[1:])
        target = opening_mi(real)
        expo, mi = fit_exponent(real, oh, eh, marg, target)
        pools = sharpen(oh, eh, marg, expo)
        res.update(target_mi=target, exponent=expo, fitted_mi=mi)
    for trial in range(TRIALS):
        r = Random(SEED * 1000 + trial)
        if which == "a":
            strings = synthetic(real, pools, r)
        else:
            strings = S.pos.study.shuffled(real, r)
        ov, ev = vertical(strings, vert, expected=which == "a")
        vo = by_page(paras, ov)[:, vcol]
        ve = by_page(paras, ev)[:, vcol] if which == "a" else ev_real
        iv = rho_interval(vo, ve, ho, he, rng)
        iv.update(trial=trial + 1, mi=opening_mi(strings))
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


def verdict(iv, seven):
    n = sum(1 for r in seven if r["ratio"] > 1 and r["p"] < LEVEL)
    if iv["lo"] > CUT and n >= 5:
        return "line-like", n
    if iv["lo"] <= 0 <= iv["hi"] and n <= 2:
        return "unlike", n
    return "mixed", n


def run_score(dl, out, name):
    for c in "ab":
        if not (out / f"controls_{c}.json").exists() or not json.loads((out / f"controls_{c}.json").read_text())["pass"]:
            raise SystemExit("control-failed: manuscript scores withheld")
    el = load_eligible(out)
    vert, hor, jun = el["vertical"], el["horizontal"], el["junction"]
    both_h, both_j = el["vertical_and_horizontal"], el["vertical_and_junction"]
    paras = prep(dl / "ivtff" / f"{name}-n.txt")
    ov, ev = vertical(openers(paras), vert)
    ovp, evp, hp = by_page(paras, ov), by_page(paras, ev), by_page(paras, horizontal(paras))
    if name == "ZL3b":
        check_t658(vert, ov.sum(0), ev.sum(0))
    rng = np.random.default_rng(SEED)
    res = dict(reading=name, pages=len(ovp), eligible=dict(vertical=len(vert), horizontal=len(hor), junction=len(jun), both_h=len(both_h), both_j=len(both_j)))
    tabs = {}
    for key, pairs, base in (("horizontal", both_h, 0), ("junction", both_j, 2)):
        vcol = [vert.index(k) for k in pairs]
        hcol = columns(pairs)
        iv = rho_interval(ovp[:, vcol], evp[:, vcol], hp[:, base][:, hcol], hp[:, base + 1][:, hcol], rng)
        iv["pairs"] = len(pairs)
        res[key] = iv
        tabs[key] = {label(k): dict(o=float(hp[:, base].sum(0)[IDX[k]]), e=float(hp[:, base + 1].sum(0)[IDX[k]])) for k in (hor if key == "horizontal" else jun)}
    sh, rng2 = Shuffles(paras), np.random.default_rng(SEED)
    null = np.array([np.concatenate(sh.draw(rng2)) for _ in range(SIM)])
    seven = []
    for k in SEVEN:
        o = hp[:, 0].sum(0)[IDX[k]]
        e = hp[:, 1].sum(0)[IDX[k]]
        p = (1 + int((null[:, IDX[k]] >= o).sum())) / (1 + SIM)
        seven.append(dict(pair=label(k), o=float(o), e=float(e), ratio=float(o / e), p=p))
    res["seven"] = seven
    res["verdict"], res["seven_hits"] = verdict(res["horizontal"], seven)
    res["vertical"] = {label(k): dict(o=float(ov.sum(0)[i]), e=float(ev.sum(0)[i])) for i, k in enumerate(vert)}
    res["tables"] = tabs
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
    print(name, res["verdict"], res["seven_hits"], f"rho {res['horizontal']['rho']:.3f} [{res['horizontal']['lo']:.3f}, {res['horizontal']['hi']:.3f}]", flush=True)


def check_t658(vert, o, e):
    text = (ROOT / "tables.md").read_text().split("## ZL3b")[1] if "## ZL3b" in (ROOT / "tables.md").read_text() else None
    if text is None:
        raise ValueError("T658 tables.md has no ZL3b section")
    seen = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) > 3 and cells[0] in CLASSES and cells[1] in CLASSES:
            seen[(cells[0], cells[1])] = (int(cells[2]), float(cells[3]))
        if line.startswith("## ") and seen:
            break
    for i, k in enumerate(vert):
        want = seen.get((NAME[k[0]], NAME[k[1]]))
        if want is None or int(o[i]) != want[0] or abs(e[i] - want[1]) > 1e-5:
            raise ValueError(f"vertical table differs from T658 for {label(k)}: {(o[i], e[i])} against {want}")


CLASSES = list(CODE)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def lg(o, e):
    return f"{math.log(o / e):.2f}" if o > 0 and e > 0 else "-"


def run_report(out):
    md = ["# T702: do line openings pair like neighboring words in a line?\n"]
    s = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    if "ZL3b" in s:
        z = s["ZL3b"]
        md.append(f"ZL3b verdict: **{z['verdict']}**. Spearman rho {z['horizontal']['rho']:.3f}, 95% page-bootstrap interval {z['horizontal']['lo']:.3f} to {z['horizontal']['hi']:.3f}; "
                  f"{z['seven_hits']} of the seven pairs have horizontal O/E above 1 at p < .05.\n")
    md.append("## Controls\n")
    ca, cb = (json.loads((out / f"controls_{c}.json").read_text()) for c in "ab")
    md.append(f"(a) Synthetic openers from the horizontal table at the manuscript's opening MI ({ca['target_mi']:.4f} nats; fitted exponent {ca['exponent']:.3f}, fitted MI {ca['fitted_mi']:.4f}): "
              f"interval lower bound above .3 in **{ca['passed']} of {TRIALS}** (needs {HIT_A}). (b) Lines shuffled within paragraphs: interval includes 0 in **{cb['passed']} of {TRIALS}** (needs {HIT_B}).\n")
    for c, r in (("a", ca), ("b", cb)):
        md += table(["Trial", "rho", "Lower", "Upper", "Share of draws above .3", "Opening MI", "Passes"],
                    [(t["trial"], f"{t['rho']:.3f}", f"{t['lo']:.3f}", f"{t['hi']:.3f}", f"{t['above']:.3f}", f"{t['mi']:.4f}",
                      ("yes" if t["lo"] > CUT else "no") if c == "a" else ("yes" if t["lo"] <= 0 <= t["hi"] else "no")) for t in r["trials"]]) + [""]
    for n, r in s.items():
        md.append(f"## {n}\n")
        e = r["eligible"]
        md.append(f"Eligible pairs (expected at least {FLOOR} in ZL3b): vertical {e['vertical']}, horizontal {e['horizontal']}, junction {e['junction']}; in both vertical and horizontal {e['both_h']}, in both vertical and junction {e['both_j']}. Pages {r['pages']}.\n")
        md += table(["Table", "Pairs", "rho", "Lower", "Upper", "Share of draws above .3"],
                    [(k, r[k]["pairs"], f"{r[k]['rho']:.3f}", f"{r[k]['lo']:.3f}", f"{r[k]['hi']:.3f}", f"{r[k]['above']:.3f}") for k in ("horizontal", "junction")]) + [""]
        md.append("### The seven pairs, horizontal\n")
        md += table(["Pair", "Observed", "Expected", "O/E", "Raw p"], [(x["pair"], f"{x['o']:.0f}", f"{x['e']:.1f}", f"{x['ratio']:.2f}", f"{x['p']:.4f}") for x in r["seven"]]) + [""]
        md.append("### Every pair: log O/E, vertical, horizontal and junction\n")
        rows = []
        for key, v in r["vertical"].items():
            h, j = r["tables"]["horizontal"].get(key), r["tables"]["junction"].get(key)
            rows.append((key, f"{v['o']:.0f}", f"{v['e']:.1f}", lg(v["o"], v["e"]),
                         *(("-", "-", "-") if h is None else (f"{h['o']:.0f}", f"{h['e']:.1f}", lg(h["o"], h["e"]))),
                         *(("-", "-", "-") if j is None else (f"{j['o']:.0f}", f"{j['e']:.1f}", lg(j["o"], j["e"])))))
        md += table(["Pair", "V obs", "V exp", "V log O/E", "H obs", "H exp", "H log O/E", "J obs", "J exp", "J log O/E"], rows) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t702.md").write_text("\n".join(md) + "\n")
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
