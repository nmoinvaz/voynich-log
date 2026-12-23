"""T1651: counts, forecast, control and score. The rules are in results/t1651/plan.md.

Usage: t1651_run.py counts|forecast|control|score DL OUTDIR
"""
import json, math, random, statistics, sys
from pathlib import Path

import t1632_lib as L
import t1651_lib as T

L.SEED = 1651
K = len(T.VOWELS)
FORECAST, FORECAST_BAR, DRAWS, DRAW_BAR = 2000, .95, 20, 18


def write(out, name, result):
    Path(out, f"{name}.json").write_text(json.dumps(result, indent=1) + "\n")


def stored(out, name):
    return json.loads(Path(out, f"{name}.json").read_text())


def poured(dl, sizes, key):
    body = T.pliny_body if key == "pliny" else T.vulgate_body
    return T.units(body(T.read(dl, T.PLINY if key == "pliny" else T.VULGATE)))


def counts(dl, out):
    sizes = T.voynich_sizes(dl)
    result = dict(inputs=dict(T.SHA), voynich_pages=[list(x) for x in sizes])
    for key in ("pliny", "vulgate"):
        result[key] = dict(units_available=len(poured(dl, sizes, key)), units_poured=T.UNITS, pages=T.PAGES)
    files = T.cremma_files(dl)
    result["cremma"] = {}
    for name, paths in files.items():
        pages = {p.name: len(T.units(T.cremma_page(p))) for p in paths}
        eligible = [n for n in pages.values() if n >= T.MIN_N]
        result["cremma"][name] = dict(files=len(pages), eligible_pages=len(eligible), units_eligible=sum(eligible),
                                      gives_ratio=len(eligible) > 1, pages=pages,
                                      sha256={p.name: T.sha(p) for p in paths})
    write(out, "counts", result)
    for key in ("pliny", "vulgate"):
        print(key, result[key]["units_available"])
    for name, m in result["cremma"].items():
        print(name, m["files"], m["eligible_pages"], m["units_eligible"])


def null99(strata):
    """99th percentile of one stratum's permutation null, drawn as t1632_lib.score draws it."""
    (_, sizes, units, weights, df), = L.usable(strata, K)
    rng, shuffle = random.Random(L.SEED), L.Shuffler(units)
    null = sorted(L.chi2(sizes, shuffle(rng), weights) / df for _ in range(L.PERMS))
    return null[int(L.PERMS * .99)]


def ratio(strata, k=K):
    used = L.usable(strata, k)
    return sum(L.chi2(sizes, units, weights) for _, sizes, units, weights, _ in used) / sum(u[4] for u in used)


def planted_ratios(strata, label, n):
    return [ratio(L.planted(strata, random.Random(f"1651-pliny-{label}-{i}"), K)) for i in range(n)]


def forecast(dl, out):
    sizes = T.voynich_sizes(dl)
    strata = T.pour(poured(dl, sizes, "pliny"), sizes, "pliny")
    bar = null99(strata)
    ratios = planted_ratios(strata, "forecast", FORECAST)
    share = sum(r > bar for r in ratios) / FORECAST
    odds = sum(math.comb(DRAWS, k) * share**k * (1 - share)**(DRAWS - k) for k in range(DRAW_BAR, DRAWS + 1))
    result = dict(null_q99=bar, copies=FORECAST, share_above=share, bar=FORECAST_BAR, met=share >= FORECAST_BAR,
                  chance_of_18_of_20=odds, planted=dict(min=min(ratios), median=statistics.median(ratios),
                                                        max=max(ratios)))
    write(out, "forecast", result)
    print(json.dumps(result))


def control(dl, out):
    before = stored(out, "forecast")
    if not before["met"]:
        raise SystemExit("forecast under its bar: stop")
    sizes = T.voynich_sizes(dl)
    strata = T.pour(poured(dl, sizes, "pliny"), sizes, "pliny")
    bar = null99(strata)
    assert bar == before["null_q99"]
    draws = [dict(draw=i, ratio=r, above=r > bar) for i, r in enumerate(planted_ratios(strata, "pos", DRAWS))]
    hits = sum(d["above"] for d in draws)
    write(out, "control", dict(text="pliny", null_q99=bar, above=hits, bar="at least 18 of 20",
                               met=hits >= DRAW_BAR, draws=draws))
    print("control", hits, "of", DRAWS, "above", bar)


def scored(strata, k=K):
    r = L.score(strata, k=k, keep=True)
    null = sorted(r.pop("null"))
    r.pop("strata")
    r["null_q99"] = null[int(L.PERMS * .99)]
    return r


def merged(found, vowels):
    """Page strata counts for one manuscript."""
    return [((name, "-", "-"), [(page, T.counts_of(f, vowels)) for page, f in pages]) for name, pages in found]


def a_against_rest(strata):
    """The two-category table: a (second in T.VOWELS) against the other four."""
    return [(key, [(page, [c[1], sum(c) - c[1]]) for page, c in pages]) for key, pages in strata]


def verdict(voynich, latin, manuscripts):
    if not manuscripts: return "undecided"
    if voynich > max(latin): return "supported"
    if voynich <= statistics.median(latin): return "refuted"
    return "mixed"


def score(dl, out):
    if not stored(out, "control")["met"]:
        raise SystemExit("control-failed: stop")
    voynich = json.loads((T.ROOT / "results/t1632/score_GC2a.json").read_text())["ratio"]
    sizes = T.voynich_sizes(dl)
    texts, strata = {}, {}
    for key in ("pliny", "vulgate"):
        strata[key] = T.pour(poured(dl, sizes, key), sizes, key)
    found = {name: pages for name, pages in T.cremma(dl).items() if len(pages) > 1}
    for name, pages in found.items():
        strata[name] = merged([(name, pages)], T.VOWELS)
    for name, s in strata.items():
        r = texts[name] = scored(s)
        two = scored(a_against_rest(s), k=2)
        r["a_against_rest"] = {x: two[x] for x in ("ratio", "df", "null_q99", "p")}
        print(name, round(r["ratio"], 4), round(r["null_q99"], 4), r["p"], flush=True)
    assert texts["pliny"]["null_q99"] == stored(out, "control")["null_q99"]
    latin = [r["ratio"] for r in texts.values()]
    together = scored(merged(found.items(), T.VOWELS))
    broken = {name: pages for name, pages in T.cremma(dl, superscript_breaks=True).items() if len(pages) > 1}
    breaks = {name: ratio(merged([(name, pages)], T.VOWELS)) for name, pages in broken.items()}
    other = [texts["pliny"]["ratio"], texts["vulgate"]["ratio"], *breaks.values()]
    result = dict(verdict=verdict(voynich, latin, found), voynich=voynich, latin_count=len(latin),
                  latin_max=max(latin), latin_median=statistics.median(latin),
                  latin_below_voynich=sum(x < voynich for x in latin), texts=texts,
                  not_deciding=dict(cremma_pooled=together, superscript_breaks=dict(
                      ratios=breaks, latin_max=max(other), latin_median=statistics.median(other),
                      verdict=verdict(voynich, other, broken))))
    write(out, "score", result)
    print(result["verdict"], voynich, max(latin), statistics.median(latin))


if __name__ == "__main__":
    mode, dl, out = sys.argv[1:]
    dict(counts=counts, forecast=forecast, control=control, score=score)[mode](dl, out)
