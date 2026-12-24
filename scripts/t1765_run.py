"""C = share of a comparison's JS carried by its k largest glyph-pair terms; see results/t1765/plan.md.

usage: t1765_run.py {counts|control|voynich} DL_DIR OUT_DIR
"""
import csv
import math
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import t1762_run as base  # noqa: E402

FORMS = "ſʒıȷ"
base.SEED = 1765
base.MERGE = str.maketrans(FORMS, "szij")
DRAWS, HIGH = base.DRAWS, base.HIGH
K, OTHER_K, MIN_WRITERS = 10, (5, 20), 6
LANGUAGE = ("latin", "italian")
AB = [("A", "B")]


def terms(a, b):
    """{pair: its term in the JS sum, in bits}."""
    na, nb = sum(a.values()), sum(b.values())
    out = {}
    for key in sorted(set(a) | set(b)):
        p, q = a[key] / na, b[key] / nb
        m = (p + q) / 2
        out[key] = ((p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)) / 2
    return out


def share(values, k):
    return math.fsum(sorted(values, reverse=True)[:k]) / math.fsum(values)


def compare(groups, size, comparisons):
    """Rows of (comparison, draw, JS, pair types, C at k = 10, 5, 20), and each row's terms."""
    rows, detail = [], []
    for d in range(DRAWS):
        s = {name: base.draw(name, pages, size, d)[0] for name, pages in groups.items()}
        for g, h in comparisons:
            t = terms(s[g], s[h])
            v = list(t.values())
            total = math.fsum(v)
            if not math.isclose(total, base.js(s[g], s[h]), rel_tol=1e-9):
                sys.exit("the terms do not sum to the JS")
            rows.append((f"{g}~{h}", d, total, len(t), *(share(v, k) for k in (K, *OTHER_K))))
            detail.append(t)
    return rows, detail


COLUMNS = ("comparison", "draw", "js", "pair_types", f"C{K}", *(f"C{k}" for k in OTHER_K))
SPREAD = ("set", "comparison", "C10_median", "C10_p2.5", "C10_p97.5", "C10_min", "C10_max",
          "C5_median", "C20_median", "js_mean", "pair_types_mean")


def spread(tag, rows):
    out = []
    for name in dict.fromkeys(r[0] for r in rows):
        mine = [r for r in rows if r[0] == name]
        values = sorted(r[4] for r in mine)
        out.append((tag, name, statistics.median(values), values[4], values[-5], values[0], values[-1],
                    statistics.median(r[5] for r in mine), statistics.median(r[6] for r in mine),
                    statistics.fmean(r[2] for r in mine), statistics.fmean(r[3] for r in mine)))
    return out


def column(rows, i):
    """{comparison: values in draw order} of column i."""
    out = {}
    for r in rows:
        out.setdefault(r[0], []).append(r[i])
    return out


def smallest(rows, i):
    return [min(v) for v in zip(*column(rows, i).values())]


def check_language_forms(groups):
    if any(g in FORMS for pages in groups.values() for c, _ in pages for pair in c for g in pair):
        sys.exit("a Bible holds a letter form that the plan merges")


def positive(writers, language, i):
    """Draws in which every writer pair's C is above Latin-Italian's."""
    return sum(x > y for x, y in zip(smallest(writers, i), column(language, i).popitem()[1], strict=True))


def against(tag, ab, writers, i, k):
    c, low = column(ab, i).popitem()[1], smallest(writers, i)
    above = sum(x >= y for x, y in zip(c, low, strict=True))
    below = DRAWS - above
    verdict = "supported" if above >= HIGH else "refuted" if below >= HIGH else "mixed"
    return (tag, k, above, below, DRAWS, statistics.median(c), statistics.median(low), min(low), max(low), verdict)


