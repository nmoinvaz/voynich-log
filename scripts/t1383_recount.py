"""Recount of T178 and T181 under the reviewed code's convention, written without importing it.

usage: t1383_recount.py DL_DIR OUT_DIR

Writes checks.csv, unstated.csv and summary.tsv. CODE is the reviewed convention. Each entry of
BLIND switches one step back to the blind choice of results/t1383/plan.md.
"""
import collections
import csv
import html
import math
import random
import re
import statistics
import sys
import unicodedata
from pathlib import Path

DRAWS = 1000
SEED0 = 10_000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

CODE = dict(
    braces="keep", composite=True, odd_words="drop", tilde="join", at_start=True,
    widths_from="all", width_per="chapter", scale=5.4 / 4.4, dante="triples",
    sample="random", bounds=True, bible="marks",
)


def load_lines(path, o):
    """(language, page, glyph words, starts a paragraph) for each P locus."""
    language, out = {}, []
    for raw in path.read_text(encoding="utf-8").split("\n"):
        if head := re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw):
            language[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if o["tilde"] == "split":
            text = text.replace("<~>", ".")
        start = "<%>" in text or (o["at_start"] and m[2] == "@")
        closes = "<$>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", text)
        words = text.replace(",", ".").split(".")
        if o["odd_words"] == "strip":
            words = [re.sub(r"[^a-z]", "", re.sub(r"@\d+;", "", w)) for w in words]
        words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            glyphs = [tuple(GLYPH.findall(w) if o["composite"] else w) for w in words]
            out.append((language.get(m[1]), m[1], glyphs, start, closes))
    return out


def paragraphs(lines, lang, o):
    out, page, closed = [], None, False
    for language, pg, words, start, closes in lines:
        if language != lang:
            continue
        # the blind rule also closes at <$>
        if start or not out or pg != page or (closed and not o["at_start"]):
            out.append([])
        out[-1].append(words)
        page, closed = pg, closes
    return out


def flat_words(lines, lang):
    return [w for language, _, words, _, _ in lines if language == lang for w in words]


def size(line):
    return sum(map(len, line))


def ratio(paras):
    kept = [p for p in paras if len(p) >= 3]
    final = sum(size(p[-1]) for p in kept) / len(kept)
    other = [size(line) for p in kept for line in p[:-1]]
    return len(kept), final / (sum(other) / len(other))


def latin_chapters(path):
    chapters = {}
    pattern = r"""<seg id=['"]b\.(\w+)\.(\d+)\.\d+['"][^>]*>(.*?)</seg>"""
    for book, ch, seg in re.findall(pattern, path.read_text(encoding="utf-8"), flags=re.S):
        chapters.setdefault((book, ch), []).extend(
            tuple(w) for w in re.findall(r"[a-z]+", html.unescape(seg).lower())
        )
    return list(chapters.values())[:300]


def wrapped(chapters, widths, seed, o):
    rng = random.Random(seed)
    out = []
    for words in chapters:
        lines, line, used = [], [], 0
        width = rng.choice(widths) * o["scale"]
        for w in words:
            if line and used + len(w) > width:
                lines.append(line)
                line, used = [], 0
                if o["width_per"] == "line":
                    width = rng.choice(widths) * o["scale"]
            line.append(w)
            used += len(w)
        if line:
            lines.append(line)
        out.append(lines)
    return out


def latin_ratio(chapters, lines, seed, o):
    widths = [
        size(line)
        for lang in "AB"
        for p in paragraphs(lines, lang, o)
        if o["widths_from"] == "all" or len(p) >= 3
        for line in p[:-1]
    ]
    return ratio(wrapped(chapters, widths, seed, o))


def italian_words(line):
    return [tuple(w) for w in re.findall(r"[^\W\d_]+", line.lower().replace("’", " ").replace("'", " "))]


def dante(path, o):
    text = path.read_text(encoding="utf-8")
    start = text.index("Nel mezzo del cammin")
    if o["dante"] != "triples":
        start = text.rindex("\n", 0, start) + 1
    text = text[start : text.index("*** END OF")]

    def verse(line):
        return line.startswith("  ") and "Canto" not in line and italian_words(line)

    if o["dante"] == "triples":
        verses = [italian_words(line) for line in text.splitlines() if verse(line)]
        return [verses[i : i + 3] for i in range(0, len(verses) - 2, 3)]
    stanzas = re.split(r"\n\s*\n", text)
    return [[italian_words(line) for line in s.split("\n") if verse(line)] for s in stanzas]


def bible(path, o, limit=60_000):
    raw = path.read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        seg = html.unescape(seg).lower()
        if o["bible"] == "split":
            words += [t for t in (re.sub(r"[^\w]|[\d_]", "", w) for w in seg.split()) if t]
        else:
            seg = unicodedata.normalize("NFC", seg)
            kept = "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in seg)
            words += kept.split()
        if len(words) >= limit:
            break
    return [tuple(w) for w in words]


