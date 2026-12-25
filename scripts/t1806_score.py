"""T1806: score one guess against the sealed truth; prints numbers only. Plan and format: results/t1806/README.md.
Usage: python3.14 -B -s t1806_score.py DATA TARGET GUESS   (TARGET: a cipher name, with or without _noisy)"""
import json, sys
from pathlib import Path

NORM = str.maketrans("jv", "iu")


def truth(path):
    """Lines of words of [glyphs, letter] from a unit record file."""
    return [[[[u[1], u[2]] for u in w] for w in json.loads(x)] for x in Path(path).read_text().splitlines()]


def read_guess(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines()]


def score(true_lines, guess_lines):
    """Word split: share of true words whose unit spans the guess has. Letters: T587's, a letter counts only in such a word."""
    if len(true_lines) != len(guess_lines):
        raise ValueError(f"guess has {len(guess_lines)} lines, cipher has {len(true_lines)}")
    words = right = units = hit = 0
    for i, (ws, guess) in enumerate(zip(true_lines, guess_lines)):
        spans, at = {}, 0
        for glyphs, letter in guess:
            if not glyphs or len(letter) > 1:
                raise ValueError(f"line {i + 1}: a unit needs glyphs and at most one letter")
            spans[at, at + len(glyphs)] = letter.translate(NORM); at += len(glyphs)
        if "".join(u[0] for u in guess) != "".join(u[0] for w in ws for u in w):
            raise ValueError(f"line {i + 1}: the guess's glyphs differ from the cipher's")
        at = 0
        for w in ws:
            mine = []
            for glyphs, letter in w:
                mine.append(((at, at + len(glyphs)), letter.translate(NORM))); at += len(glyphs)
            words += 1; units += len(w)
            if all(s in spans for s, _ in mine):
                right += 1; hit += sum(spans[s] == y for s, y in mine)
    return dict(acc=hit / units, split=right / words, words=words, units=units)


if __name__ == "__main__":
    data, target, guess = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    print(json.dumps(dict(target=target, **score(truth(data / "sealed" / f"{target.removesuffix('_noisy')}.units.jsonl"), read_guess(guess)))))
