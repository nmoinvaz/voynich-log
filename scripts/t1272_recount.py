"""Recount of T742 from results/t742/plan.md and results/t1272/plan.md.

usage: python3.14 -I -B t1272_recount.py IVTFF_DIR TABLES_JSON OUT_JSON [plan]

Parse steps follow T742's code (see unstated.csv); "plan" gives the first pass under plan.md.
"""
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter

SEED = 742
NULL_DRAWS = 10000
BOOT_DRAWS = 2000
BOOT_REPEATS = 50
GATE_TRIALS = 1000
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
PAIR_SET = frozenset(PAIRS)
BENCH = {"cth": "t", "ckh": "k", "cph": "p", "cfh": "f"}
EIGHT = ["y", "o", "d", "s", "q", "ch", "sh", "other"]
NATIVE = {"FG2a": "FG", "CD2a": "CD", "GC2a": "GC"}
EVA = ("ZL3b", "IT2a")
PLAN = dict.fromkeys(("at_starts", "no_fros", "tilde_joins", "edge_gaps", "word_before_gap"), False)
REVIEWED = dict.fromkeys(PLAN, True)

HEADER = re.compile(r"^<(f[^.>,]+)>\s*(?:<!(.*)>)?\s*$")
LOCUS = re.compile(r"^<(f[^.>,]+)\.([^,>]+),([^>])(\w)([^>]*)>\s*(.*)$")


def parse(path, conv):
    pages, lines = {}, []
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.rstrip("\r\n")
            if raw.startswith("#") or not raw:
                continue
            m = HEADER.match(raw)
            if m:
                lang = re.search(r"\$L=(\w)", m.group(2) or "")
                pages[m.group(1)] = lang.group(1) if lang else None
                continue
            m = LOCUS.match(raw)
            if not m:
                raise ValueError(f"{path}: cannot parse {raw[:60]!r}")
            if m.group(4) != "P" or (conv["no_fros"] and not re.fullmatch(r"f\d+[rv]\d?", m.group(1))):
                continue
            lines.append(make_line(m.group(1), m.group(2), m.group(3), m.group(6), conv))
    return pages, lines


def make_line(page, num, indicator, text, conv):
    start, end = "<%>" in text or (conv["at_starts"] and indicator == "@"), "<$>" in text
    text = text.replace("<->", "\x00").replace("<~>", "" if conv["tilde_joins"] else ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    tokens, gaps = [], []
    for i, segment in enumerate(text.split("\x00")):
        if i:
            gaps.append(len(tokens))
        tokens += [t for t in re.split(r"[.,\s]+", segment) if t]
    return {"page": page, "num": num, "id": f"{page}.{num}", "start": start, "end": end,
            "tokens": tokens, "gaps": gaps}


def eva_class(glyphs):
    for bench, gallows in BENCH.items():
        if glyphs.startswith(bench):
            return gallows
    if glyphs.startswith(("ch", "sh")):
        return glyphs[:2]
    return glyphs[0] if glyphs[0] in "yodsqtkpf" else "other"


def first_unit(token, reading):
    code = re.match(r"@\d+;", token)
    if code:
        return code.group(0)
    if reading == "FG2a" and token[:2] in ("DZ", "HZ", "PZ", "FZ"):
        return token[:2]
    return token[0]


def token_class(token, reading, tables):
    """class of the token's first glyph, or None when the token cannot open a line"""
    if reading in EVA:
        return eva_class(token) if re.fullmatch(r"[a-z]+", token) else None
    unit = first_unit(token, reading)
    value = tables[NATIVE[reading]].get(unit)
    if unit == "?" or unit.startswith("@") or value is None or value.startswith("?"):
        return None
    return eva_class(value)


def opener(tokens, reading, tables):
    for index, token in enumerate(tokens):
        cls = token_class(token, reading, tables)
        if cls is not None:
            return index, cls, token
    return None


def continuing(pages, items):
    """(page, upper value, lower value) for continuing pairs of the (line, value) list"""
    rows = []
    for (above, up), (below, low) in zip(items, items[1:]):
        if (above["page"] == below["page"] and pages.get(below["page"]) in ("A", "B")
                and not below["start"] and not above["end"]):
            rows.append((below["page"], up, low))
    return rows


def margin_rows(pages, lines, reading, tables):
    items, stats = [], Counter()
    units = Counter()
    for line in lines:
        found = opener(line["tokens"], reading, tables)
        if pages.get(line["page"]) in ("A", "B"):
            stats["paragraph_lines_ab"] += 1
            if found is None:
                stats["no_opener"] += 1
            else:
                stats["skipped_first_token"] += found[0] > 0
                if reading not in EVA:
                    units[first_unit(found[2], reading)] += 1
        if found is not None:
            items.append((line, found[1]))
    return continuing(pages, items), dict(stats), dict(units)


def post_rows(pages, lines, tables, conv):
    items = []
    for line in lines:
        value = None
        for gap in line["gaps"]:
            if conv["word_before_gap"] and opener(line["tokens"][:gap], "ZL3b", tables) is None:
                continue
            found = opener(line["tokens"][gap:], "ZL3b", tables)
            value = found[1] if found else None
            break
        items.append((line, value))
    return [row for row in continuing(pages, items) if row[1] is not None and row[2] is not None]


def by_page(rows):
    groups = {}
    for page, up, low in rows:
        ups, lows = groups.setdefault(page, ([], []))
        ups.append(up)
        lows.append(low)
    return list(groups.values())


def page_counts(groups):
    observed, expected = [], []
    for ups, lows in groups:
        up_count, low_count = Counter(ups), Counter(lows)
        observed.append(sum((a, b) in PAIR_SET for a, b in zip(ups, lows)))
        expected.append(sum(up_count[a] * low_count[b] for a, b in PAIRS) / len(ups))
    return observed, expected


def per_pair(groups):
    out = {}
    for a, b in PAIRS:
        observed = sum(sum(1 for u, v in zip(ups, lows) if u == a and v == b)
                       for ups, lows in groups)
        expected = math.fsum(ups.count(a) * lows.count(b) / len(ups) for ups, lows in groups)
        out[f"{a}>{b}"] = [observed, expected]
    return out


def shuffled_total(groups, rng):
    total, shuffled = 0, []
    for ups, lows in groups:
        lows = lows[:]
        rng.shuffle(lows)
        shuffled.append(lows)
        total += sum(map(PAIR_SET.__contains__, zip(ups, lows)))
    return total, shuffled


def percentile(ordered, q):
    pos = (len(ordered) - 1) * q
    low = math.floor(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def mean_sd(values):
    mean = math.fsum(values) / len(values)
    return mean, math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))


