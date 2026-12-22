"""T777. Are word endings chosen with the next word in view? Plan: results/t777/plan.md.

Usage: t777_junction.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|report [ZL3b|IT2a]
No phase reads the ending of a word on a paragraph's first line.
"""
import json
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t774_jump as J  # noqa: E402  (T760's lines, T762's words as written, T418a's paragraphs)

H, W, T, check, table = J.H, J.W, J.T, J.check, J.table
OUT, PHASE, REST = J.OUT, J.PHASE, J.REST
SEED, COPIES, BOOT, HITS, FITS = 777, 20, 2000, 16, 100
NEEDS = (1, 5)  # times a word's body must be seen on later lines; the first is the filed reading
READINGS = ("ZL3b", "IT2a")
TRUTHS = ("forward only", "both ends")


def pairs(path):
    """First-line pairs without their endings, later-line pairs with them, and the drop counts."""
    rows, written = H.marked(path), W.loader("written")(path)
    check([(r[0], r[1]) for r in rows] == [(x[0], x[1]) for x in written], "the two readers disagree on the lines")
    first, later, dropped = [], [], Counter()
    for para in T.paragraphs(rows):
        if not rows[para[0]][4]:
            dropped["lines in paragraphs with no mark"] += len(para)
            continue
        for k, i in enumerate(para):
            lang, page, words, gaps = written[i][:4]
            for a, b, gap in zip(words, words[1:], gaps[1:]):
                if gap:
                    dropped["drawing gap between"] += 1
                elif len(a) < 2:
                    dropped["one-glyph word"] += 1
                elif "?" in a or b[0] == "?":
                    dropped["unreadable"] += 1
                elif k:
                    later.append((lang, page, tuple(a[:-1]), b[0], a[-1]))
                else:
                    first.append((lang, page, tuple(a[:-1]), b[0]))
    return first, later, dict(dropped)


def model(first, later, need):
    """Each usable first-line pair's ending odds, given its body and the next word's first glyph, under each model.

    both ends: P(e | body) P(s | e). forward only: the same divided by Z_e, the first-line tilt of e's
    followers. filed: P(e | body) alone.
    """
    endings = sorted({u[4] for u in later})
    at = {e: i for i, e in enumerate(endings)}
    pages, odds, fit = [], {"forward only": [], "both ends": [], "filed": []}, {}
    for lang in "AB":
        lat = [u for u in later if u[0] == lang]
        starts = sorted({u[3] for u in lat})
        col = {s: i for i, s in enumerate(starts)}
        count = np.zeros((len(endings), len(starts)))
        bodies = defaultdict(lambda: np.zeros(len(endings)))
        for _, _, body, s, e in lat:
            count[at[e], col[s]] += 1
            bodies[body][at[e]] += 1
        base = count.sum(0) / count.sum()
        follow = (count + base) / (count.sum(1, keepdims=True) + 1)
        use = [u for u in first if u[0] == lang and u[2] in bodies and bodies[u[2]].sum() >= need and u[3] in col]
        if not use:
            continue
        prior = np.array([bodies[u[2]] / bodies[u[2]].sum() for u in use])
        seen = np.array([col[u[3]] for u in use])
        obs = np.bincount(seen, minlength=len(starts)).astype(float)
        tilt = np.ones(len(starts))
        for _ in range(FITS):
            made = tilt * ((prior.sum(0) / (follow @ tilt)) @ follow)
            tilt *= np.divide(obs, made, out=np.zeros_like(obs), where=made > 0)
        z = follow @ tilt
        made = tilt * ((prior.sum(0) / z) @ follow)
        both = prior * follow[:, seen].T
        both /= both.sum(1, keepdims=True)
        fwd = both / z
        fwd /= fwd.sum(1, keepdims=True)
        pages += [u[1] for u in use]
        odds["both ends"].append(both)
        odds["forward only"].append(fwd)
        odds["filed"].append(prior)
        later_share = count.sum(0) / count.sum()
        fit[lang] = dict(used=len(use), miss=float(np.abs(made - obs).max()),
                         starts={s: [float(obs[i] / obs.sum()), float(later_share[i])] for s, i in col.items()})
    return endings, pages, {k: np.concatenate(v) for k, v in odds.items()}, fit