def pairs(words, o):
    if o["bounds"]:
        return collections.Counter(p for w in words for p in zip(("^",) + w, w + ("$",)))
    return collections.Counter(p for w in words for p in zip(w, w[1:]))


def js(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for key in sorted(set(a) | set(b)):
        p, q = a[key] / na, b[key] / nb
        m = (p + q) / 2
        total += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return total / 2


def voynich_js(lines, seed, o, count):
    """JS of A against B, A halves and B halves."""
    a, b = flat_words(lines, "A"), flat_words(lines, "B")
    n = min(len(a), len(b))
    if o["sample"] == "random":
        rng = random.Random(seed)
        a, b = rng.sample(a, n), rng.sample(b, n)
    else:
        a, b = a[:n], b[:n]
    h = n // 2
    return n, [js(count(x), count(y)) for x, y in ((a, b), (a[:h], a[h:]), (b[:h], b[h:]))]


def latin_italian_js(latin, italian, n, count):
    return [
        js(count(latin[:n]), count(italian[:n])),
        js(count(latin[: n // 2]), count(latin[n // 2 : n])),
    ]


def measure(dl, o, latin_seed=7, sample_seed=3):
    lines = load_lines(dl / "ivtff" / "ZL3b-n.txt", o)
    out = {}
    for lang in "AB":
        out[f"{lang}_paragraphs"], out[f"{lang}_ratio"] = ratio(paragraphs(lines, lang, o))
    chapters = latin_chapters(dl / "bible" / "Latin.xml")
    out["latin_paragraphs"], out["latin_ratio"] = latin_ratio(chapters, lines, latin_seed, o)
    out["dante_paragraphs"], out["dante_ratio"] = ratio(dante(dl / "verse" / "dante.txt", o))
    count = lambda words: pairs(words, o)
    n, values = voynich_js(lines, sample_seed, o, count)
    out["words"] = n
    out["js_A_B"], out["js_A_halves"], out["js_B_halves"] = values
    latin = bible(dl / "bible" / "Latin.xml", o)
    italian = bible(dl / "bible" / "Italian.xml", o)
    out["js_latin_italian"], out["js_latin_halves"] = latin_italian_js(latin, italian, n, count)
    return out


def draws(dl, o):
    lines = load_lines(dl / "ivtff" / "ZL3b-n.txt", o)
    chapters = latin_chapters(dl / "bible" / "Latin.xml")
    out = collections.defaultdict(list)
    count = lambda words: pairs(words, o)
    for seed in range(SEED0, SEED0 + DRAWS):
        out["latin_ratio"].append(latin_ratio(chapters, lines, seed, o)[1])
        _, values = voynich_js(lines, seed, o, count)
        for name, v in zip(("js_A_B", "js_A_halves", "js_B_halves"), values):
            out[name].append(v)
    return out


# name, result key, target, printed digits, source
TARGETS = [
    ("T178 Latin wrapped paragraphs", "latin_paragraphs", 300, 0, "results/t177_183.md:16"),
    ("T178 Latin wrapped ratio (F180)", "latin_ratio", 0.73, 2, "results/t177_183.md:16"),
    ("T178 Dante paragraphs", "dante_paragraphs", 4753, 0, "results/t177_183.md:17"),
    ("T178 Dante ratio (F180)", "dante_ratio", 1.00, 2, "results/t177_183.md:17"),
    ("T178 A paragraphs", "A_paragraphs", 232, 0, "results/t177_183.md:18"),
    ("T178 A ratio (F180)", "A_ratio", 0.66, 2, "results/t177_183.md:18"),
    ("T178 B paragraphs", "B_paragraphs", 417, 0, "results/t177_183.md:19"),
    ("T178 B ratio (F180)", "B_ratio", 0.63, 2, "results/t177_183.md:19"),
    ("T181 JS A vs B", "js_A_B", 0.0942, 4, "results/t177_183.md:48"),
    ("T181 JS A halves", "js_A_halves", 0.0054, 4, "results/t177_183.md:49"),
    ("T181 JS B halves", "js_B_halves", 0.0049, 4, "results/t177_183.md:50"),
    ("T181 JS Latin vs Italian", "js_latin_italian", 0.1788, 4, "results/t177_183.md:51"),
    ("T181 JS Latin halves", "js_latin_halves", 0.0161, 4, "results/t177_183.md:52"),
    ("F183 JS A vs B", "js_A_B", 0.094, 3, "findings.csv:184"),
    ("F183 JS Latin vs Italian", "js_latin_italian", 0.179, 3, "findings.csv:184"),
    ("F183 JS Latin halves", "js_latin_halves", 0.016, 3, "findings.csv:184"),
]

BLIND = [
    ("glyph unit", "composite", False, "EVA letters", "cth ckh cph cfh ch sh count as one"),
    ("words with ? or @ codes", "odd_words", "strip", "strip the marks", "drop the word"),
    ("<~> gap", "tilde", "split", "word break", "removed, joining the words"),
    ("paragraph bounds", "at_start", False, "<%> to <$>", "<%>, an @ locus or a new page; <$> unused"),
    ("braces (sensitivity)", "braces", "drop", "deleted, as in an older loader", "letters kept"),
    ("Latin width pool", "widths_from", "long", "paragraphs of 3+ lines", "all paragraphs"),
    ("Latin width draw", "width_per", "line", "one per line", "one per chapter"),
    ("Latin width scale", "scale", 1.0, "none", "times 5.4/4.4"),
    ("Dante grouping", "dante", "stanzas", "stanzas", "consecutive triples from line 2"),
    ("T181 sample and halves", "sample", "order", "first n words, contiguous halves", "random sample, seed 3"),
    ("pair boundaries", "bounds", False, "inside words only", "with ^ and $"),
    ("Latin and Italian tokens", "bible", "split", "split on spaces", "runs of letters and marks"),
]


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    seeded = measure(dl, CODE)
    spread = draws(dl, CODE)

    rows = []
    for name, key, target, digits, source in TARGETS:
        half = 0.5 * 10**-digits
        if key in spread:
            values = spread[key]
            mean, sd = statistics.fmean(values), statistics.stdev(values)
            tolerance = 4 * math.sqrt(sd**2 + sd**2 / DRAWS) + half
            ok = abs(mean - target) <= tolerance
            rows.append([name, f"{target:.{digits}f}", f"{mean:.6f}", f"{seeded[key]:.6f}",
                         f"{tolerance:.6f}", "pass" if ok else "FAIL", source])
        else:
            value = seeded[key]
            ok = f"{value:.{digits}f}" == f"{target:.{digits}f}"
            rows.append([name, f"{target:.{digits}f}", f"{value:.6f}" if digits else value,
                         f"{value:.6f}" if digits else value, "exact", "pass" if ok else "FAIL", source])

    latin, ab = spread["latin_ratio"], spread["js_A_B"]
    half_li = seeded["js_latin_italian"] / 2
    calls = [
        ("call: A ratio <= 0.75", seeded["A_ratio"] <= 0.75),
        ("call: B ratio <= 0.75", seeded["B_ratio"] <= 0.75),
        ("call: Latin control <= 0.75 (mean)", statistics.fmean(latin) <= 0.75),
        ("call: Dante control >= 0.9", seeded["dante_ratio"] >= 0.9),
        ("call: JS(A,B) >= half JS(Latin,Italian) (mean)", statistics.fmean(ab) >= half_li),
    ]
    rows += [[name, "true", str(ok).lower(), "", "", "pass" if ok else "FAIL", ""] for name, ok in calls]
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "target", "recount", "seeded_replay", "tolerance", "pass", "source"])
        w.writerows(rows)

    with open(out / "unstated.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "blind_choice", "reviewed_code", "effect_of_blind_choice"])
        for step, key, value, mine, theirs in BLIND:
            other = measure(dl, {**CODE, key: value})
            effect = "; ".join(
                f"{k} {seeded[k]:.4f}->{other[k]:.4f}" if isinstance(other[k], float)
                else f"{k} {seeded[k]}->{other[k]}"
                for k in seeded
                if other[k] != seeded[k]
            )
            w.writerow([step, mine, theirs, effect or "none"])

    words = lambda ws: collections.Counter(ws)
    lines = load_lines(dl / "ivtff" / "ZL3b-n.txt", CODE)
    n, (word_ab, word_a, word_b) = voynich_js(lines, 3, CODE, words)
    word_li, word_latin = latin_italian_js(
        bible(dl / "bible" / "Latin.xml", CODE), bible(dl / "bible" / "Italian.xml", CODE), n, words
    )
    summary = [(f"seeded_{k}", v) for k, v in seeded.items()]
    for k, v in spread.items():
        summary += [(f"draws_{k}_mean", statistics.fmean(v)), (f"draws_{k}_sd", statistics.stdev(v)),
                    (f"draws_{k}_min", min(v)), (f"draws_{k}_max", max(v))]
    summary += [
        ("draws_share_latin_ratio_le_0.75", sum(v <= 0.75 for v in latin) / DRAWS),
        ("draws_share_js_A_B_ge_half_latin_italian", sum(v >= half_li for v in ab) / DRAWS),
        ("word_js_A_B", word_ab), ("word_js_A_halves", word_a), ("word_js_B_halves", word_b),
        ("word_js_latin_italian", word_li), ("word_js_latin_halves", word_latin),
    ]
    with open(out / "summary.tsv", "w", encoding="utf-8") as f:
        f.writelines(f"{k}\t{v:.6f}\n" if isinstance(v, float) else f"{k}\t{v}\n" for k, v in summary)


if __name__ == "__main__":
    main()