def bootstrap(observed, expected):
    rng = random.Random(SEED)
    indices = range(len(observed))
    lows, highs = [], []
    for _ in range(BOOT_REPEATS):
        draws = []
        for _ in range(BOOT_DRAWS):
            pick = rng.choices(indices, k=len(observed))
            draws.append(sum(map(observed.__getitem__, pick))
                         / sum(map(expected.__getitem__, pick)))
        draws.sort()
        lows.append(percentile(draws, 0.025))
        highs.append(percentile(draws, 0.975))
    return mean_sd(lows), mean_sd(highs)


def plant(groups, lows, total, target, rng):
    sizes = [len(ups) for ups, _ in groups]
    row_page = [p for p, size in enumerate(sizes) for _ in range(size)]
    row_index = [i for size in sizes for i in range(size)]

    def gain(p, i, j):
        ups, cur = groups[p][0], lows[p]
        return (((ups[i], cur[j]) in PAIR_SET) + ((ups[j], cur[i]) in PAIR_SET)
                - ((ups[i], cur[i]) in PAIR_SET) - ((ups[j], cur[j]) in PAIR_SET))

    failures = 0
    while total < target:
        r = rng.randrange(len(row_page))
        p, i = row_page[r], row_index[r]
        j = rng.randrange(sizes[p])
        g = gain(p, i, j)
        if g <= 0 or total + g > target:
            failures += 1
            if failures < 5000:
                continue
            valid = [(p, i, j) for p, size in enumerate(sizes) for i in range(size)
                     for j in range(i + 1, size) if 0 < gain(p, i, j) <= target - total]
            if not valid:
                break
            p, i, j = rng.choice(valid)
            g = gain(p, i, j)
        lows[p][i], lows[p][j] = lows[p][j], lows[p][i]
        total += g
        failures = 0
    return total


def null_cut(null):
    """smallest total whose inclusive upper tail is under .05"""
    histogram = Counter(null)
    tail, cut = 0, max(null) + 1
    for value in range(max(null), min(null) - 1, -1):
        tail += histogram[value]
        if (1 + tail) / (len(null) + 1) >= 0.05:
            break
        cut = value
    return cut


def score(rows):
    groups = by_page(rows)
    observed, expected = page_counts(groups)
    total, mean_expected = sum(observed), math.fsum(expected)
    n = len(rows)

    rng = random.Random(SEED)
    null = [shuffled_total(groups, rng)[0] for _ in range(NULL_DRAWS)]
    null_mean, null_sd = mean_sd(null)
    p = (1 + sum(v >= total for v in null)) / (NULL_DRAWS + 1)
    cut = null_cut(null)
    rng = random.Random(SEED + 1)
    cut_se = mean_sd([null_cut(rng.choices(null, k=NULL_DRAWS)) for _ in range(500)])[1]

    (low, low_se), (high, high_se) = bootstrap(observed, expected)

    rng = random.Random(SEED)
    rate = min(1.0, 1.37 * mean_expected / n)
    completed = detected = false = 0
    for _ in range(GATE_TRIALS):
        start, lows = shuffled_total(groups, rng)
        false += start >= cut
        target = sum(rng.random() < rate for _ in range(n))
        end = plant(groups, lows, start, target, rng)
        completed += end >= target
        detected += end >= target and end >= cut

    return {
        "rows": n, "pages": len(groups), "observed": total, "expected": mean_expected,
        "oe": total / mean_expected, "p": p, "interval_low": low, "interval_low_se": low_se,
        "interval_high": high, "interval_high_se": high_se, "cut": cut, "cut_se": cut_se,
        "null_mean": null_mean, "null_sd": null_sd,
        "null_mean_ok": abs(null_mean - mean_expected) <= 4 * null_sd / math.sqrt(NULL_DRAWS),
        "gate_rate": detected / GATE_TRIALS, "gate_completed_rate": completed / GATE_TRIALS,
        "gate_false_rate": false / GATE_TRIALS, "pairs": per_pair(groups),
    }


