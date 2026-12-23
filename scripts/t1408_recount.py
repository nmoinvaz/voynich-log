"""Blind first pass: odd-even word contrast on ZL3b paragraph lines with edge words dropped."""
import csv, math, random, re, sys
from collections import Counter
from pathlib import Path

SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
OUT = Path(__file__).resolve().parent.parent / "results/t1408"
SEED, DRAWS = 1408, 200
PAGE = re.compile(r"^<(f\w+)>\s*(.*)")
LOCUS = re.compile(r"^<(f\w+)\.\d+\w*,[^A-Z]*([A-Z])\w*>\s*(.*)")


def words(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", "*", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def load():
    lang, lines = {}, {"A": [], "B": []}
    for raw in SRC.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#"):
            continue
        if m := LOCUS.match(raw):
            page, kind, text = m.groups()
            if kind == "P" and lang.get(page) in lines:
                w = words(text)
                if len(w) >= 7:
                    lines[lang[page]].append(w)
        elif m := PAGE.match(raw):
            v = re.search(r"\$L=(\w)", m.group(2))
            lang[m.group(1)] = v.group(1) if v else None
    return lines


def js(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for k in sorted(a.keys() | b.keys()):
        p, q = a[k] / na, b[k] / nb
        mid = (p + q) / 2
        if p:
            total += p * math.log2(p / mid) / 2
        if q:
            total += q * math.log2(q / mid) / 2
    return total


def split_js(kept, labels):
    c = (Counter(), Counter())
    for line, lab in zip(kept, labels):
        for word, g in zip(line, lab):
            c[g][word] += 1
    return js(*c)


def measure(lines):
    kept = [w[2:-2] for w in lines]
    parity = [[(3 + i) % 2 for i in range(len(w))] for w in kept]
    block = [[(i // 2) % 2 for i in range(len(w))] for w in kept]
    x, b = split_js(kept, parity), split_js(kept, block)
    rng = random.Random(SEED)
    null = []
    for _ in range(DRAWS):
        labels = [lab[:] for lab in parity]
        for lab in labels:
            rng.shuffle(lab)
        null.append(split_js(kept, labels))
    m = sum(null) / DRAWS
    s = math.sqrt(sum((v - m) ** 2 for v in null) / (DRAWS - 1))
    return dict(lines=len(lines), kept_words=sum(map(len, kept)), parity_js=x, block_js=b,
                null_mean=m, null_sd=s, parity_ratio=x / m, block_ratio=b / m,
                hits=sum(v < x for v in null), block_hits=sum(v < b for v in null),
                max_ratio=max(null) / m, draws=DRAWS)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "blind.csv"
    rows = [(lang, measure(lines)) for lang, lines in load().items()]
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["language"] + list(rows[0][1]))
        for lang, r in rows:
            w.writerow([lang] + [f"{v:.8f}" if isinstance(v, float) else v for v in r.values()])
    print(out.read_text())


if __name__ == "__main__":
    main()
