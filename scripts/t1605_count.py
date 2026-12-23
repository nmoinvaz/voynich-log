"""Blind T1605 counts, built from results/t1605/plan.md."""
import collections
import html
import math
import os
import re
import sys
import unicodedata

ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
APULEIUS = os.path.expanduser("~/Source/voynich-research/voynich_phase28/sources/apuleius.xml")

# Ptolemy's mean daily motions, degrees and base-60 fractions
RATES = {"sun": (0, 59, 8, 17, 13, 12, 31), "moon": (13, 10, 34, 58, 33, 30, 30)}


def voynich_words():
    words = []
    with open(ZL, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"<f[^>.]+\.[^>]*>\s*(.*)", line.rstrip("\n"))
            if not m:
                continue
            text = re.sub(r"<![^>]*>", "", m.group(1))
            text = text.replace("<->", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
            text = text.replace("{", "").replace("}", "")
            text = re.sub(r"@\d+;", "", text)
            for w in re.split(r"[.,\s]+", text):
                if "?" in w:
                    continue
                w = re.sub(r"[^a-z]", "", w.lower())
                if w:
                    words.append(w)
    return words


def latin_words(n):
    with open(APULEIUS, encoding="utf-8") as f:
        text = f.read()
    text = text[text.index("<body"):text.index("</body>")]
    text = re.sub(r"<note\b[^>]*/>", " ", text)
    text = re.sub(r"<note\b[^>]*>.*?</note>", " ", text, flags=re.S)
    text = re.sub(r"<[^>]*>", " ", text)
    text = unicodedata.normalize("NFD", html.unescape(text).lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    words = re.findall(r"[a-z]+", text)
    if len(words) < n:
        raise SystemExit(f"Latin has only {len(words)} words, need {n}")
    return words[:n]


def mean_motion(rate, count):
    scale = 60 ** (len(rate) - 1)
    daily = sum(d * 60 ** (len(rate) - 1 - i) for i, d in enumerate(rate))
    for n in range(1, count + 1):
        seconds = (n * daily) % (360 * scale) // (scale // 3600)
        deg, rest = divmod(seconds, 3600)
        yield (deg // 60, deg % 60, rest // 60, rest % 60)


def sine_table():
    for arg in range(1, 90 * 60 + 1):
        seconds = round(60 * math.sin(math.radians(arg / 60)) * 3600)
        yield tuple(divmod(arg, 60))
        yield (seconds // 3600, seconds // 60 % 60, seconds % 60)


def one_sign(d):
    return (f"d{d}",)


def letters(d):
    if d == 0:
        return ("zero",)
    tens, units = divmod(d, 10)
    return ((f"t{tens}",) if tens else ()) + ((f"u{units}",) if units else ())


def wedges(d):
    if d == 0:
        return ("zero",)
    tens, units = divmod(d, 10)
    return ("ten",) * tens + ("one",) * units


STYLES = {"one sign per digit": one_sign, "letter numerals": letters, "wedge tallies": wedges}
UNITS = ("digit = word", "whole number = word")


def table_words(numbers, style, unit):
    for number in numbers:
        if unit == "digit = word":
            for d in number:
                yield style(d)
        else:
            yield tuple(g for d in number for g in style(d))


def entropy(counts):
    total = sum(counts.values())
    if not total:
        return 0.0
    return -sum(c / total * math.log2(c / total) for c in sorted(counts.values())) + 0.0


def measure(words):
    counts = collections.Counter(words)
    ranked = sorted(counts.values(), reverse=True)
    glyphs = collections.Counter(g for w in words for g in w)
    pairs = collections.Counter((a, b) for w in words for a, b in zip(w, w[1:]))
    firsts = collections.Counter(g for w in words for g in w[:-1])
    n = len(words)
    same = sum(a == b for a, b in zip(words, words[1:]))
    return {
        "words": n,
        "types": len(counts),
        "hapax_types": sum(c == 1 for c in ranked),
        "once_pct": 100 * sum(c == 1 for c in ranked) / len(counts),
        "top10_hits": sum(ranked[:10]),
        "top10_pct": 100 * sum(ranked[:10]) / n,
        "top60_pct": 100 * sum(ranked[:60]) / n,
        "glyphs_per_word": sum(glyphs.values()) / n,
        "distinct_glyphs": len(glyphs),
        "h1": entropy(glyphs),
        "h2": entropy(pairs) - entropy(firsts) + 0.0,
        "same_hits": same,
        "same_pct": 100 * same / (n - 1),
        "max_word_glyphs": max(map(len, words)),
    }


def rows():
    voynich = voynich_words()
    n = len(voynich)
    yield "Voynich ZL", measure(voynich)
    yield "Latin prose (Apuleius)", measure(latin_words(n))
    sine = list(sine_table())
    tables = {name: list(mean_motion(rate, n)) for name, rate in RATES.items()}
    for name, label in (("sun", "sun mean motion"), ("moon", "moon mean motion"),
                        ("sine", "sine table")):
        for style_name, style in STYLES.items():
            for unit in UNITS:
                if name == "sine":
                    words = list(table_words(sine, style, unit))
                else:
                    words = list(table_words(tables[name], style, unit))[:n]
                yield f"{label}, {style_name}, {unit}", measure(words)


def main():
    header = None
    for text, m in rows():
        if header is None:
            header = list(m)
            print(",".join(["text"] + header))
        cells = [f"{v:.6f}" if isinstance(v, float) else str(v) for v in m.values()]
        sys.stdout.write(f'"{text}",' + ",".join(cells) + "\n")


if __name__ == "__main__":
    main()
