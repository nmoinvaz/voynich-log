"""Review the page filter and measure uncertainty from whole-page shuffles."""
import math
import random
import re
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path
from statistics import stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1434_blind as first

DRAWS = 200
SEED = 8


def starts(rows, keep):
    groups = {}
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", row)
        if header:
            groups[header[1]] = header[2]
        loc = re.match(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?>\s*(.*)", row)
        if loc and loc[2] in groups:
            raw = re.sub(r"\[([^\]]*)\]", lambda m:m[1].partition(":")[0], loc[3])
            raw = re.sub(r"<[^>]*>", "", raw.replace("<->", "."))
            raw = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", raw)
            for word in re.split("[.,]", raw):
                if re.fullmatch("[a-z]+", word):
                    yield groups[loc[2]], loc[2], loc[1], first.GLYPH.match(word)[0]
                    break


def collect(rows, lang):
    lines = [r for r in rows if r[0] == lang]
    return [(p, [(r[2],r[3]) for r in group]) for p, group in groupby(lines, key=lambda r:r[1])]


def jackknife(values):
    n = len(values)
    return stdev(values)*(n-1)/math.sqrt(n)


def estimate(pages, draws):
    observed = first.matches(pages)
    n = len(draws)
    sums = Counter()
    for row in draws:
        sums.update(row)
    means = {g:total/n for g, total in sums.items()}
    deficits = first.deficits(observed, means)
    shares = {g:[] for g in deficits}
    for row in draws:
        omitted = {g:(sums[g]-row[g])/(n-1) for g in deficits}
        residuals = first.deficits(observed, omitted)
        denominator = sum(residuals.values())
        for g, value in residuals.items():
            shares[g].append(100*value/denominator)
    for point in first.summary(pages, draws):
        g = point["glyph"]
        se = stdev(row[g] for row in draws)/math.sqrt(n)
        ratio_se = se*point["observed"]/point["expected"]**2 if point["expected"] else ""
        share_se = jackknife(shares[g]) if g in shares else 0
        yield dict(**point, draws=n, se_expected=se, se_ratio=ratio_se, se_share=share_se,
                   missing=deficits.get(g, sum(deficits.values())))


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    summary, pools, detail, changed = [], [], [], []
    historical = {}
    for mode in ("delete", "keep"):
        parsed = list(starts(raw, mode == "keep"))
        if mode == "keep":
            blind = [(g, name, words[0][0]) for g, name, words in first.parse(raw)]
            first.require([(g, loc, c) for g, _, loc, c in parsed] == blind, "parse agreement")
        for lang in "AB":
            groups = collect(parsed, lang)
            pages = []
            pairs = {}
            for page, records in groups:
                if len(records) < 4:
                    continue
                pages.append([c for _, c in records])
                for (a, x), (b, y) in zip(records, records[1:]):
                    if x == y:
                        pairs[a,b] = x
            obs = first.matches(pages)
            first.require(obs["all"] == len(pairs), "pair audit")
            if mode == "delete":
                historical[lang] = pairs
            else:
                old = historical[lang]
                for edge in sorted(old.keys() | pairs.keys()):
                    if old.get(edge) != pairs.get(edge):
                        changed.append(dict(language=lang, left=edge[0], right=edge[1],
                                            delete=old.get(edge,""), keep=pairs.get(edge,"")))
            rng = random.Random(SEED)
            draws = [first.matches(rng.sample(p, len(p)) for p in pages) for _ in range(DRAWS)]
            results = list(estimate(pages, draws))
            summary.extend(dict(braces=mode, language=lang, **row) for row in results)
            glyphs = sorted(first.exact(pages))
            for i, row in enumerate(draws):
                detail.append(dict(braces=mode, language=lang, draw=i+1,
                                   **{g:row[g] for g in glyphs}))
            total = next(r for r in results if r["glyph"] == "all")
            lines = sum(map(len, pages))
            all_pages = [[c for _, c in records] for _, records in groups]
            pools.append(dict(braces=mode, language=lang, before_pages=len(groups),
                              before_lines=sum(map(len, all_pages)),
                              before_observed=first.matches(all_pages)["all"],
                              pages=len(pages), lines=lines, pairs=lines-len(pages),
                              observed=total["observed"], expected=total["expected"],
                              net=total["expected"]-total["observed"], positive=total["missing"]))
    keys = sorted(set().union(*(r.keys() for r in detail))-{"braces","language","draw"})
    first.write(out/"draws.csv", [{k:r.get(k,0) for k in ["braces","language","draw",*keys]}
                                 for r in detail])
    first.write(out/"summary.csv", summary)
    first.write(out/"pools.csv", pools)
    first.write(out/"changed_pairs.csv", changed)


def test(mutate):
    raw = ["<f5r> $L=A", "<f5r.1,@P0> {ch}d", "<f5r.2,+P0> s",
           "<f5r.3,+P0> y", "<f5r.4,+P0> z", "<f6r> $L=A", "<f6r.1,+P0> a"]
    first.require(next(starts(raw, True))[-1] == "ch", "keep")
    first.require(next(starts(raw, False))[-1] == ("ch" if mutate else "d"), "delete")
    grouped = collect(starts(raw, False), "A")
    first.require([p for p, r in grouped if len(r) >= 4] == ["f5r"], "page size")
    first.require(math.isclose(jackknife([2, 3, 4]), 2/math.sqrt(3)), "jackknife")
    toy = ["abab"]
    sims = [first.matches([p]) for p in ["aabb", "abab", "abba", "baab"]]
    rows = {r["glyph"]:r for r in estimate(toy, sims)}
    first.require(rows["a"]["share"] == 50 and rows["a"]["se_share"] > 0, "share")
    first.require(rows["all"]["se_share"] == 0, "normalization")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
