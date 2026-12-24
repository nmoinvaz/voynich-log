"""Count the characters the T641 splitter breaks at that the plan keeps, per T652 candidate.
Usage: t1552_signs.py DL"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DL = Path(sys.argv[1])
sys.argv = [sys.argv[0], "", "", "", str(DL)]
import t663_lines as lines
import t1552_ordinary as kept

src = lines.src
OUT = HERE.parent / "results/t1552"


def admitted():
    text = (src.ROOT / "candidates.md").read_text()
    return {r.split("|")[1].strip() for r in text.splitlines() if r.endswith("| yes |")}


splitter_of = [None]


def run(splitter):
    """Per witness: tokens, and the break characters and Co characters in the strings split."""
    pending, tokens, breaks, co, cut_lines = [], Counter(), defaultdict(Counter), Counter(), Counter()
    extra, alone = Counter(), Counter()

    def words(line):
        out = splitter(line)
        pending.append((line, out))
        return out

    src.old.words = words
    splitter_of[0] = committed
    for key, _, block, _ in lines.sources(DL):
        for line, out in pending:
            tokens[key] += len(out)
            for chunk in line.split():
                n, m = len(splitter_of[0](chunk)), len(kept.words(chunk))
                extra[key] += max(0, n - m)
                alone[key] += not n and bool(m)
            base = unicodedata.normalize("NFD", line.casefold())
            hit = 0
            for c in base:
                cat = unicodedata.category(c)
                if not (c.isalpha() or cat.startswith("M") or c.isspace()):
                    breaks[key][c] += 1
                    hit += cat == "Co"
            co[key] += hit
            cut_lines[key] += bool(hit)
        pending.clear()
    return tokens, breaks, co, cut_lines, extra, alone


def save(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    global committed
    committed = src.old.words
    a, breaks, co, cut, extra, alone = run(committed)
    b, _, co2 = run(kept.words)[:3]
    if co != co2 or set(a) != set(b):
        raise ValueError("the two passes read different strings")
    yes = admitted()
    keys = sorted(a, key=lambda k: (k[0], len(k), k))
    head = "witness admitted co_characters lines_with_co tokens_committed tokens_signs_kept tokens_gained gained_percent extra_from_cut_words sign_only_words_dropped other_nonpunct_breaks tironian_et".split()
    rows = []
    for k in keys:
        other = sum(n for c, n in breaks[k].items()
                    if unicodedata.category(c) != "Co" and not unicodedata.category(c).startswith("P"))
        rows.append([k, int(k in yes), co[k], cut[k], a[k], b[k], a[k] - b[k],
                     f"{100 * (a[k] - b[k]) / b[k]:.2f}", extra[k], alone[k], other, breaks[k]["⁊"]])
    total = [sum(r[i] for r in rows) for i in (1, 2, 3, 4, 5, 6)]
    rows.append(["all", *total, f"{100 * total[-1] / total[-2]:.2f}",
                 *(sum(r[i] for r in rows) for i in (8, 9, 10, 11))])
    save("signs.csv", [head, *rows])
    chars = Counter()
    for k in keys:
        for c, n in breaks[k].items():
            chars[c] += n
    save("chars.csv", [["codepoint", "category", "name", "total", "witnesses"]] + [
        [f"U+{ord(c):04X}", unicodedata.category(c), unicodedata.name(c, ""), n,
         " ".join(f"{k}:{breaks[k][c]}" for k in keys if breaks[k][c])]
        for c, n in sorted(chars.items(), key=lambda x: ord(x[0]))])
    for r in [head, *rows]:
        print(",".join(map(str, r)))


if __name__ == "__main__":
    main()
