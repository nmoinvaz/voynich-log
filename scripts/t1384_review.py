"""Measure standardized block differences and resample their left pages."""
from collections import Counter, defaultdict
from math import fsum, sqrt
from pathlib import Path
from random import Random
from statistics import stdev
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1384_blind import LAGS, SIZE, UNIT, Page, cli, inventory, page_key, require, save


def pages_from(text, keep):
    headers = {}
    pages = {}
    for line in text.splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*?)>", line)
        if head:
            headers[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", line)
        if not locus:
            continue
        page, marker, body = locus.groups()
        meta = headers.get(page, {})
        if meta.get("L") not in ("A", "B"):
            continue
        body = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body)
        start = marker == "@" or "<%>" in body
        body = re.sub("<[^>]*>", "", body.replace("<->", "."))
        body = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", body)
        words = [tuple(UNIT.findall(w)) for w in re.split("[.,]", body) if re.fullmatch("[a-z]+", w)]
        if not words:
            continue
        if page not in pages:
            pages[page] = Page(page, meta["L"], meta.get("Q", "?"), [])
        elif not start:
            pages[page].words.extend(words)
    return list(pages.values())


def features(words):
    def frequent(items, cap):
        counts = Counter(items)
        return sorted(counts, key=lambda item: -counts[item])[:cap]

    symbols = frequent((g for w in words for g in w), 14)
    specs = [("first", 8, lambda w: w[0]), ("last", 6, lambda w: w[-1]),
             ("prefix", 8, lambda w: w[:2] if len(w) >= 2 else None),
             ("suffix", 8, lambda w: w[-2:] if len(w) >= 2 else None),
             ("type", 10, lambda w: w)]
    keys = [("fraction", g) for g in symbols]
    funcs = [lambda w, g=g: w.count(g)/len(w) for g in symbols]
    for label, cap, field in specs:
        for x in frequent((field(w) for w in words if field(w) is not None), cap):
            keys.append((label, ".".join(x) if isinstance(x, tuple) else x))
            funcs.append(lambda w, field=field, x=x: int(field(w) == x))
    keys.append(("length", "units"))
    funcs.append(len)
    return keys, {w: tuple(f(w) for f in funcs) for w in dict.fromkeys(words)}


def normalize(pages):
    # Tail tokens enter the layout moments even though only full blocks are paired.
    words = [w for page in pages for w in page.words]
    keys, raw = features(words)
    freq = Counter(words)
    n = len(words)
    means = [fsum(freq[w]*row[i] for w, row in raw.items())/n for i in range(len(keys))]
    variances = [fsum(freq[w]*(row[i]-m)**2 for w, row in raw.items())/n
                 for i, m in enumerate(means)]
    scales = [sqrt(v or 1) for v in variances]
    normalized = {w: tuple((x-m)/s for x, m, s in zip(row, means, scales))
                  for w, row in raw.items()}
    return normalized, [(*key, m, v) for key, m, v in zip(keys, means, variances)]


def moments(rows):
    columns = list(zip(*rows))
    centers = tuple(fsum(col)/len(col) for col in columns)
    spread = fsum((x-m)**2 for col, m in zip(columns, centers) for x in col)/len(rows)
    return centers, spread


def compare(a, b):
    # Decompose the pooled variance into within-block and between-block terms.
    squared = fsum((u-v)**2 for u, v in zip(a[0], b[0]))
    expected = (2*(a[1]+b[1])+squared)/(2*SIZE-1)
    return squared, expected


def edges(pages, blocks):
    for k in LAGS:
        for i, (a, b) in enumerate(zip(pages, pages[k:])):
            pairs = [compare(x, y) for x in blocks[a.name] for y in blocks[b.name]]
            obs, exp = map(fsum, zip(*pairs))
            ratios = [x/y for x, y in pairs if y]
            yield (i, k, "same" if a.quire == b.quire else "cross", a.name, b.name,
                   len(pairs), obs, exp, fsum(ratios), len(ratios))


def pool(rows):
    by = defaultdict(list)
    for i, k, group, left, right, n, obs, exp, ratio, valid in rows:
        by[group, k].append((n, obs, exp, ratio, valid))
    pooled = {}
    for key, values in by.items():
        count, o, e, ratios, valid = zip(*values)
        pooled[key] = (len(values), sum(count), fsum(o), fsum(e),
                       fsum(o)/fsum(e), fsum(ratios)/sum(valid))
    return pooled


def resample(rows, n, draws=300):
    # The pair stays intact and moves with its lower-index endpoint.
    cells = {(i, k): (o, e) for i, k, group, a, b, count, o, e, *_ in rows if group == "same"}
    matrix = [(*cells.get((i, 1), (0, 0)), *cells.get((i, 8), (0, 0))) for i in range(n)]
    rng = Random(12)
    vals = []
    for j in range(draws):
        sample = [rng.choice(matrix) for _ in range(n)]
        a, b, c, d = map(fsum, zip(*sample))
        if b and d:
            vals.append((j+1, a/b, c/d, c/d-a/b))
    return vals


