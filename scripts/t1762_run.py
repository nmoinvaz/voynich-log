"""R = JS between two groups over the mean JS between their halves; see results/t1762/plan.md.

usage: t1762_run.py {control|writers|voynich} DL_DIR OUT_DIR
"""
import collections
import csv
import itertools
import random
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from t1383_recount import CODE, bible, js, load_lines, pairs  # noqa: E402

NS = "{http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15}"
BOOKS = ("Band2", "Band3", "Band4", "Band5")
SEED = 1762
DRAWS = 200
HIGH = 195
MARK, GAP = "*", "\x00"
MERGE = str.maketrans("ſʒı", "szi")


def surface(el, marked=False):
    out = [el.text or ""]
    for child in el:
        tag = child.tag.removeprefix(NS)
        if tag == "gap":
            out.append(GAP)
        elif tag == "expan" and not marked:
            out.append(surface(child, True).strip() + MARK)
        elif tag not in ("ex", "del", "note"):
            if tag not in ("expan", "add", "hi", "ab"):
                sys.exit(f"uncovered element <{tag}>")
            out.append(surface(child, marked))
        out.append(child.tail or "")
    return "".join(out)


def words_of(el):
    s = unicodedata.normalize("NFC", unicodedata.normalize("NFC", surface(el)).lower())
    s = "".join(c if c in (MARK, GAP) or unicodedata.category(c)[0] in "LM" else " " for c in s)
    return tuple(tuple(w) for w in s.split() if GAP not in w)


def writer_pages(root):
    """{writer: [words of one page, in page order]} and the number of lines used."""
    order, lines = [], []
    for book in BOOKS:
        for f in sorted((root / "basic" / book).iterdir()):
            order += [p.get("imageFilename") for p in ET.parse(f).getroot().iter(NS + "Page")]
        for f in sorted((root / "diplomatic-regularised" / book).iterdir(), key=lambda f: int(f.stem)):
            for page in ET.parse(f).getroot().iter(NS + "Page"):
                for line in page.iter(NS + "TextLine"):
                    el = line.find(f"{NS}TextEquiv/{NS}Unicode")
                    writer = line.get("writerID")
                    if el is None or "," in writer:
                        continue
                    lines.append((page.get("imageFilename"), line.get("id"), writer, words_of(el)))
    if len(set(order)) != len(order):
        sys.exit("a page name repeats in the basic files")
    rank = {name: i for i, name in enumerate(order)}
    unique = list(dict.fromkeys(lines))
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for page, _, writer, words in unique:
        by[writer][rank[page]] += words
    out = {w: [p for _, p in sorted(pages.items()) if p] for w, pages in by.items()}
    return out, len(unique), len(lines) - len(unique)


def voynich_pages(path, herbal=False):
    wanted = None
    if herbal:
        text = path.read_text(encoding="utf-8")
        wanted = set(re.findall(r"^<(f\d+[rv]\d?)>\s.*\$I=H", text, flags=re.M))
    by = {"A": {}, "B": {}}
    for language, page, words, _, _ in load_lines(path, CODE):
        if language in by and (wanted is None or page in wanted):
            by[language].setdefault(page, []).extend(words)
    return {k: list(v.values()) for k, v in by.items()}


def count(pages):
    """(pair counts, pair total) for each page."""
    out = [pairs(p, CODE) for p in pages]
    return [(c, c.total()) for c in out]


def total(pages):
    return sum(n for _, n in pages)


def merged(items):
    out = collections.Counter()
    for c, _ in items:
        out.update(c)
    return out


def draw(name, pages, size, d):
    """The drawn sample, its halves' JS and the pairs drawn."""
    if total(pages) < size:
        sys.exit(f"{name} holds fewer than {size} pairs")
    taken, got = [], 0
    for i in random.Random(f"{SEED}:{name}:{d}").sample(range(len(pages)), len(pages)):
        taken.append(i)
        got += pages[i][1]
        if got >= size:
            break
    taken.sort()
    a, b = (merged([pages[i] for i in taken[k::2]]) for k in (0, 1))
    return a + b, js(a, b), got


