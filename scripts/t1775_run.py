"""E_end = share of a comparison's JS carried by glyph pairs that end a word; see results/t1775/plan.md.

usage: t1775_run.py {counts|control|voynich} DL_DIR OUT_DIR
"""
import csv
import html
import math
import re
import statistics
import sys
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import t1765_run as t1765  # noqa: E402
from t1768_lib import split  # noqa: E402

base = t1765.base
base.SEED = 1775
# Ʒ lowercases to ʒ, so it is merged here too
FORMS = t1765.FORMS + "Ʒ"
MERGE = str.maketrans(FORMS, "szijz")
DRAWS, HIGH, MIN_WRITERS = base.DRAWS, base.HIGH, t1765.MIN_WRITERS
TRANSCRIPTIONS = (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"))
LANGUAGES = [("latin", "italian"), ("spanish", "portuguese"), ("german", "dutch")]
AB = [("A", "B")]


def words_of(el, merge=True):
    s = unicodedata.normalize("NFC", base.surface(el))
    if merge:
        s = s.translate(MERGE)
    s = unicodedata.normalize("NFC", s.lower())
    s = "".join(c if c in (base.MARK, base.GAP) or unicodedata.category(c)[0] in "LM" else " " for c in s)
    return tuple(tuple(w) for w in s.split() if base.GAP not in w)


def nuremberg(dl):
    base.words_of = words_of
    pages, lines, repeats = base.writer_pages(dl / "t1762_nuremberg")
    held = {c for p in pages.values() for words in p for w in words for g in w for c in unicodedata.normalize("NFD", g)}
    if held & set(FORMS):
        sys.exit("a merged letter form is left in the Nuremberg words")
    return pages, lines, repeats


def merge_order_differs(dl, merged):
    """Words that differ when the letter forms are merged after lowercasing instead of before."""
    base.words_of = lambda el: words_of(el, merge=False)
    late = base.writer_pages(dl / "t1762_nuremberg")[0]
    base.words_of = words_of
    late = {w: [[tuple("".join(x).translate(MERGE)) for x in p] for p in pages] for w, pages in late.items()}
    flat = lambda d: [x for w in sorted(d) for p in d[w] for x in p]
    a, b = flat(merged), flat(late)
    return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))


def bible_words(path, splitter):
    if splitter == "t1765":
        return base.bible(path, base.CODE, limit=10**9)
    segs = re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", path.read_text(encoding="utf-8"), flags=re.S)
    if splitter == "untagged":
        segs = [re.sub(r"<[^>]*>", " ", s) for s in segs]
    return [tuple(w) for part in split(" ".join(map(html.unescape, segs)), "") for w in part]


def languages(dl, q, splitter="t1768"):
    groups = {}
    for name in [n for pair in LANGUAGES for n in pair]:
        words = bible_words(dl / "bible" / f"{name.title()}.xml", splitter)
        if any(g in FORMS for w in words for g in w):
            sys.exit("a Bible holds a letter form that the plan merges")
        pages, page, got = [], [], 0
        for w in words:
            page.append(w)
            got += len(w) + 1
            if got >= q:
                pages.append(page)
                page, got = [], 0
        groups[name] = base.count(pages)
    return groups


class Setup:
    def __init__(self, dl):
        self.dl = dl
        pages, self.lines, self.repeats = nuremberg(dl)
        counted = {w: base.count(p) for w, p in pages.items()}
        self.raw = pages
        self.words = {w: sum(map(len, p)) for w, p in pages.items()}
        self.all = dict(sorted(counted.items(), key=lambda kv: -base.total(kv[1])))
        self.voynich, self.size, self.writers = {}, {}, {}
        for tag, name in TRANSCRIPTIONS:
            v = {k: base.count(p) for k, p in base.voynich_pages(dl / "ivtff" / name).items()}
            self.voynich[tag] = v
            self.size[tag] = min(map(base.total, v.values()))
            self.writers[tag] = self.qualifying(self.size[tag])
        # Bible pages are cut at ZL's writers' median page size for both transcriptions
        self.q = int(statistics.median(n for p in self.writers["ZL"].values() for _, n in p))

    def qualifying(self, size):
        return {f"writer{w}": p for w, p in self.all.items() if base.total(p) >= size}


def end_share(counts):
    return sum(n for (_, b), n in counts.items() if b == "$") / counts.total()


