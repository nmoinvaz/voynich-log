"""T621. Apply the T375 line-end test to rare codes and plume slots."""
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t375_final_forms as forms
import t383_context as marks
from t328_gap_junction import lines
from vx import glyphs

CODES = ("@175;", "@243;")


def read(rows, rare=True):
    """T328's running lines with whole numeric glyphs retained."""
    languages = {}
    out = []
    for raw in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            languages[header[1]] = header[2]
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in languages:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".GAP.")
        start, end = "<%>" in text or m[2] == "@", "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        words, gaps, gap = [], [], False
        for word in text.replace(",", ".").split("."):
            if word == "GAP":
                gap = True
            elif re.fullmatch(r"(?:[a-z]|@[0-9]{3};)+" if rare else "[a-z]+", word):
                units = []
                for part in re.split(r"(@[0-9]{3};)", word):
                    units.extend([part] if part.startswith("@") else glyphs(part))
                gaps.append(gap and bool(words))
                words.append(units)
                gap = False
        if words:
            out.append((languages[m[1]], m[1], words, gaps, start, end))
    return out


def slots(ends):
    cmap = marks.CLASSES["plume"]
    for head, last, pos in ends:
        word = head + (last,)
        frame = tuple(cmap[g][0] if g in cmap else g for g in word)
        for i, g in enumerate(word):
            if g in cmap:
                yield (frame, i), g, pos


def score(rows, seed, targets):
    result = forms.side(rows, random.Random(seed), forms.NPERM)
    counts = Counter((g, p) for _, g, p in rows)
    passed = set()
    for g in sorted(set(targets) | set(result["G"])):
        if g not in result["G"]:
            print(f"| {g} | 0 | 0 | 0 | — | — | — | — | Absent |")
            continue
        value = result["ex"]["line"][0][g]
        z = result["z"]["line"][g]
        gap = result["ex"]["gap"][0][g]
        zg = result["z"]["gap"][g]
        call = "Below"
        if value >= forms.MINEX and z >= forms.MINZ:
            passed.add(g)
            call = "Both" if zg >= forms.REPZ else "Line"
        if g in targets or g in passed:
            print(f"| {g} | {counts[g,'in']} | {counts[g,'line']} | {counts[g,'gap']} | "
                  f"{value:+.5f} | {z:+.2f} | {gap:+.5f} | {zg:+.2f} | {call} |", flush=True)
    return passed


def heading(name):
    print(f"\n## {name}\n")
    print("| Glyph | Inner | Line | Gap | Line excess | z | Gap excess | z | Screen |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---|")


def main(path, mutate):
    rows = path.read_text().splitlines()
    toy = read(["<f1r> <! $L=A>", "<f1r.1,@P> aii@175;<->o@243;<$>"])
    if toy != [("A", "f1r", [["a", "i", "i", CODES[0]], ["o", CODES[1]]], [False, True], True, True)]:
        raise ValueError("numeric glyph or gap lost")
    if read(rows, False) != lines(path):
        raise ValueError("baseline differs from T328")
    manuscript = read(rows)
    ends = forms.tokens(manuscript, "end")
    plumes = list(slots(ends))
    rng = random.Random(621)
    print("# T621 · Counts and centered excess shares")
    for i, (name, tokens, targets) in enumerate([("Finals", ends, CODES), ("Plumes", plumes, ("ch",))]):
        base = forms.shuffled(tokens, rng)
        heading(name + " shuffled")
        if score(base, 6210 + i, targets).intersection(targets):
            raise ValueError("shuffled candidate passed")
        planted = list(base)
        if not mutate:
            for j, (h, g, pos) in enumerate(base):
                if pos != "line":
                    continue
                if i == 0:
                    u = rng.random()
                    g = CODES[0] if u < .1 else CODES[1] if u < .2 else g
                else:
                    g = "ch"
                planted[j] = (h, g, pos)
        heading(name + " planted")
        if not set(targets).issubset(score(planted, 6212 + i, targets)):
            raise ValueError("plant missed")
    heading("Manuscript finals")
    score(ends, 6214, (*CODES, "m"))
    heading("Manuscript plumes")
    score(plumes, 6215, ("ch", "sh"))
    aii = Counter(p for h, g, p in ends if h[-3:] == tuple("aii") and g == CODES[0])
    print("\n| Final @175; after aii | Inner | Line | Gap |\n|---|---:|---:|---:|")
    print(f"| Count | {aii['in']} | {aii['line']} | {aii['gap']} |")

    # T374 requires a nonempty head. List the excluded singletons as well.
    print("\n## Numeric code audit before the length filter\n")
    print("| Page | Word | Position | Eligible |\n|---|---|---|---|")
    for _, pg, words, gaps, _, en in manuscript:
        for i, word in enumerate(words):
            if word[-1] not in CODES:
                continue
            if i + 1 == len(words):
                pos = "paragraph end" if en else "line"
            else:
                pos = "gap" if gaps[i+1] else "in"
            eligible = len(word) > 1 and pos != "paragraph end"
            print(f"| {pg} | {''.join(word)} | {pos} | {'yes' if eligible else 'no'} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt", "--mutate=no-plant" in sys.argv)