def share(seen, zero, one):
    """How much of the shift from zero to one the seen ending counts make."""
    d = one - zero
    return ((seen - zero) * d).sum(-1) / (d * d).sum(-1)


def by_page(index, n, rows):
    out = np.zeros((n, rows.shape[1]))
    np.add.at(out, index, rows)
    return out


def resamples(n, rng):
    """How often each page appears in each bootstrap draw."""
    out = np.zeros((BOOT, n))
    for row in out:
        for i in rng.choices(range(n), k=n):
            row[i] += 1
    return out


def draw(odds, rng):
    """One ending per unit from its odds, as a one-hot row."""
    cum = np.cumsum(odds, axis=1)
    pick = (cum < np.array([rng.random() for _ in range(len(odds))])[:, None] * cum[:, -1:]).sum(1)
    out = np.zeros(odds.shape)
    out[np.arange(len(odds)), pick] = 1
    return out


def call(low, high):
    if low > 0 and low <= 1 <= high:
        return "both ends"
    if low <= 0 <= high and high < 1:
        return "forward only"
    return "mixed"


def gate_one(pages, odds, rng):
    names = sorted(set(pages))
    index = np.array([names.index(p) for p in pages])
    weights = resamples(len(names), rng)
    pooled = {k: by_page(index, len(names), v) for k, v in odds.items()}
    total = {k: v.sum(0) for k, v in pooled.items()}
    d = total["both ends"] - total["forward only"]
    res = dict(pages=len(names), units=len(pages), norm=float(np.sqrt(d @ d)), se={}, plants={})
    gap = (odds["both ends"] - odds["forward only"]) ** 2
    res["filed_forward"] = float(share(total["forward only"], total["filed"], total["both ends"]))
    for truth in TRUTHS:
        p = odds[truth]
        res.setdefault("best_se", {})[truth] = float(np.divide(gap, p, out=np.zeros_like(p), where=p > 0).sum() ** -.5)
        res["se"][truth] = float(np.sqrt((p @ d ** 2 - (p @ d) ** 2).sum()) / (d @ d))
        plants = []
        for _ in range(COPIES):
            seen = by_page(index, len(names), draw(p, rng))
            row = {}
            for name, zero in (("s", "forward only"), ("filed", "filed")):
                s = float(share(seen.sum(0), total[zero], total["both ends"]))
                boot = share(weights @ seen, weights @ pooled[zero], weights @ pooled["both ends"])
                low, high = (float(x) for x in np.quantile(boot, (.005, .995)))
                row[name] = dict(s=s, low=low, high=high, call=call(low, high))
            plants.append(row)
        res["plants"][truth] = plants
    check(all(np.isfinite([res["se"][t], *(r[k][x] for r in res["plants"][t] for k in ("s", "filed")
                                          for x in ("s", "low", "high"))]).all() for t in TRUTHS), "a value is not finite")
    res["told"] = {t: sum(r["s"]["call"] == t for r in res["plants"][t]) for t in TRUTHS}
    res["testable"] = all(v >= HITS for v in res["told"].values())
    return res


def run_gate(out, reading):
    fixture()
    first, later, dropped = pairs(T.data(reading))
    res = dict(reading=reading, first_pairs=len(first), later_pairs=len(later), dropped=dropped,
               languages=dict(sorted(Counter(u[0] for u in first).items())), needs={})
    for need in NEEDS:
        endings, pages, odds, fit = model(first, later, need)
        g = gate_one(pages, odds, Random(SEED))
        d = (odds["both ends"] - odds["forward only"]).sum(0) / len(pages)
        g["shift"] = {endings[i]: float(100 * d[i]) for i in np.argsort(-np.abs(d))[:6]}
        g["fit"] = fit
        res["needs"][str(need)] = g
        print(reading, "body seen", need, "best se", {t: round(v, 2) for t, v in g["best_se"].items()}, "units", g["units"], "of", len(first), "se",
              {t: round(v, 2) for t, v in g["se"].items()}, "told", g["told"],
              "testable" if g["testable"] else "untestable", flush=True)
    (out / f"gate_{reading}.json").write_text(json.dumps(res, indent=1) + "\n")