def ratios(groups, size, comparisons):
    """Rows of (comparison, draw, JS between, JS halves of each, R)."""
    rows = []
    for d in range(DRAWS):
        s = {name: draw(name, pages, size, d) for name, pages in groups.items()}
        for g, h in comparisons:
            between = js(s[g][0], s[h][0])
            rows.append((f"{g}~{h}", d, between, s[g][1], s[h][1], between / ((s[g][1] + s[h][1]) / 2)))
    return rows


def by_draw(rows):
    out = collections.defaultdict(list)
    for name, *_, r in rows:
        out[name].append(r)
    return out


def write_rows(path, rows, header=("comparison", "draw", "js_between", "js_halves_1", "js_halves_2", "R")):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([f"{v:.8f}" if isinstance(v, float) else v for v in row] for row in rows)


def spread(tag, rows):
    """Summary rows: median, 2.5 and 97.5 percentile, min and max of R and of the JS values."""
    out = []
    for name in dict.fromkeys(r[0] for r in rows):
        mine = [r for r in rows if r[0] == name]
        values = sorted(r[5] for r in mine)
        out.append((tag, name, statistics.median(values), values[4], values[-5], values[0], values[-1],
                    statistics.fmean(r[2] for r in mine), statistics.fmean(r[3] for r in mine),
                    statistics.fmean(r[4] for r in mine)))
    return out


SPREAD = ("set", "comparison", "R_median", "R_p2.5", "R_p97.5", "R_min", "R_max",
          "js_between_mean", "js_halves_1_mean", "js_halves_2_mean")


class Setup:
    def __init__(self, dl, merge=False):
        self.dl = dl
        self.voynich = {k: count(v) for k, v in voynich_pages(dl / "ivtff" / "ZL3b-n.txt").items()}
        self.size = min(map(total, self.voynich.values()))
        raw, self.lines, self.repeats = writer_pages(dl / "t1762_nuremberg")
        if merge:
            raw = {w: [[tuple("".join(x).translate(MERGE)) for x in p] for p in pages] for w, pages in raw.items()}
        counted = {w: count(p) for w, p in raw.items()}
        self.words = {w: sum(map(len, p)) for w, p in raw.items()}
        self.all = dict(sorted(counted.items(), key=lambda kv: -total(kv[1])))
        self.writers = {f"writer{w}": p for w, p in self.all.items() if total(p) >= self.size}
        self.pairs = list(itertools.combinations(self.writers, 2))

    def languages(self):
        q = int(statistics.median(n for p in self.writers.values() for _, n in p))
        groups = {}
        for name, file in (("latin", "Latin.xml"), ("italian", "Italian.xml")):
            pages, page, got = [], [], 0
            for w in bible(self.dl / "bible" / file, CODE, limit=10**9):
                page.append(w)
                got += len(w) + 1
                if got >= q:
                    pages.append(page)
                    page, got = [], 0
            groups[name] = count(pages)
        return q, groups


def maxima(rows):
    values = by_draw(rows).values()
    return [max(v) for v in zip(*values)]


