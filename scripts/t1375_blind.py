import re, sys
from collections import Counter
from pathlib import Path

SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"


def words(text):
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def load():
    paras = {"A": [], "B": []}
    lang = page = None
    open_para = None
    for raw in SRC.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s", raw)
        if head:
            found = re.search(r"\$L=(\w)", raw)
            lang, open_para = (found.group(1) if found else None), None
            continue
        locus = re.match(r"<f\w+\.\w+,(.)(\w)\w?[^>]*>\s+(.*)", raw)
        if not locus or locus.group(2) != "P" or lang not in paras:
            continue
        text = locus.group(3)
        if "<%>" in text or open_para is None:
            open_para = []
            paras[lang].append(open_para)
        open_para.append(words(text))
        if "<$>" in text:
            open_para = None
    return paras


def glyphs(word):
    return len(re.findall(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.", word))


def main():
    for lang, paras in load().items():
        seen = Counter(w for p in paras for line in p for w in line)
        groups = {"S1": [], "MID": [], "S2": [], "F3": []}
        for para in paras:
            first, rest = para[0], para[1:]
            groups["S1"] += first[1:2]
            groups["F3"] += first[2:]
            for line in rest:
                groups["MID"] += line[1:-1]
                groups["S2"] += line[1:2]
        groups = {k: [w for w in v if "p" not in w and "f" not in w] for k, v in groups.items()}
        target = Counter(map(glyphs, groups["S1"]))
        for name, group in groups.items():
            total, once = Counter(), Counter()
            for w in group:
                total[glyphs(w)] += 1
                once[glyphs(w)] += seen[w] == 1
            weight = sum(n for k, n in target.items() if total[k])
            matched = sum(n * once[k] / total[k] for k, n in target.items() if total[k]) / weight
            print(f"{lang},{name},{len(group)},{sum(map(glyphs, group)) / len(group):.2f},"
                  f"{100 * sum(once.values()) / len(group):.1f},{100 * matched:.1f}")


main()
