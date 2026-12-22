"""Reconstruct T303 loose-sheet controls with T289 and data from the S79 archive."""
import ast
import random
import re
from collections import Counter
from types import SimpleNamespace

from t282_sheets import fill
from t289_fuse import BEST, fabriquer
from t300_nest2 import layout
from vx import glyphs


def edit_table(repo):
    """Read the four S79 literal lists as data only."""
    path = repo / "research/2026-12-19-fabrication/fabriquer.py"
    names = {"RETOUCHES", "INITIALES", "FINALES", "COUPES"}
    data = SimpleNamespace()
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in names:
                setattr(data, key, ast.literal_eval(node.value))

    def revise(word, rng):
        padded = f"^{word}$"
        for _ in range(8):
            before, after = rng.choice(data.RETOUCHES)
            starts = [m.start() for m in re.finditer(f"(?={re.escape(before)})", padded)]
            if starts:
                at = rng.choice(starts)
                changed = padded[:at] + after + padded[at + len(before):]
                result = changed.strip("^$")
                if result != word and 1 <= len(result) <= 12:
                    return result
        return word

    data.retoucher = revise
    return data


def source(repo):
    """S79 B line lengths and reserve. Exclude uncertain tokens."""
    lengths, counts = [], Counter()
    active = False
    for row in (repo / "voynich_20261028/data/ZL3b-n.txt").read_text(encoding="latin1").split("\n"):
        if re.match(r"<f\w+>\s+<!", row):
            active = "$L=B" in row
            if active:
                lengths.append([])
        elif active and re.match(r"<f\w+\.\d+\w*,.P", row):
            text = re.sub(r"<![^>]*>", "", row.partition(">")[2])
            text = re.sub(r"<[^>]*>", " ", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = text.translate(str.maketrans("", "", "{}!%"))
            words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
            counts.update(words)
            if words:
                lengths[-1].append(len(words))
    return [p for p in lengths if len(p) >= 2], counts.most_common(BEST["reserve"])


def books(repo, words, info, order, pos, keep):
    data = edit_table(repo)
    lengths, reserve = source(repo)
    lay = layout(words, info, order)
    sizes = {k: len(words[k]) for k in keep}
    for seed in range(21, 26):
        rng = random.Random(seed)
        ranks = {}
        for q in sorted({x[0] for x in lay.values()}):
            sheets = sorted({x[2] for x in lay.values() if x[0] == q})
            rng.shuffle(sheets)
            ranks.update({(q, s): j for j, s in enumerate(sheets, 1)})

        def key(k):
            if k not in lay:
                return pos[k][0], 0, pos[k][1]
            q, _, s, half = lay[k]
            return pos[k][0], ranks[q, s], half * 2 + (k[1] == "v")

        book = {}
        for lang, start in (("A", seed), ("B", seed + 100)):
            keys = sorted((k for k in keep if info[k]["L"] == lang), key=key)
            need = sum(sizes[k] for k in keys)
            stream = []
            while len(stream) < need:
                pages = fabriquer(data, lengths, reserve, BEST, start, .8, 60)
                stream.extend(tuple(glyphs(w)) for pg in pages for line in pg for w in line if w)
                start += 1000
            book.update(fill(keys, sizes, stream))
        yield seed, book