def stage_control(s, out):
    q, groups = s.languages()
    write_rows(out / "writers.csv", [
        (w, len(p), s.words[w], total(p), "yes" if total(p) >= s.size else "no") for w, p in s.all.items()
    ], header=("writerID", "pages", "words", "glyph_pairs", "qualifies"))
    a, b = s.voynich["A"], s.voynich["B"]
    ok = len(s.writers) >= 4
    lines = [
        f"A: {len(a)} pages, {total(a)} glyph pairs", f"B: {len(b)} pages, {total(b)} glyph pairs",
        f"N = {s.size}", f"writer lines used: {s.lines} (repeated lines dropped: {s.repeats})",
        f"qualifying writers: {len(s.writers)} ({', '.join(s.writers)}), pairs: {len(s.pairs)}",
        f"Q (Bible page size): {q}; Latin pages {len(groups['latin'])}, Italian pages {len(groups['italian'])}",
        f"forecast gate (at least 4 qualifying writers): {'pass' if ok else 'FAIL'}",
    ]
    (out / "forecast.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_rows(out / "control_language.csv", ratios(groups, s.size, [("latin", "italian")]))
    return ok


def stage_writers(s, out):
    rows = ratios(s.writers, s.size, s.pairs)
    write_rows(out / "writer_pairs.csv", rows)
    top = next(iter(s.all))
    pages = s.all[top]
    same = ratios({f"writer{top}-odd": pages[0::2], f"writer{top}-even": pages[1::2]}, s.size,
                  [(f"writer{top}-odd", f"writer{top}-even")])
    write_rows(out / "control_same.csv", same)
    with open(out / "control_language.csv", encoding="utf-8") as f:
        language = [float(r["R"]) for r in csv.DictReader(f)]
    m = maxima(rows)
    above = sum(x > y for x, y in zip(language, m, strict=True))
    below = sum(x < y for x, y in zip(by_draw(same).popitem()[1], m, strict=True))
    write_rows(out / "gates.csv", [
        ("positive: R_LatinItalian above largest writer pair", above, DRAWS, HIGH, "pass" if above >= HIGH else "FAIL"),
        ("negative: one scribe split below largest writer pair", below, DRAWS, HIGH, "pass" if below >= HIGH else "FAIL"),
    ], header=("gate", "draws_true", "draws", "bar", "result"))
    write_rows(out / "spread_writers.csv", spread("writers", rows) + spread("same", same), header=SPREAD)
    return above >= HIGH and below >= HIGH


def against(tag, voynich, writers):
    ab, m = [r[5] for r in voynich], maxima(writers)
    above = sum(x > y for x, y in zip(ab, m, strict=True))
    below = sum(x < y for x, y in zip(ab, m, strict=True))
    verdict = "supported" if above >= HIGH else "refuted" if below >= DRAWS / 2 else "mixed"
    return (tag, above, below, DRAWS, statistics.median(ab), statistics.median(m), min(m), max(m), verdict)


def stage_voynich(s, dl, out):
    with open(out / "gates.csv", encoding="utf-8") as f:
        if any(r["result"] != "pass" for r in csv.DictReader(f)):
            sys.exit("a control gate failed; the manuscript is not scored")
    writers = ratios(s.writers, s.size, s.pairs)
    ab = ratios(s.voynich, s.size, [("A", "B")])
    write_rows(out / "voynich.csv", ab)
    calls = [against("deciding", ab, writers)]
    spreads = spread("deciding", ab)

    herbal = {k: count(v) for k, v in voynich_pages(dl / "ivtff" / "ZL3b-n.txt", herbal=True).items()}
    size = min(map(total, herbal.values()))
    h_ab = ratios({f"herbal{k}": v for k, v in herbal.items()}, size, [("herbalA", "herbalB")])
    h_writers = ratios(s.writers, size, s.pairs)
    h_lang = ratios(s.languages()[1], size, [("latin", "italian")])
    calls.append(against(f"herbal (N={size})", h_ab, h_writers))
    spreads += spread("herbal", h_ab + h_writers + h_lang)

    m = Setup(dl, merge=True)
    m_writers = ratios(m.writers, m.size, m.pairs)
    calls.append(against("letter forms merged", ab, m_writers))
    spreads += spread("merged", m_writers)

    write_rows(out / "calls.csv", calls, header=(
        "set", "draws_AB_above_max", "draws_AB_below_max", "draws", "R_AB_median",
        "max_writer_R_median", "max_writer_R_min", "max_writer_R_max", "rule_reads"))
    write_rows(out / "spread_voynich.csv", spreads, header=SPREAD)
    return True


def main():
    stage, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    s = Setup(dl)
    if stage == "control":
        ok = stage_control(s, out)
    elif stage == "writers":
        if len(s.writers) < 4:
            sys.exit("forecast gate failed; no writer JS")
        ok = stage_writers(s, out)
    else:
        ok = stage_voynich(s, dl, out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
