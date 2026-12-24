"""Blind recount of D for the Voynich from the transcriptions, from the reports' wording only."""
import collections
import csv
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".").replace("<%>", "").replace("<$>", "")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", "*", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def paragraphs(path, language):
    """Paragraphs of a Currier language, each a list of word lists."""
    pages, current, lang = [], [], None
    for raw in Path(path).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[^.>]+)>\s+<!(.*)>", raw)
        if head:
            if current:
                pages.append(current)
                current = []
            found = re.search(r"\$L=(\w)", head.group(2))
            lang = found.group(1) if found else None
            continue
        line = re.match(r"<f[^,>]+,(.)(\w)(\w)>\s*(.*)", raw)
        if not line or line.group(2) != "P" or lang != language:
            continue
        text = line.group(4)
        if "<%>" in text and current:
            pages.append(current)
            current = []
        words = clean(text)
        if words:
            current.append(words)
        if "<$>" in text:
            pages.append(current)
            current = []
    if current:
        pages.append(current)
    return [p for p in pages if p]


def length(word):
    return len(re.findall(r"cth|ckh|cph|cfh|ch|sh|.", word))


def measure(paras):
    interior = collections.Counter(w for p in paras for line in p for w in line[1:-1])
    main, final = [], []
    for para in paras:
        lines = [list(line) for line in para]
        bad = [False] * len(lines)
        for i in range(1, len(lines)):
            first, last = lines[i][0], para[i - 1][-1]
            if interior[first] == 0 or interior[last + first] > interior[first]:
                bad[i] = True
        for i, line in enumerate(lines):
            words = line[1:] if bad[i] else line
            if len(words) < 4:
                continue
            if i == len(lines) - 1:
                final.append((words, bad[i]))
            elif not bad[i + 1]:
                main.append((words, bad[i]))
    sd = statistics.pstdev([length(w) for words, _ in main for w in words])

    def gap(rows, pick):
        values = []
        for words, cut in rows:
            if pick == 0 and cut:
                continue
            rest = words[:pick] + words[pick + 1:] if pick >= 0 else words[:-1]
            values.append(length(words[pick]) - statistics.fmean(map(length, rest)))
        return statistics.fmean(values) / sd

    return {"lines": len(main), "final_lines": len(final), "D": gap(main, -1),
            "final_D": gap(final, -1), "first_D": gap(main, 0)}


if __name__ == "__main__":
    dl = ROOT / "dl" / "ivtff"
    for name in ("ZL3b-n", "IT2a-n"):
        for language in "AB":
            r = measure(paragraphs(dl / f"{name}.txt", language))
            print(name, language, r["lines"], r["final_lines"],
                  f"{r['D']:+.4f} {r['final_D']:+.4f} {r['first_D']:+.4f}")
