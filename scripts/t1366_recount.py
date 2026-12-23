"""Blind recount of T191 from its report, task row and F193."""
import os
import random
import re
import sys

PATH = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")


def words(text):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}' \t]", "", text)
    return [w for w in re.split(r"[.,]", text) if w]


def paragraphs(path):
    paras = {"A": [], "B": []}
    lang, para = {}, None
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.rstrip("\n")
            if raw.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
            if head:
                found = re.search(r"\$L=(\w)", head[2])
                lang[head[1]] = found[1] if found else None
                para = None
                continue
            locus = re.match(r"<(f\w+)\.[^,]*,.(\w+)[^>]*>\s+(.*)", raw)
            if not locus or not locus[2].startswith("P"):
                continue
            page, text = locus[1], locus[3]
            if "<%>" in text:
                para = []
            if para is None:
                continue
            para.append(words(text))
            if "<$>" in text:
                if lang.get(page) in paras and len(para) >= 4:
                    paras[lang[page]].append(para)
                para = None
    return paras


def sums(line):
    kept = [w for w in line[1:] if "?" not in w]
    return sum(len(GLYPH.findall(w)) for w in kept), len(kept)


def measure(rows, picks):
    g2 = n2 = g3 = n3 = 0
    for row, pick in zip(rows, picks):
        for i, (g, n) in enumerate(row):
            if i == pick:
                g2, n2 = g2 + g, n2 + n
            else:
                g3, n3 = g3 + g, n3 + n
    return g2 / n2, g3 / n3


def main():
    draws = int(sys.argv[1])
    paras = paragraphs(PATH)
    print("language,paragraphs,line2_words,later_words,line2,later,difference,hits,draws,p")
    for language in "AB":
        rows = [[sums(line) for line in para[1:]] for para in paras[language]]
        line2, later = measure(rows, [0] * len(rows))
        observed = line2 - later
        rng = random.Random(1366)
        hits = 0
        for _ in range(draws):
            a, b = measure(rows, [rng.randrange(len(row)) for row in rows])
            hits += a - b >= observed - 1e-12
        n2 = sum(row[0][1] for row in rows)
        n3 = sum(n for row in rows for _, n in row[1:])
        print(f"{language},{len(rows)},{n2},{n3},{line2:.6f},{later:.6f},{observed:.6f},"
              f"{hits},{draws},{(hits + 1) / (draws + 1):.6f}")


if __name__ == "__main__":
    main()