def map_check(native, native_lines, zl_lines, tables, ab_pages=None):
    zl = {line["id"]: line for line in zl_lines}
    result = Counter()
    confusion = Counter()
    for line in native_lines:
        ref = zl.get(line["id"])
        if ref is None or (ab_pages is not None and ab_pages.get(line["page"]) not in ("A", "B")):
            continue
        if not line["tokens"] or len(line["tokens"]) != len(ref["tokens"]):
            continue
        first = ref["tokens"][0]
        if not re.fullmatch(r"[a-z]+", first):
            continue
        want = eva_class(first)
        got = token_class(line["tokens"][0], native, tables)
        fold = lambda c: c if c in EIGHT else "other"
        result["aligned"] += 1
        if got is None:
            result["unmapped"] += 1
        else:
            result["agree8"] += fold(got) == fold(want)
            result["agree12"] += got == want
        confusion[f"{fold(want)}|{'unmapped' if got is None else fold(got)}"] += 1
    out = dict(result)
    out["share8"] = result["agree8"] / result["aligned"]
    out["share_mapped"] = result["agree8"] / (result["aligned"] - result["unmapped"])
    out["share12"] = result["agree12"] / result["aligned"]
    out["confusion"] = dict(confusion)
    return out


def inner_gaps(line):
    return [g for g in line["gaps"] if 0 < g < len(line["tokens"])]


def gap_check(cd_lines, zl_lines, conv):
    def counted(line):
        return line["gaps"] if conv["edge_gaps"] else inner_gaps(line)

    zl = {line["id"]: line for line in zl_lines}
    out = Counter()
    misses = []
    for line in cd_lines:
        gaps = counted(line)
        out["gap_lines"] += bool(gaps)
        ref = zl.get(line["id"])
        for gap in gaps:
            out["gaps"] += 1
            if ref is None or not counted(ref):
                misses.append(line["id"])
                continue
            out["on_zl_gap_line"] += 1
            out["at_zl_index"] += gap in counted(ref)
        if ref is not None and len(ref["tokens"]) == len(line["tokens"]):
            for gap in gaps:
                out["equal_count_gaps"] += 1
                out["equal_count_at_index"] += gap in counted(ref)
    out = dict(out)
    out["share"] = out["on_zl_gap_line"] / out["gaps"]
    out["misses"] = misses
    out["zl_gaps"] = sum(len(counted(line)) for line in zl_lines)
    out["zl_gap_lines"] = sum(bool(counted(line)) for line in zl_lines)
    return out


def main():
    data_dir, table_path, out_path = sys.argv[1:4]
    conv = PLAN if sys.argv[4:] == ["plan"] else REVIEWED
    with open(table_path, "rb") as handle:
        blob = handle.read()
    tables = json.loads(blob)
    result = {"tables_sha256": hashlib.sha256(blob).hexdigest(), "data_sha256": {},
              "readings": {}, "maps": {}}
    parsed = {}
    for reading in ("ZL3b", "IT2a", "GC2a", "FG2a", "CD2a"):
        path = f"{data_dir}/{reading}-n.txt"
        with open(path, "rb") as handle:
            result["data_sha256"][reading] = hashlib.sha256(handle.read()).hexdigest()
        parsed[reading] = parse(path, conv)
    zl_pages, zl_lines = parsed["ZL3b"]
    for reading, (pages, lines) in parsed.items():
        rows, stats, units = margin_rows(pages, lines, reading, tables)
        print(reading, "rows", len(rows), stats, flush=True)
        entry = score(rows)
        entry.update(stats=stats, units=units)
        result["readings"][reading] = entry
        print(reading, entry["observed"], round(entry["expected"], 1), round(entry["oe"], 3),
              entry["p"], round(entry["interval_low"], 3), round(entry["interval_high"], 3),
              entry["gate_rate"], flush=True)
    result["post"] = score(post_rows(zl_pages, zl_lines, tables, conv))
    print("post", result["post"]["rows"], result["post"]["observed"],
          result["post"]["expected"], flush=True)
    for reading in ("FG2a", "CD2a", "GC2a", "IT2a"):
        result["maps"][reading] = map_check(reading, parsed[reading][1], zl_lines, tables)
        print("map", reading, {k: v for k, v in result["maps"][reading].items()
                               if k != "confusion"}, flush=True)
    result["gaps"] = gap_check(parsed["CD2a"][1], zl_lines, conv)
    print("gaps", {k: v for k, v in result["gaps"].items() if k != "misses"}, flush=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    main()