def compare(groups, size, comparisons):
    """Rows of (comparison, draw, E_end, E_start, JS, pair types, $ share of each side)."""
    rows = []
    for d in range(DRAWS):
        s = {name: base.draw(name, pages, size, d)[0] for name, pages in groups.items()}
        for g, h in comparisons:
            t = t1765.terms(s[g], s[h])
            total = math.fsum(t.values())
            if not math.isclose(total, base.js(s[g], s[h]), rel_tol=1e-9):
                sys.exit("the terms do not sum to the JS")
            end = math.fsum(v for (_, b), v in t.items() if b == "$") / total
            start = math.fsum(v for (a, _), v in t.items() if a == "^") / total
            rows.append((f"{g}~{h}", d, end, start, total, len(t), end_share(s[g]), end_share(s[h])))
    return rows


COLUMNS = ("comparison", "draw", "E_end", "E_start", "js", "pair_types", "end_pair_share_1", "end_pair_share_2")
SPREAD = ("set", "comparison", "E_end_median", "E_end_p2.5", "E_end_p97.5", "E_end_min", "E_end_max",
          "E_start_median", "js_mean", "pair_types_mean", "end_pair_share_1_mean", "end_pair_share_2_mean",
          "E_end_over_end_pair_share_median")


def spread(tag, rows):
    out = []
    for name in dict.fromkeys(r[0] for r in rows):
        mine = [r for r in rows if r[0] == name]
        values = sorted(r[2] for r in mine)
        out.append((tag, name, statistics.median(values), values[4], values[-5], values[0], values[-1],
                    *[statistics.median(r[3] for r in mine)],
                    *[statistics.fmean(r[i] for r in mine) for i in (4, 5, 6, 7)],
                    statistics.median(r[2] / ((r[6] + r[7]) / 2) for r in mine)))
    return out


def by_name(rows, i=2):
    out = {}
    for r in rows:
        out.setdefault(r[0], []).append(r[i])
    return out


def largest(rows):
    return [max(v) for v in zip(*by_name(rows).values())]


def smallest(rows):
    return [min(v) for v in zip(*by_name(rows).values())]


def above(values, bar):
    return sum(x > y for x, y in zip(values, bar, strict=True))