def quantiles(draws):
    sorted_g = sorted(x[-1] for x in draws)
    n = len(sorted_g)
    require(n > 1, "insufficient bootstrap draws")
    rng = Random(1384)
    for p in (.025, .975):
        i = int(n*p)
        # A beta order statistic mapped through the empirical CDF samples a bootstrap quantile.
        draws_q = [sorted_g[min(n-1, int(n*rng.betavariate(i+1, n-i)))] for _ in range(10000)]
        yield i, sorted_g[i], stdev(draws_q)


def call(control, g, lower, gap1, gap2):
    if not control:
        return "no verdict (control failed)"
    if g >= .10 and lower > 0:
        return "smooth"
    if abs(g) < .05 and max(gap1, gap2) >= .10:
        return "steps"
    return "undecided"


def run(data, out):
    source = (data/"ZL3b-n.txt").read_text(encoding="utf-8")
    for tag in ("keep", "discard"):
        loaded = pages_from(source, tag == "keep")
        outdir = out/tag
        page_rows, header_rows, feature_rows, pairs, means, draws, summary = ([] for _ in range(7))
        for lg in "AB":
            raw = [p for p in loaded if p.lang == lg]
            header_rows.extend((lg, q, n) for q, n in sorted(Counter(p.quire for p in raw).items()))
            pages = [p for p in raw if p.count()]
            page_rows.extend(inventory(raw))
            vectors, details = normalize(pages)
            feature_rows.extend((lg, *r) for r in details)
            blocks = {p.name: [moments([vectors[w] for w in p.words[j:j+SIZE]])
                               for j in range(0, p.count()*SIZE, SIZE)] for p in pages}
            rows = list(edges(pages, blocks))
            pairs.extend((lg, *row) for row in rows)
            totals = pool(rows)
            sorted_totals = pool(edges(sorted(pages, key=page_key), blocks))
            for key, value in sorted(totals.items()):
                means.append((lg, *key, *value, sorted_totals[key][1], sorted_totals[key][4]))
            dist = {key: values[4] for key, values in totals.items()}
            g = dist["same", 8]-dist["same", 1]
            gaps = [dist["cross", k]-dist["same", k] for k in LAGS]
            samples = resample(rows, len(pages))
            draws.extend((lg, *r) for r in samples)
            low, high = quantiles(samples)
            verdict = call(lg == "B", g, low[1], *gaps[:2])
            summary.append((lg, len(raw), len(pages), sum(len(p.words) for p in pages),
                            sum(p.count() for p in pages), len(details), g, *gaps, len(samples),
                            *low, *high, verdict))
            print(tag, *summary[-1])
        save(outdir, "quires", "layout quire pages", header_rows)
        save(outdir, "pages", "layout index page quire numeric_order words blocks tail digest", page_rows)
        save(outdir, "features", "layout kind units mean variance", feature_rows)
        save(outdir, "pairs", "layout left_index_zero k group left right n obs exp ratio_sum valid", pairs)
        save(outdir, "means", "layout group k page_pairs n obs exp D mean_of_ratios numeric_n numeric_D", means)
        save(outdir, "bootstrap", "layout draw same1 same8 G", draws)
        save(outdir, "summary", "layout headers pages words blocks features G gap1 gap2 gap4 gap8 draws "
             "lo_index lower lower_se hi_index upper upper_se call", summary)


def verify(mutate):
    sample = ("<f9r> <! $Q=X $L=B>\n<f9r.1,+P0> a.a\n<f9r.2,+P0> {c}h.o<~>y<$>\n"
              "<f9r.3,+P0> k\n<f9r.4,*P0> <%>f.t")
    require(pages_from(sample, True)[0].words == [("ch",), ("o", "y"), ("k",)], "line selection")
    require(pages_from(sample, False)[0].words[0] == ("h",), "brace deletion")
    low = moments([(0,)]*SIZE)
    high = moments([(2,)]*SIZE)
    mixed = moments([(0,), (2,)]*(SIZE//2))
    require(compare(low, high) == (4, 4/47) and compare(low, mixed) == (1, 3/47), "variance")
    rows = [(0, 1, "same", "a", "b", 1, 4, 1, 4, 1),
            (1, 1, "same", "b", "c", 1, 4, 3, 4/3, 1),
            (0, 8, "same", "a", "i", 1, 5, 1, 5, 1)]
    require(pool(rows)["same", 1][4] == (8/3 if mutate else 2), "ratio of totals")
    require(all(r[3] == 5-r[1] for r in resample(rows, 9, 20)), "paired resampling")
    require(call(False, .2, .1, .4, .4).startswith("no verdict"), "control gate")
    require(call(True, .1, .001, .3, .1) == "smooth" and call(True, .04, -.1, 0, .1) == "steps",
            "decision boundary")


if __name__ == "__main__":
    cli(run, verify)
