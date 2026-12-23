"""Independent recount of T1632. Usage: t1649_recount.py <dl> <outdir> [--perms N]"""
import hashlib
import itertools
import json
import math
import operator
import random
import re
import sys
import time
from pathlib import Path

VOWELS = "eoay"
UNIT = re.compile(r"(?:ch|sh)([eoay])")
HEADER = re.compile(r"^<(f[A-Za-z0-9]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[A-Za-z0-9]+)\.[^,>]+,[^A-Za-z0-9]([A-Za-z0-9]+)[^>]*>(.*)$")
PERMS = 10000
DRAWS = 20
EXTRA = 2000
RESAMPLES = 10000
SHIFT = 0.05
HASHES = {
    "GC2a-n.txt": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}


def read_checked(path):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != HASHES[path.name]:
        sys.exit(f"hash mismatch: {path.name} {digest}")
    return data.decode("utf-8")


def tokens_of(text, table):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    for token in re.split(r"[.,\s]+", text):
        if not token:
            continue
        if table is None:
            yield re.sub(r"@\d+;", "?", token)
        else:
            yield "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", token))


def load(path, table):
    """Return page headers and each page's vowels, in file order."""
    headers, units = {}, {}
    for line in read_checked(path).splitlines():
        if line.startswith("#") or not line.strip():
            continue
        head = HEADER.match(line)
        if head:
            headers[head[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", head[2]))
            units.setdefault(head[1], [])
            continue
        locus = LOCUS.match(line)
        if not locus:
            sys.exit(f"unread line in {path.name}: {line[:60]}")
        page, kind, text = locus.groups()
        if not kind.startswith("P"):
            continue
        for token in tokens_of(text, table):
            units[page].extend(UNIT.findall(token))
    return headers, units


def stratify(headers, units, keep):
    eligible = {}
    for page, vowels in units.items():
        codes = [VOWELS.index(v) for v in vowels if v in keep]
        if len(codes) >= 20:
            key = tuple(headers[page].get(k, "?") for k in "ILH")
            eligible.setdefault(key, []).append((page, codes))
    strata = []
    for key in sorted(eligible):
        pages = eligible[key]
        if len(pages) < 2:
            continue
        ends = list(itertools.accumulate(len(c) for _, c in pages))
        strata.append({
            "key": key,
            "pages": [p for p, _ in pages],
            "spans": list(zip([0] + ends[:-1], ends)),
            "codes": bytes(c for _, codes in pages for c in codes),
        })
    singles = sorted(" ".join(k) for k, v in eligible.items() if len(v) == 1)
    return strata, sum(len(v) for v in eligible.values()), singles


class Margins:
    """The parts of one stratum's chi-square that a permutation leaves alone."""

    def __init__(self, codes, spans):
        self.spans = [(s, e, 1.0 / (e - s)) for s, e in spans]
        self.total = len(codes)
        self.weights = [(v, self.total / codes.count(v)) for v in range(4) if codes.count(v)]
        self.df = (len(spans) - 1) * (len(self.weights) - 1)

    def chi2(self, codes):
        count = codes.count
        out = 0.0
        for v, weight in self.weights:
            part = 0.0
            for s, e, inv in self.spans:
                c = count(v, s, e)
                part += c * c * inv
            out += weight * part
        return out - self.total


def permutation_test(strata, copies):
    """copies[c][s] is the codes of stratum s in copy c. Copy 0 is the manuscript."""
    margins = [[Margins(codes, st["spans"]) for codes, st in zip(copy, strata)] for copy in copies]
    observed = [[m.chi2(codes) for m, codes in zip(ms, copy)] for ms, copy in zip(margins, copies)]
    sums = [[0.0] * PERMS for _ in copies]
    stratum_hits = [0] * len(strata)
    rng = random.Random(1632)
    orders = [list(range(len(st["codes"]))) for st in strata]
    for b in range(PERMS):
        for s, st in enumerate(strata):
            order = orders[s]
            order[:] = range(len(order))
            rng.shuffle(order)
            take = operator.itemgetter(*order)
            for c, copy in enumerate(copies):
                value = margins[c][s].chi2(bytes(take(copy[s])))
                sums[c][b] += value
                if c == 0 and value >= observed[0][s] - 1e-9:
                    stratum_hits[s] += 1
    return margins, observed, sums, stratum_hits


def summarize(margins, observed):
    df = sum(m.df for m in margins)
    chi2 = sum(observed)
    return {"chi2": chi2, "df": df, "ratio": chi2 / df}


def quantile_with_se(ordered, k, q):
    d = round(math.sqrt(len(ordered) * q * (1 - q)))
    hi = min(k - 1 + d, len(ordered) - 1)
    lo = max(k - 1 - d, 0)
    return ordered[k - 1], (ordered[hi] - ordered[lo]) / 2


def planted(strata, rng):
    copy = []
    for st in strata:
        codes = st["codes"]
        share = [codes.count(v) / len(codes) for v in range(4)]
        q = share[0]
        low, high = q - SHIFT, q + SHIFT
        if low < 0:
            low, high = 0.0, 2 * SHIFT
        if high > 1:
            low, high = 1 - 2 * SHIFT, 1.0
        mixes = []
        for e_share in (low, high):
            mix = [e_share] + [p * (1 - e_share) / (1 - q) for p in share[1:]]
            mixes.append(list(itertools.accumulate(mix)))
        out = bytearray()
        for s, e in st["spans"]:
            cum = mixes[0] if rng.random() < 0.5 else mixes[1]
            out.extend(rng.choices(range(4), cum_weights=cum, k=e - s))
        copy.append(bytes(out))
    return copy


def permuted(strata, rng):
    copy = []
    for st in strata:
        codes = list(st["codes"])
        rng.shuffle(codes)
        copy.append(bytes(codes))
    return copy


def ratio_of(strata, copy):
    margins = [Margins(codes, st["spans"]) for codes, st in zip(copy, strata)]
    return sum(m.chi2(c) for m, c in zip(margins, copy)) / sum(m.df for m in margins)


def extreme_se(strata, name, kind, make):
    values = [ratio_of(strata, make(strata, random.Random(f"t1649-{name}-se-{kind}-{i}")))
              for i in range(EXTRA)]
    rng = random.Random(f"t1649-{name}-boot-{kind}")
    lows, highs = [], []
    for _ in range(RESAMPLES):
        sample = rng.choices(values, k=DRAWS)
        lows.append(min(sample))
        highs.append(max(sample))
    return {"se_low": sd(lows), "se_high": sd(highs), "median": sorted(values)[EXTRA // 2]}


def sd(values):
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def page_pairs(strata, kind):
    where = {page: (s, i) for s, st in enumerate(strata) for i, page in enumerate(st["pages"])}
    shares = []
    for st in strata:
        rows = []
        for s, e in st["spans"]:
            rows.append(tuple(st["codes"].count(v, s, e) / (e - s) for v in range(4)))
        shares.append(rows)
    pairs = []
    for page, (s, i) in where.items():
        m = re.fullmatch(r"f(\d+)([rv])", page)
        if not m:
            continue
        leaf = int(m[1])
        if kind == "leaf" and m[2] == "r":
            other = f"f{leaf}v"
        elif kind == "facing" and m[2] == "v":
            other = f"f{leaf + 1}r"
        else:
            continue
        if other in where and where[other][0] == s:
            pairs.append((s, i, where[other][1]))

    def mean_distance(table):
        total = 0.0
        for s, i, j in pairs:
            total += sum(abs(a - b) for a, b in zip(table[s][i], table[s][j])) / 2
        return total / len(pairs)

    seen = mean_distance(shares)
    rng = random.Random(1632)
    work = [list(rows) for rows in shares]
    means = []
    for _ in range(PERMS):
        for s, rows in enumerate(shares):
            work[s][:] = rows
            rng.shuffle(work[s])
        means.append(mean_distance(work))
    hits = sum(m <= seen + 1e-12 for m in means)
    return {"pairs": len(pairs), "distance": seen, "random": sum(means) / PERMS,
            "random_se": sd(means) / math.sqrt(PERMS), "hits": hits, "p": (1 + hits) / (PERMS + 1)}


def recount(name, headers, units):
    started = time.monotonic()

    def note(text):
        print(f"{name} {time.monotonic() - started:7.1f}s {text}", file=sys.stderr, flush=True)

    strata, eligible, singles = stratify(headers, units, VOWELS)
    real = [st["codes"] for st in strata]
    plants = [planted(strata, random.Random(f"t1649-{name}-pos-{d}")) for d in range(DRAWS)]
    nulls = [permuted(strata, random.Random(f"t1649-{name}-neg-{d}")) for d in range(DRAWS)]
    note("permutations: manuscript and planted draws")
    margins, observed, sums, stratum_hits = permutation_test(strata, [real] + plants)
    out = {"eligible": eligible, "pages": sum(len(st["pages"]) for st in strata),
           "units": sum(len(c) for c in real), "one_page_strata": singles}
    out.update(summarize(margins[0], observed[0]))
    df = out["df"]
    ordered = sorted(v / df for v in sums[0])
    hits = sum(v >= out["chi2"] - 1e-9 for v in sums[0])
    median, median_se = quantile_with_se(ordered, PERMS // 2, 0.5)
    p99, p99_se = quantile_with_se(ordered, PERMS * 99 // 100, 0.99)
    top = ordered[-101]
    out.update({"hits": hits, "p": (1 + hits) / (PERMS + 1), "null_median": median,
                "null_median_se": median_se, "null_p99": p99, "null_p99_se": p99_se,
                "null_max": ordered[-1],
                "null_max_se": 1.2825 * sum(v - top for v in ordered[-100:]) / 100})
    out["strata"] = [{
        "key": " ".join(st["key"]), "pages": len(st["pages"]), "units": len(st["codes"]),
        "ratio": obs / m.df, "hits": h, "p": (1 + h) / (PERMS + 1),
    } for st, m, obs, h in zip(strata, margins[0], observed[0], stratum_hits)]

    out["positive"] = []
    for c in range(1, DRAWS + 1):
        row = summarize(margins[c], observed[c])
        row["p"] = (1 + sum(v >= row["chi2"] - 1e-9 for v in sums[c])) / (PERMS + 1)
        out["positive"].append(row)
    out["negative"] = []
    for copy in nulls:
        ms = [Margins(codes, st["spans"]) for codes, st in zip(copy, strata)]
        row = summarize(ms, [m.chi2(c) for m, c in zip(ms, copy)])
        row["p"] = (1 + sum(v >= row["chi2"] - 1e-9 for v in sums[0])) / (PERMS + 1)
        out["negative"].append(row)

    note("extra draws for the range standard errors")
    out["positive_se"] = extreme_se(strata, name, "pos", planted)
    out["negative_se"] = extreme_se(strata, name, "neg", permuted)
    note("page pairs")
    out["leaf"] = page_pairs(strata, "leaf")
    out["facing"] = page_pairs(strata, "facing")

    note("e and o only")
    eo, _, _ = stratify(headers, units, "eo")
    margins, observed, sums, _ = permutation_test(eo, [[st["codes"] for st in eo]])
    row = summarize(margins[0], observed[0])
    row["pages"] = sum(len(st["pages"]) for st in eo)
    row["units"] = sum(len(st["codes"]) for st in eo)
    row["hits"] = sum(v >= row["chi2"] - 1e-9 for v in sums[0])
    row["p"] = (1 + row["hits"]) / (PERMS + 1)
    out["eo"] = row
    note("done")
    return out


def main():
    global PERMS
    if "--perms" in sys.argv:
        PERMS = int(sys.argv[sys.argv.index("--perms") + 1])
    dl, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    root = Path(__file__).resolve().parent.parent
    table = json.loads(read_checked(root / "results/t442/t442b_tables.json"))["GC"]
    outdir.mkdir(parents=True, exist_ok=True)
    seen = {}
    for name, filename, tab in (("GC2a", "GC2a-n.txt", table), ("ZL3b", "ZL3b-n.txt", None)):
        headers, units = load(dl / "ivtff" / filename, tab)
        seen[name] = headers
        result = recount(name, headers, units)
        (outdir / f"recount_{name}.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    pages = sorted(set(seen["GC2a"]) | set(seen["ZL3b"]))
    agree = {"pages": len(pages)}
    for field in sorted({k for h in seen.values() for v in h.values() for k in v}):
        agree[field] = [p for p in pages
                        if seen["GC2a"].get(p, {}).get(field) != seen["ZL3b"].get(p, {}).get(field)]
    (outdir / "headers.json").write_text(json.dumps(agree, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