def write_counts(s, out):
    base.write_rows(out / "writers.csv", [
        (w, len(p), s.words[w], base.total(p), *("yes" if base.total(p) >= s.size[t] else "no" for t in s.size))
        for w, p in s.all.items()
    ], header=("writerID", "pages", "words", "glyph_pairs", "qualifies_ZL", "qualifies_IT"))
    lines = []
    for tag in s.size:
        a, b = s.voynich[tag]["A"], s.voynich[tag]["B"]
        lines += [f"{tag}: A {len(a)} pages, {base.total(a)} glyph pairs; B {len(b)} pages, {base.total(b)} glyph pairs",
                  f"{tag}: N = {s.size[tag]}; qualifying writers {len(s.writers[tag])} ({', '.join(s.writers[tag])})"]
    groups = languages(s.dl, s.q)
    ok = all(len(w) >= MIN_WRITERS for w in s.writers.values())
    lines += [
        f"writer lines used: {s.lines} (repeated lines dropped: {s.repeats})",
        f"words that differ if letter forms are merged after lowercasing: {merge_order_differs(s.dl, s.raw)}",
        f"Q (Bible page size): {s.q}",
        "Bible pages: " + ", ".join(f"{n} {len(p)}" for n, p in groups.items()),
        f"forecast gate (at least {MIN_WRITERS} qualifying writers at each N): {'pass' if ok else 'FAIL'}",
    ]
    (out / "forecast.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ok


def gate_rows(tag, writers, language):
    top, out = largest(writers), []
    for name, values in by_name(language).items():
        n = above(values, top)
        out.append((tag, f"{name} above every writer pair", "gate", n, DRAWS, HIGH, "pass" if n >= HIGH else "FAIL"))
    return out


def stage_control(s, out):
    groups = languages(s.dl, s.q)
    first = next(iter(s.all))
    pages = s.all[first]
    split_names = (f"writer{first}-odd", f"writer{first}-even")
    halves = dict(zip(split_names, (pages[0::2], pages[1::2])))
    gates, spreads = [], []
    for tag, size in s.size.items():
        writers = compare(s.writers[tag], size, list(combinations(s.writers[tag])))
        language = compare(groups, size, LANGUAGES)
        same = compare(halves, size, [split_names])
        base.write_rows(out / f"writer_pairs_{tag}.csv", writers, header=COLUMNS)
        base.write_rows(out / f"control_language_{tag}.csv", language, header=COLUMNS)
        base.write_rows(out / f"control_same_{tag}.csv", same, header=COLUMNS)
        gates += gate_rows(tag, writers, language)
        n = above(smallest(writers), by_name(same).popitem()[1])
        gates.append((tag, "one scribe split below every writer pair", "not a gate", n, DRAWS, HIGH,
                      "pass" if n >= HIGH else "FAIL"))
        spreads += spread(tag, writers + language + same)
    base.write_rows(out / "gates.csv", gates,
                    header=("transcription", "control", "role", "draws_true", "draws", "bar", "result"))
    base.write_rows(out / "spread_control.csv", spreads, header=SPREAD)

    other, spreads = [], []
    writers = compare(s.writers["ZL"], s.size["ZL"], list(combinations(s.writers["ZL"])))
    for splitter in ("t1765", "untagged"):
        language = compare(languages(s.dl, s.q, splitter), s.size["ZL"], LANGUAGES)
        other += [(splitter, *r[1:]) for r in gate_rows("ZL", writers, language)]
        spreads += spread(splitter, language)
    base.write_rows(out / "control_other_splitters.csv", other,
                    header=("splitter", "control", "role", "draws_true", "draws", "bar", "result"))
    base.write_rows(out / "spread_other_splitters.csv", spreads, header=SPREAD)
    return all(r[-1] == "pass" for r in gates if r[2] == "gate")


def combinations(writers):
    names = list(writers)
    return [(g, h) for i, g in enumerate(names) for h in names[i + 1:]]


CALL_COLUMNS = ("set", "transcription", "N", "draws_AB_above_max", "draws_AB_at_or_below_max", "draws",
                "E_end_AB_median", "max_writer_E_end_median", "max_writer_E_end_min", "max_writer_E_end_max",
                "rule_reads")


def call(label, tag, size, ab, writers):
    values, top = by_name(ab).popitem()[1], largest(writers)
    n = above(values, top)
    reads = "supported" if n >= HIGH else "refuted" if DRAWS - n >= HIGH else "undecided"
    return (label, tag, size, n, DRAWS - n, DRAWS, statistics.median(values), statistics.median(top),
            min(top), max(top), reads)


def stage_voynich(s, out):
    with open(out / "gates.csv", encoding="utf-8") as f:
        if any(r["result"] != "pass" for r in csv.DictReader(f) if r["role"] == "gate"):
            sys.exit("the positive control failed; the manuscript is not scored")
    groups = languages(s.dl, s.q)
    calls, spreads, herbal_gates = [], [], []
    for tag, name in TRANSCRIPTIONS:
        size = s.size[tag]
        writers = compare(s.writers[tag], size, list(combinations(s.writers[tag])))
        ab = compare(s.voynich[tag], size, AB)
        base.write_rows(out / f"voynich_{tag}.csv", ab, header=COLUMNS)
        calls.append(call("deciding", tag, size, ab, writers))
        spreads += spread(tag, ab)

        herbal = {f"herbal{k}": base.count(v)
                  for k, v in base.voynich_pages(s.dl / "ivtff" / name, herbal=True).items()}
        h_size = min(map(base.total, herbal.values()))
        h_ab = compare(herbal, h_size, [("herbalA", "herbalB")])
        h_writers = compare(s.writers[tag], h_size, list(combinations(s.writers[tag])))
        h_language = compare(groups, h_size, LANGUAGES)
        base.write_rows(out / f"herbal_{tag}.csv", h_ab, header=COLUMNS)
        calls.append(call("herbal", tag, h_size, h_ab, h_writers))
        spreads += spread(f"herbal {tag}", h_ab + h_writers + h_language)
        herbal_gates += gate_rows(tag, h_writers, h_language)
    base.write_rows(out / "calls.csv", calls, header=CALL_COLUMNS)
    base.write_rows(out / "spread_voynich.csv", spreads, header=SPREAD)
    base.write_rows(out / "herbal_control.csv", herbal_gates,
                    header=("transcription", "control", "role", "draws_true", "draws", "bar", "result"))

    reads = {r[1]: r[-1] for r in calls if r[0] == "deciding"}
    verdict = reads["ZL"] if reads["ZL"] == reads["IT"] else "undecided"
    (out / "verdict.txt").write_text(f"{verdict}\n", encoding="utf-8")
    return True


def self_test():
    a = {("^", "a"): 2, ("a", "$"): 2}
    b = {("^", "a"): 2, ("a", "x"): 2}
    c = base.collections.Counter
    t = t1765.terms(c(a), c(b))
    assert abs(math.fsum(t.values()) - .5) < 1e-12 and t[("^", "a")] == 0
    assert end_share(c(a)) == .5
    assert "ſʒƷıȷ".translate(MERGE) == "szzij"


def main():
    stage, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    self_test()
    out.mkdir(parents=True, exist_ok=True)
    s = Setup(dl)
    if stage == "counts":
        ok = write_counts(s, out)
    elif any(len(w) < MIN_WRITERS for w in s.writers.values()):
        sys.exit("forecast gate failed; no E_end")
    elif stage == "control":
        ok = stage_control(s, out)
    else:
        ok = stage_voynich(s, out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
