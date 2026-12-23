"""Independent within-line space predictions."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

GLYPH = re.compile("c[tkpf]h|[cs]h|[a-z]")


def parse(rows):
    group = None
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>", row)
        if header:
            tag = re.search(r"\$L=([AB])\b", row)
            group = (tag[1], header[1]) if tag else None
        loc = re.match(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?>\s*(.*)", row)
        if not group or not loc or loc[2] != group[1]:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", loc[3])
        text = re.sub(r"<[^>]*>|[{}]", "", text.replace("<->", "."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]", text)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            yield group[0], loc[1], words


def samples(lines):
    for words in lines:
        signs, spaces = [], set()
        for word in words:
            signs.extend(word)
            spaces.add(len(signs))
        for i in range(2, len(signs)-1):
            yield tuple(signs[i-2:i+2]), i in spaces


def safe(a, b):
    return a/b if b else 0.0


def measures(counts):
    tp, fp, fn, tn = (counts[k] for k in ("tp", "fp", "fn", "tn"))
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=safe(tp, tp+fp),
                recall=safe(tp, tp+fn), f1=safe(2*tp, 2*tp+fp+fn))


def classify(train, test):
    plus, minus = Counter(), Counter()
    for key, space in train:
        (plus if space else minus)[key] += 1
    c = Counter()
    for key, actual in test:
        yes, no = plus[key], minus[key]
        if yes == no:
            c["ties" if yes else "unseen"] += 1
        prediction = yes > no
        c[("t" if prediction == actual else "f") + ("p" if prediction else "n")] += 1
    return dict(train=plus.total()+minus.total(), contexts=len(plus.keys() | minus.keys()),
                unseen=c["unseen"], ties=c["ties"], **measures(c))


def write(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        output = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        output.writeheader()
        output.writerows(rows)


def run(data, out):
    parsed = list(parse((data/"ZL3b-n.txt").read_text().splitlines()))
    summary = []
    for lang in "AB":
        pairs = [(name, words) for label, name, words in parsed if label == lang]
        lines = [line for _, line in pairs]
        split = len(lines)//2
        result = classify(samples(lines[:split]), samples(lines[split:]))
        summary.append(dict(language=lang, lines=len(lines), words=sum(map(len, lines)),
                            glyphs=sum(len(w) for row in lines for w in row),
                            split=split, first_test=pairs[split][0], **result))
    write(out/"summary.csv", summary)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def test(mutate):
    rows = ["<f1v> $L=A", "<f1v.1,@P0> <%>a,{ckh}[ch:s]<->d.??<$>",
            "<f1v.2,+L0> a.b", "<f2r> $L=B", "<f2r.1,@P0> ab.cd"]
    parsed = list(parse(rows))
    require([g for g, _, _ in parsed] == ["A", "B"], "groups")
    require(list(samples([v for _, _, v in parsed])) ==
            [(("a", "ckh", "ch", "d"), False), (tuple("abcd"), not mutate)], "edges")
    model = classify([("a", True), ("b", True), ("b", False)],
                     [("a", True), ("a", False), ("b", True), ("c", False)])
    require(model["unseen"] == model["ties"] == 1, "fallback")
    require(all(model[k] == 1 for k in ("tp", "fp", "fn", "tn")), "matrix")
    require(model["precision"] == model["recall"] == model["f1"] == 0.5, "scores")
    require(measures(Counter(tp=2, fn=1))["f1"] == .8, "harmonic mean")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