def mean(values):
    return sum(values) / len(values)


def run_report(out):
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in READINGS}
    ok = all(g["needs"][str(NEEDS[0])]["testable"] for g in gates.values())
    check(not ok, "the gate passed, so the endings have to be scored, which this script does not do")
    top = max(abs(v) for g in gates.values() for x in g["needs"].values() for v in x["shift"].values())
    md = ["# T777: are word endings chosen with the next word in view?\n",
          f"**Untestable.** On paragraph first lines the two models' predicted ending shares differ by {top:.2f} "
          "points at most, too little to tell them apart. No first-line pair's ending was counted.\n", "## Units\n"]
    drops = sorted({k for g in gates.values() for k in g["dropped"]})
    md += table(["Count", *READINGS], [
        ["First-line pairs", *(g["first_pairs"] for g in gates.values())],
        ["in language A / B", *(f"{g['languages']['A']} / {g['languages']['B']}" for g in gates.values())],
        ["Later-line pairs", *(g["later_pairs"] for g in gates.values())],
        *[[f"Dropped: {k}", *(g["dropped"].get(k, 0) for g in gates.values())] for k in drops],
        *[[f"Used, body seen {n}+ times on later lines", *(g["needs"][str(n)]["units"] for g in gates.values())]
          for n in NEEDS]])
    md += ["\n## The first-line shift in next words\n",
           "Share of used pairs whose second word starts with the glyph, body seen once or more. The six largest "
           "moves in each language.\n"]
    rows = []
    for n, g in gates.items():
        for lang, fit in g["needs"]["1"]["fit"].items():
            top = sorted(fit["starts"].items(), key=lambda kv: -abs(kv[1][0] - kv[1][1]))[:6]
            rows += [[n, lang, s, f"{100 * a:.1f}%", f"{100 * b:.1f}%", f"{100 * (a - b):+.1f}"] for s, (a, b) in top]
    md += table(["Reading", "Language", "Next word starts", "First lines", "Later lines", "Points"], rows)
    md += ["\n## The predicted shift in endings\n", "Both-ends share minus forward-only share, in points.\n"]
    rows = [[n, need, ", ".join(f"{e} {v:+.2f}" for e, v in g["needs"][str(need)]["shift"].items())]
            for n, g in gates.items() for need in NEEDS]
    md += table(["Reading", "Body seen", "Six largest"], rows)
    md += ["\n## Gate\n",
           f"{COPIES} planted copies under each model, endings drawn given each pair's real body and next first glyph. "
           f"A copy is told apart when the verdict rule returns its own model. {HITS} of {COPIES} are needed under "
           "both models.\n"]
    rows = []
    for n, g in gates.items():
        for need in NEEDS:
            x = g["needs"][str(need)]
            for t in TRUTHS:
                s = [r["s"] for r in x["plants"][t]]
                rows.append([n, need, t, f"{x['se'][t]:.2f}", f"{mean([r['s'] for r in s]):+.2f}",
                             f"{min(r['s'] for r in s):+.1f} to {max(r['s'] for r in s):+.1f}",
                             f"±{mean([(r['high'] - r['low']) / 2 for r in s]):.1f}",
                             f"{x['told'][t]} of {COPIES}"])
    md += table(["Reading", "Body seen", "Planted", "SE of s", "Mean s", "Range of s", "99% half-width", "Told apart"],
                rows)
    md += ["\n## No statistic would do better\n",
           "The smallest standard error of s that any unbiased statistic could reach on these pairs, from the "
           "Fisher information of the two models' odds. The models sit 1 apart, and the gate needs a standard error "
           "of about 0.29: 80% of copies inside a 99% interval.\n"]
    md += table(["Reading", "Body seen", "Forward only true", "Both ends true"],
                [[n, need, *(f"{g['needs'][str(need)]['best_se'][t]:.2f}" for t in TRUTHS)]
                 for n, g in gates.items() for need in NEEDS])
    md += ["\n## The filed statistic\n",
           "As filed, forward only was P(ending \\| body), without the next word's first glyph. It reads well above 0 "
           "when forward only is true. The expected value is exact, and the means are over the planted copies.\n"]
    rows = [[n, need, f"{g['needs'][str(need)]['filed_forward']:+.2f}",
             *(f"{mean([r['filed']['s'] for r in g['needs'][str(need)]['plants'][t]]):+.2f}" for t in TRUTHS)]
            for n, g in gates.items() for need in NEEDS]
    md += table(["Reading", "Body seen", "Expected, forward only true", "Mean, forward only planted",
                 "Mean, both ends planted"], rows)
    md += ["\n## Not run\n", "- The score: the gate failed.",
           "- The control on line-final words: it needs first-line endings.", "\n![plants](t777.svg)"]
    (out / "t777.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


TOY = """<f1r>    <! $L=A>
<f1r.1,@P0>    <%>pchor.ol.y.dal<->shedy.?ol.qo
<f1r.2,+P0>    qokeedy.dy<$>
<f2r>    <! $L=B>
<f2r.1,+P0>    ol.dy
<f2r.2,+P0>    qol.dy<$>
"""


def fixture():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "toy.txt"
        path.write_text(TOY, encoding="utf-8")
        first, later, dropped = pairs(path)
    got = [(u[0], u[1], "".join(u[2]), u[3]) for u in first]
    check(got == [("A", "f1r", "pcho", "o"), ("A", "f1r", "o", "y")], f"first-line pairs {got}")
    check(all(len(u) == 4 for u in first), "a first-line pair kept its ending")
    got = [(u[0], "".join(u[2]), u[3], u[4]) for u in later]
    check(got == [("A", "qokeed", "d", "y")], f"later pairs {got}")
    check(dropped == {"drawing gap between": 1, "one-glyph word": 1, "unreadable": 2,
                      "lines in paragraphs with no mark": 2}, f"dropped {dropped}")

    # y is mostly followed by o and r by q; first lines bring far more q
    later = [("A", "p", ("x",), s, e) for e, s, n in (("y", "o", 90), ("y", "q", 10), ("r", "o", 10), ("r", "q", 90))
             for _ in range(n)] + [("A", "p", ("x",), "d", "y")]  # d starts no first-line second word
    first = [("A", f"p{i % 20}", ("x",), "o" if i % 20 < 3 else "q") for i in range(2000)]
    endings, pages, odds, fit = model(first, later, 1)
    check(endings == ["r", "y"] and len(pages) == 2000 and fit["A"]["miss"] < 1e-6, f"toy model {endings} {fit}")
    check(all(np.allclose(v.sum(1), 1) for v in odds.values()), "odds do not sum to one")
    r = {k: v[:, 0].mean() for k, v in odds.items()}
    check(abs(r["filed"] - .5) < .01 and r["both ends"] > .7, f"toy shares {r}")
    check(abs(r["forward only"] - .5) < .01, f"forward only moves the endings {r}")
    total = {k: v.sum(0) for k, v in odds.items()}
    for zero, one in (("forward only", "both ends"), ("filed", "both ends")):
        check(abs(share(total[zero], total[zero], total[one])) < 1e-9, "share at zero")
        check(abs(share(total[one], total[zero], total[one]) - 1) < 1e-9, "share at one")
    g = gate_one(pages, odds, Random(SEED))
    check(g["testable"], f"the gate cannot pass a large planted shift {g['told']}")
    got = [call(*x) for x in ((.5, 1.5), (-.5, .5), (-1, 2), (.2, .8), (1.2, 2))]
    check(got == ["both ends", "forward only", "mixed", "mixed", "mixed"], f"calls {got}")
    check((SEED, COPIES, BOOT, HITS, NEEDS) == (777, 20, 2000, 16, (1, 5)), "constants")


if __name__ == "__main__":
    out = Path(OUT).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if PHASE == "fixture":
        fixture()
        print("fixture ok")
    elif PHASE == "gate":
        run_gate(out, REST[6])
    else:
        run_report(out)
