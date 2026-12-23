"""T218 recount under the reviewed code's conventions, and its checks.

Writes recount.txt, checks.csv, replay.csv and unstated.csv into the directory given as argument.
"""
import csv
import html
import math
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
# word excess, stem excess, stem ratio, last-off excess, last-off ratio
TARGET = {
    "Latin": (0.111, 0.099, 0.89, 0.096, 0.87),
    "A": (0.057, 0.123, 2.16, 0.093, 1.63),
    "B": (0.078, 0.144, 1.85, 0.106, 1.36),
}
NAMES = ("word excess", "stem excess", "stem ratio", "last-off excess", "last-off ratio")
LOADERS = ("committed", "logged")  # logged: letters inside {...} deleted
OUT_OF_SCOPE = (  # printed by T218, not recounted
    ("Model 3", ("0.074", "0.168", "2.26", "0.062", "0.83")),
    ("Model 3 no plaintext", ("0.007", "0.007", "1.01", "0.007", "1.01")),
    ("Timm", ("0.059", "0.063", "1.06", "0.062", "1.04")),
)


def voynich(language, loader, loci="P", marks="join", unreadable="drop", glyph=GLYPH):
    """Pages of paragraphs of lines of words, each word a tuple of glyphs."""
    languages, pages, last_page = {}, [], None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            languages[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)([A-Z])\w?>\s*(.*)", raw)
        if not locus or languages.get(locus[1]) != language or (loci == "P" and locus[4] != "P"):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[5]).replace("<->", ".")
        starts = "<%>" in text or locus[3] == "@"
        if marks == "split":
            text = re.sub(r"<!.*?>|<%>|<\$>", "", text)
        text = re.sub(r"<[^>]*>", "." if marks == "split" else "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if loader == "committed" else "", text)
        tokens = [w for w in text.replace(",", ".").split(".") if w.strip()]
        words = [tuple(glyph.findall(w)) if re.fullmatch("[a-z]+", w) else None for w in tokens]
        if unreadable == "drop":
            words = [w for w in words if w]
        if not words:
            continue
        if locus[1] != last_page:
            pages.append([])
            last_page = locus[1]
        if starts or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(words)
    return pages


def latin_words(cap=60_000):
    raw = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    words = []
    for segment in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        current = []
        for char in unicodedata.normalize("NFC", html.unescape(segment).lower()) + " ":
            if unicodedata.category(char)[0] in "LM":
                current.append(char)
            elif current:
                words.append(tuple(current))
                current = []
        if len(words) >= cap:
            break
    return words


def mean_length(words):
    return sum(map(len, words)) / len(words)


def flat(pages):
    return [w for page in pages for paragraph in page for line in paragraph for w in line]


def latin_layout(stream, model):
    """Wrap the stream into the model's paragraphs, at its line widths scaled by word length."""
    scale = mean_length(stream[:20000]) / mean_length(flat(model))
    pages, start = [], 0
    for page in model:
        if start + sum(len(line) for paragraph in page for line in paragraph) > len(stream):
            break
        out_page = []
        for paragraph in page:
            body = paragraph[:-1] if len(paragraph) > 1 else paragraph
            width = sum(sum(map(len, line)) for line in body) / len(body)
            count = sum(len(line) for line in paragraph)
            lines, current, used = [], [], 0
            for word in stream[start:start + count]:
                if current and used + len(word) > width * scale:
                    lines.append(current)
                    current, used = [], 0
                current.append(word)
                used += len(word)
            lines.append(current)
            out_page.append(lines)
            start += count
        pages.append(out_page)
    return pages


def pairs_of(pages):
    return [(a, b) for page in pages for paragraph in page for line in paragraph for a, b in zip(line, line[1:]) if a and b]


def mutual_information(pairs):
    n = len(pairs)
    left, right, joint = Counter(a for a, _ in pairs), Counter(b for _, b in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def excess(pairs, seeds):
    firsts = [a for a, _ in pairs]
    null = 0
    for seed in seeds:
        seconds = [b for _, b in pairs]
        random.Random(seed).shuffle(seconds)
        null += mutual_information(list(zip(firsts, seconds)))
    return mutual_information(pairs) - null / len(seeds)


def drop_first(word):
    return word[1:] if len(word) >= 2 else word


def drop_last(word):
    return word[:-1] if len(word) >= 2 else word


def measure(pairs, seed, fixed_shuffles, forms=(lambda w: w, drop_first, drop_last)):
    """Ten per-sample excesses of words, stems and last-off forms."""
    rng = random.Random(seed)
    columns = ([], [], [])
    for _ in range(10):
        sample = rng.sample(pairs, min(4000, len(pairs)))
        seeds = range(5) if fixed_shuffles else [rng.getrandbits(32) for _ in range(5)]
        for column, form in zip(columns, forms):
            column.append(excess([(form(a), form(b)) for a, b in sample], seeds))
    return columns


def mean_and_se(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1) / len(values))


def summarize(columns):
    """(value, standard error) in the order of NAMES."""
    words, *forms = columns
    word = mean_and_se(words)
    out = [word]
    for column in forms:
        mean, se = mean_and_se(column)
        ratio = mean / word[0]
        out.append((mean, se))
        out.append((ratio, mean_and_se([(s - ratio * w) / word[0] for s, w in zip(column, words)])[1]))
    return out


def verse_lines(cap=35_000):
    """The blind pass's Latin: one verse per line."""
    raw = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    lines, total = [], 0
    for verse in re.findall(r"<seg[^>]*type=['\"]verse['\"][^>]*>(.*?)</seg>", raw, re.S):
        words = [tuple(w) for w in re.findall(r"[^\W\d_]+", verse.lower())][:cap - total]
        lines.append(words)
        total += len(words)
        if total >= cap:
            break
    return [[lines]]


def ratios(latin, loader="committed", latin_form="layout", seed=2, forms=(lambda w: w, drop_first, drop_last), **parse):
    layouts = {t: voynich(t, loader, **parse) for t in "AB"}
    layouts["Latin"] = verse_lines() if latin_form == "verses" else latin_layout(latin, voynich("B", loader, **{**parse, "unreadable": "drop"}))
    out = []
    for text in ("Latin", "A", "B"):
        result = summarize(measure(pairs_of(layouts[text]), seed, True, forms))
        out += [result[2][0], result[4][0]]
    return out


def unstated(latin, out_dir):
    """Each unstated step switched alone to its other reading, at the reviewed seed."""
    steps = (
        ("letters inside {...}", "kept (committed loader)", "deleted", {"loader": "logged"}),
        ("Latin text and lines", "Vulgate to 60000 words wrapped in the Voynich B layout", "first 35000 words; one verse per line",
         {"latin_form": "verses"}),
        ("word with a non a-z sign", "dropped; its neighbors pair", "breaks the pair", {"unreadable": "break"}),
        ("tags other than <->", "removed; words join", "split words", {"marks": "split"}),
        ("one-glyph word when stripped", "kept whole", "empty stem",
         {"forms": (lambda w: w, lambda w: w[1:], lambda w: w[:-1])}),
        ("glyph unit", "ch sh cth ckh cph cfh count as one", "one EVA letter", {"glyph": re.compile("[a-z]")}),
        ("loci", "paragraph text only", "all loci", {"loci": "all"}),
        ("sampling seed", "2", "1378", {"seed": 1378}),
    )
    base = ratios(latin)
    with open(out_dir / "unstated.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        header = [f"{t} {k} ratio" for t in ("Latin", "A", "B") for k in ("stem", "last-off")]
        writer.writerow(["step", "reviewed_convention", "other_reading", "blind_used_other"] + header)
        writer.writerow(["none", "all as reviewed", "", ""] + [f"{v:.3f}" for v in base])
        blind = ("no", "yes", "yes", "yes", "yes", "no", "no", "yes")
        for (step, reviewed, other, change), used in zip(steps, blind):
            writer.writerow([step, reviewed, other, used] + [f"{v:.3f}" for v in ratios(latin, **change)])


def main(out_dir):
    latin = latin_words()
    results, replay, counts = {}, {}, {}
    for loader in LOADERS:
        layouts = {"A": voynich("A", loader), "B": voynich("B", loader)}
        layouts["Latin"] = latin_layout(latin, layouts["B"])
        for text in TARGET:
            pairs = pairs_of(layouts[text])
            counts[loader, text] = len(pairs)
            results[loader, text] = summarize(measure(pairs, 1378, False))
            replay[loader, text] = summarize(measure(pairs, 2, True))

    with open(out_dir / "recount.txt", "w") as f:
        for loader in LOADERS:
            for text in TARGET:
                f.write(f"{loader} loader, {text}: {counts[loader, text]} pairs\n")
                for name, (value, se), (exact, _) in zip(NAMES, results[loader, text], replay[loader, text]):
                    f.write(f"  {name:16s} seed1378 {value:.5f} se {se:.5f}   seed2 {exact:.5f}\n")

    with open(out_dir / "checks.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T218", "recount", "tolerance", "deciding", "pass", "logged_loader", "logged_pass"])
        for text, targets in TARGET.items():
            for i, (name, target) in enumerate(zip(NAMES, targets)):
                half = 0.005 if "ratio" in name else 0.0005
                digits = 2 if "ratio" in name else 3
                row = [f"{text} {name}", f"{target:.{digits}f}"]
                cells = []
                for loader in LOADERS:
                    value, se = results[loader, text][i]
                    tolerance = 4 * math.sqrt(2) * se + half
                    cells.append((f"{value:.5f}", f"{tolerance:.5f}", "yes" if abs(value - target) <= tolerance else "no"))
                writer.writerow(row + [cells[0][0], cells[0][1], "yes", cells[0][2], cells[1][0], cells[1][2]])
        bars, calls = [], []
        for loader in LOADERS:
            latin_ratio = results[loader, "Latin"][2][0]
            bar = max(1.5, latin_ratio + 0.5)
            ratios = [results[loader, t][2][0] for t in "AB"]
            call = ("supported" if all(r >= bar for r in ratios) else
                    "refuted" if all(r <= latin_ratio + 0.2 for r in ratios) else "neither")
            bars.append(bar)
            calls.append(call)
        writer.writerow(["bar", "1.5", f"{bars[0]:.5f}", "exact", "yes", "yes" if f"{bars[0]:.1f}" == "1.5" else "no",
                         f"{bars[1]:.5f}", "yes" if f"{bars[1]:.1f}" == "1.5" else "no"])
        writer.writerow(["call", "supported", calls[0], "same", "yes", "yes" if calls[0] == "supported" else "no",
                         calls[1], "yes" if calls[1] == "supported" else "no"])
        for text, targets in OUT_OF_SCOPE:
            for name, target in zip(NAMES, targets):
                writer.writerow([f"{text} {name}", target, "", "", "no", "not run: out of scope", "", ""])

    with open(out_dir / "replay.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T218", "committed_loader", "committed_prints_same", "logged_loader", "logged_prints_same"])
        for text, targets in TARGET.items():
            for i, (name, target) in enumerate(zip(NAMES, targets)):
                digits = 2 if "ratio" in name else 3
                row = [f"{text} {name}", f"{target:.{digits}f}"]
                for loader in LOADERS:
                    value = replay[loader, text][i][0]
                    row += [f"{value:.5f}", "yes" if f"{value:.{digits}f}" == f"{target:.{digits}f}" else "no"]
                writer.writerow(row)

    unstated(latin, out_dir)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