def write_counts(s, out):
    base.write_rows(out / "writers.csv", [
        (w, len(p), s.words[w], base.total(p), "yes" if base.total(p) >= s.size else "no") for w, p in s.all.items()
    ], header=("writerID", "pages", "words", "glyph_pairs", "qualifies"))
    q, groups = s.languages()
    check_language_forms(groups)
    a, b = s.voynich["A"], s.voynich["B"]
    ok = len(s.writers) >= MIN_WRITERS
    lines = [
        f"A: {len(a)} pages, {base.total(a)} glyph pairs", f"B: {len(b)} pages, {base.total(b)} glyph pairs",
        f"N = {s.size}", f"writer lines used: {s.lines} (repeated lines dropped: {s.repeats})",
        f"qualifying writers: {len(s.writers)} ({', '.join(s.writers)}), pairs: {len(s.pairs)}",
        f"Q (Bible page size): {q}; Latin pages {len(groups['latin'])}, Italian pages {len(groups['italian'])}",
        f"forecast gate (at least {MIN_WRITERS} qualifying writers): {'pass' if ok else 'FAIL'}",
    ]
    (out / "forecast.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ok


def stage_control(s, raw, out):
    writers = compare(s.writers, s.size, s.pairs)[0]
    language = compare(s.languages()[1], s.size, [LANGUAGE])[0]
    top = next(iter(s.all))
    pages = s.all[top]
    split = (f"writer{top}-odd", f"writer{top}-even")
    same = compare(dict(zip(split, (pages[0::2], pages[1::2]))), s.size, [split])[0]
    raw_writers = compare(raw.writers, raw.size, raw.pairs)[0]
    base.write_rows(out / "writer_pairs.csv", writers, header=COLUMNS)
    base.write_rows(out / "control_language.csv", language, header=COLUMNS)
    base.write_rows(out / "control_same.csv", same, header=COLUMNS)
    base.write_rows(out / "writer_pairs_raw.csv", raw_writers, header=COLUMNS)
    base.write_rows(out / "spread_control.csv", spread("merged", writers + language + same)
                    + spread("raw", raw_writers), header=SPREAD)

    above = positive(writers, language, 4)
    below = sum(x < y for x, y in zip(column(same, 4).popitem()[1], smallest(writers, 4), strict=True))
    passed = above >= HIGH
    base.write_rows(out / "gates.csv", [
        ("positive: every writer pair above Latin-Italian", "gate", above, DRAWS, HIGH,
         "pass" if passed else "FAIL"),
        ("negative: one scribe split below every writer pair", "not a gate", below, DRAWS, HIGH,
         "pass" if below >= HIGH else "FAIL"),
    ], header=("control", "role", "draws_true", "draws", "bar", "result"))

    ref = column(language, 4).popitem()[1]
    base.write_rows(out / "control_by_pair.csv", [
        (name, sum(x > y for x, y in zip(values, ref, strict=True)), DRAWS)
        for name, values in column(writers, 4).items()
    ], header=("writer_pair", "draws_above_latin_italian", "draws"))
    others = [(f"merged, k={k}", positive(writers, language, i), DRAWS) for i, k in zip((5, 6), OTHER_K)]
    others.append(("raw forms, k=10", positive(raw_writers, language, 4), DRAWS))
    base.write_rows(out / "control_other.csv", others, header=("set", "draws_every_pair_above_LI", "draws"))
    return passed


def top_pairs(detail):
    """The 10 pairs of A and B with the largest mean term over the draws."""
    keys = sorted(set().union(*detail))
    mean = {key: math.fsum(t.get(key, 0.0) for t in detail) / DRAWS for key in keys}
    total = math.fsum(mean.values())
    tops = [set(sorted(t, key=lambda key: (-t[key], key))[:K]) for t in detail]
    return [(" ".join(key), mean[key], mean[key] / total, sum(key in top for top in tops))
            for key in sorted(keys, key=lambda key: (-mean[key], key))[:K]]


def stage_voynich(s, raw, dl, out):
    with open(out / "gates.csv", encoding="utf-8") as f:
        if any(r["result"] != "pass" for r in csv.DictReader(f) if r["role"] == "gate"):
            sys.exit("the positive control failed; the manuscript is not scored")
    writers = compare(s.writers, s.size, s.pairs)[0]
    raw_writers = compare(raw.writers, raw.size, raw.pairs)[0]
    ab, detail = compare(s.voynich, s.size, AB)
    base.write_rows(out / "voynich.csv", ab, header=COLUMNS)
    base.write_rows(out / "top_pairs.csv", top_pairs(detail),
                    header=("pair", "mean_term_bits", "share_of_mean_JS", "draws_in_top10"))
    calls = [against("deciding", ab, writers, 4, K)]
    calls += [against("other k", ab, writers, i, k) for i, k in zip((5, 6), OTHER_K)]
    calls.append(against("raw letter forms", ab, raw_writers, 4, K))

    herbal = {k: base.count(v) for k, v in base.voynich_pages(dl / "ivtff" / "ZL3b-n.txt", herbal=True).items()}
    size = min(map(base.total, herbal.values()))
    h_ab = compare({f"herbal{k}": v for k, v in herbal.items()}, size, [("herbalA", "herbalB")])[0]
    h_writers = compare(s.writers, size, s.pairs)[0]
    h_language = compare(s.languages()[1], size, [LANGUAGE])[0]
    calls.append(against(f"herbal (N={size})", h_ab, h_writers, 4, K))

    base.write_rows(out / "calls.csv", calls, header=(
        "set", "k", "draws_AB_at_least_min", "draws_AB_below_min", "draws", "C_AB_median",
        "min_writer_C_median", "min_writer_C_min", "min_writer_C_max", "rule_reads"))
    base.write_rows(out / "spread_voynich.csv",
                    spread("merged", ab) + spread("herbal", h_ab + h_writers + h_language), header=SPREAD)
    base.write_rows(out / "herbal_control.csv", [(positive(h_writers, h_language, 4), DRAWS)],
                    header=("draws_every_pair_above_LI", "draws"))
    return True


def main():
    stage, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    s = base.Setup(dl, merge=True)
    if stage == "counts":
        ok = write_counts(s, out)
    elif len(s.writers) < MIN_WRITERS:
        sys.exit("forecast gate failed; no C")
    elif stage == "control":
        ok = stage_control(s, base.Setup(dl), out)
    else:
        ok = stage_voynich(s, base.Setup(dl), dl, out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
