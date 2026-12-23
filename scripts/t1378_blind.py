"""Blind first pass of the T218 recount: stem link excess over word link excess."""
import math
import random
import re
import statistics
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")


def voynich(language, keep_braces=True):
    lines, page_language = [], None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(1))
            page_language = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^.>]+\.\w+,.(\w)\w?>\s+(.*)", raw)
        if not locus or locus.group(1) != "P" or page_language != language:
            continue
        text = re.sub(r"<!.*?>|<%>|<\$>", "", locus.group(2))
        text = re.sub(r"<.*?>", ".", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if not keep_braces else text.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        lines.append([w if re.fullmatch("[a-z]+", w) else None for w in words])
    return lines


def latin():
    xml = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    lines, total = [], 0
    for verse in re.findall(r"<seg[^>]*type=['\"]verse['\"][^>]*>(.*?)</seg>", xml, re.S):
        words = re.findall(r"[^\W\d_]+", verse.lower())[: 35000 - total]
        lines.append(words)
        total += len(words)
        if total >= 35000:
            break
    return lines


def pairs_of(lines):
    return [(a, b) for line in lines for a, b in zip(line, line[1:]) if a and b]


def mutual_information(xs, ys):
    n = len(xs)
    joint, left, right = Counter(zip(xs, ys)), Counter(xs), Counter(ys)
    return sum(c / n * math.log2(c * n / (left[x] * right[y])) for (x, y), c in joint.items())


def measure(pairs, strip_first, strip_last, seed, samples=10, size=4000, shuffles=5):
    rng = random.Random(seed)
    forms = {"word": lambda w: w, "stem": strip_first, "last": strip_last}
    values = {name: [] for name in forms}
    for _ in range(samples):
        sample = rng.sample(pairs, size)
        orders = [rng.sample(range(size), size) for _ in range(shuffles)]
        for name, form in forms.items():
            xs = [form(a) for a, _ in sample]
            ys = [form(b) for _, b in sample]
            null = [mutual_information(xs, [ys[i] for i in order]) for order in orders]
            values[name].append(mutual_information(xs, ys) - statistics.mean(null))
    return values


def summarize(values):
    n = len(values["word"])
    word = statistics.mean(values["word"])
    out = {}
    for name, column in values.items():
        mean = statistics.mean(column)
        out[name] = (mean, statistics.stdev(column) / math.sqrt(n))
        if name != "word":
            ratio = mean / word
            residual = [(s - ratio * w) / word for s, w in zip(column, values["word"])]
            out[name + "_ratio"] = (ratio, statistics.stdev(residual) / math.sqrt(n))
    return out


def texts(keep_braces):
    voynich_first = lambda w: tuple(GLYPH.findall(w)[1:])
    voynich_last = lambda w: tuple(GLYPH.findall(w)[:-1])
    yield "Latin", pairs_of(latin()), lambda w: w[1:], lambda w: w[:-1]
    for language in "AB":
        yield language, pairs_of(voynich(language, keep_braces)), voynich_first, voynich_last


def main():
    for keep_braces in (True, False):
        print("braces kept" if keep_braces else "braces deleted")
        for name, pairs, first, last in texts(keep_braces):
            result = summarize(measure(pairs, first, last, seed=1378))
            print(name, "pairs", len(pairs))
            for key, (value, se) in result.items():
                print(f"  {key:11s} {value:.5f} se {se:.5f}")


if __name__ == "__main__":
    main()
