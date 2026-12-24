"""T1760: does a scribe pick a word's abbreviated or full form by how the previous word ended?

Method: results/t1760/plan.md.

Usage: t1760.py check
       t1760.py counts|control|score|sides DL OUT
       t1760.py size|forecast OUT

T1758 does the counting and testing. This file changes the side, the place cells and the seeds.
"""
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1758 as s  # noqa: E402

M, t = s.M, s.t
NULL_SEED = 1760
FORECAST_SEED, CONTROL_SEED, SIZE_SEED, TYPE_SEED, LETTER_SEED, CLUSTER_SEED, CLASS_SEED = (
    17601, 17602, 17603, 17604, 17605, 17606, 17607)
MARK = "*"
MID_LINE, LINE_FINAL = 0, 1


class Null(s.Null):
    def __init__(self, margins, perms=s.PERMS, seed=NULL_SEED):
        super().__init__(margins, perms, seed)


# T1758's steps look these up when they run
s.Null = Null
s.FORECAST_SEED, s.CONTROL_SEED, s.SIZE_SEED = FORECAST_SEED, CONTROL_SEED, SIZE_SEED
s.PINS["scripts/t1758.py"] = "b1049ac1345466b0bb79aae9fc98554fbc677d50dfe89ea4ff62ce7918c42df4"


# the previous word

def last_letter(word, german, expanded=False, ij=False):
    """The last letter of a previous word, MARK if it ends in an abbreviation mark, or None.

    `expanded` reads the recorded expansion. `ij` reads a final `ij` as ending in `i`."""
    form, abbreviated, expansion = word
    if form is None:
        return None
    if expanded and abbreviated and expansion is not None:
        form = expansion
    text = unicodedata.normalize("NFD", form)
    if german:
        text = "".join(c for c in text if c not in M.GERMAN_VOWEL_MARKS)
    while text and unicodedata.category(text[-1])[0] == "M" and not M.is_mark(text[-1]):
        text = text[:-1]
    if not text:
        return None
    if M.is_mark(text[-1]):
        return MARK
    if unicodedata.category(text[-1])[0] != "L":
        return None
    return "i" if ij and text.endswith("ij") else text[-1]


# units and cells

def units(manuscripts, min_words=2, **reading):
    """Every twin token with a readable previous word, and the number left out per manuscript.

    A unit is ((manuscript, page, twin, place), label, last letter, previous word)."""
    out, left_out = [], Counter()
    for key, (ms, twins) in manuscripts.items():
        number = {word: i for i, word in enumerate(twins)}
        german = ms["language"] == "German"
        for line in ms["lines"]:
            page, words = line[0], line[1]
            if len(words) < min_words:
                continue
            for i in range(1, len(words)):
                kind = t.type_of(words[i])
                if not kind or kind[0] not in number:
                    continue
                letter = last_letter(words[i - 1], german, **reading)
                if letter is None:
                    left_out[key] += 1
                    continue
                place = LINE_FINAL if i == len(words) - 1 else MID_LINE
                out.append(((key, page, number[kind[0]], place), kind[1], letter, words[i - 1][0]))
    return out, left_out


def counts_record(manuscripts):
    rows, left_out = units(manuscripts)
    cells = s.cells_of(rows)
    out = {}
    for key, (ms, twins) in manuscripts.items():
        mine = [r for r in rows if r[0][0] == key]
        chosen = sorted(c for c in cells if c[0] == key and s.informative(*cells[c][:3]))
        out[key] = {
            "language": ms["language"], "twins": len(twins), "units": len(mine),
            "units_line_final": sum(r[0][3] == LINE_FINAL for r in mine),
            "units_left_out": left_out[key],
            "units_after_vowel": sum(r[2] in s.VOWELS for r in mine),
            "units_after_mark": sum(r[2] == MARK for r in mine),
            "units_abbreviated": sum(r[1] for r in mine),
            "previous_last_letters": dict(sorted(Counter(r[2] for r in mine).items())),
            "cells": sum(c[0] == key for c in cells), "informative_cells": len(chosen),
            "informative_units": sum(cells[c][0] for c in chosen),
            # page, twin number, place, tokens, after a vowel, abbreviated
            "informative": [[*c[1:], *cells[c][:3]] for c in chosen]}
    return out


def counts(dl, out):
    t.dump(out, "counts.json", counts_record(s.load(dl)))


def checked(dl, out):
    """The manuscripts, their units and cells, after checking them against the committed counts."""
    manuscripts = s.load(dl)
    if counts_record(manuscripts) != t.load_json(out, "counts.json"):
        raise ValueError("counts differ from the committed file")
    rows, _ = units(manuscripts)
    return manuscripts, rows


s.checked = checked


# readings that do not decide

def class_of(letter):
    return "mark" if letter == MARK else "vowel" if letter in s.VOWELS else "consonant"


def sides(dl, out):
    observed = t.load_json(out, "score.json")["deciding"]
    manuscripts, rows = checked(dl, out)

    def only(keep):
        return s.reading([r for r in rows if keep(r)])

    def reread(**options):
        return s.reading(units(manuscripts, **options)[0])

    held = s.types_held(rows, seed=TYPE_SEED)
    held = {k.replace("next_word", "previous_word"): v for k, v in held.items()}
    languages = sorted({ms["language"] for ms, _ in manuscripts.values()})
    data = {
        "last_letter_in_full": s.letters_of(rows, seed=LETTER_SEED),
        "three_classes": s.letters_of([(r[0], r[1], class_of(r[2]), r[3]) for r in rows], seed=CLASS_SEED),
        "without_mark_ending_words": only(lambda r: r[2] != MARK),
        "previous_word_type_held": held,
        "phrase_leans": s.phrase_copies(rows, seed=CLUSTER_SEED),
        "mantel_haenszel_z": s.normal_test(rows),
        "deciding_log_odds_ratio": observed["log_odds_ratio"],
        "per_manuscript": {k: only(lambda r: r[0][0] == k) for k in manuscripts},
        "without_H1": only(lambda r: r[0][0] != "H1"),
        "by_language": {x: only(lambda r: manuscripts[r[0][0]][0]["language"] == x) for x in languages},
        "mid_line_only": only(lambda r: r[0][3] == MID_LINE),
        "line_final_only": only(lambda r: r[0][3] == LINE_FINAL),
        "lines_of_4_words_or_more": reread(min_words=t.MIN_WORDS),
        "previous_word_as_expanded": reread(expanded=True),
        "final_ij_read_as_a_vowel": reread(ij=True),
    }
    t.dump(out, "sides.json", data)


def check():
    s.check()
    word = lambda form, abbreviated=False, expansion=None: (form, abbreviated, expansion)
    last = lambda w, german=False, **o: last_letter(w, german, **o)
    assert last(word("ende")) == "e" and last(word("den")) == "n" and last(word(None)) is None
    assert last(word("d\u0113", True, "den")) == MARK and last(word("d\u0113", True, "den"), expanded=True) == "n"
    assert last(word("\u204a", True, "ende")) == MARK and last(word("\u204a", True, "ende"), expanded=True) == "e"
    assert last(word("d\ua76b", True)) == MARK and last(word("d\ua76b", True), expanded=True) == MARK
    assert last(word("m\u0113r", True, "meer")) == "r" and last(word("12")) is None
    # a German vowel sign is part of its vowel; a Dutch mark there is an abbreviation mark
    assert last(word("z\u016f"), german=True) == "u" and last(word("z\u016f")) == MARK
    assert last(word("d\u0113"), german=True) == MARK
    assert last(word("hij")) == "j" and last(word("hij"), ij=True) == "i"
    assert class_of(MARK) == "mark" and class_of("y") == "vowel" and class_of("j") == "consonant"
    # line-first tokens are left out, mid-line and line-final are told apart
    lines = [(0, [word("de"), word("d\u0113", True, "de"), word("aen"), word("de")]),
             (1, [word("12"), word("de")])]
    ms = {"language": "Middle Dutch", "lines": lines}
    rows, left = units({"m": (ms, {"de": (1, 1)})})
    assert rows == [(("m", 0, 0, MID_LINE), 1, "e", "de"), (("m", 0, 0, LINE_FINAL), 0, "n", "aen")]
    assert left["m"] == 1
    assert len(units({"m": (ms, {"de": (1, 1)})}, min_words=5)[0]) == 0
    # the whole path: more abbreviation after a vowel gives a positive ratio
    full, short = word("de"), word("d\u0113", True, "de")
    lines = []
    for page in range(100):
        for i in range(20):
            after = word("a") if i < 10 else word("n")
            lines.append((page, [after, short if i % 10 < (7 if i < 10 else 3) else full, word("x")]))
    rows, _ = units({"m": ({"language": "Middle Dutch", "lines": lines}, {"de": (1, 1)})})
    got = s.reading(rows, 500)
    assert got["log_odds_ratio"] > 1 and got["p"] < s.ALPHA and got["informative_cells"] == 100
    null = s.Null([(10, 5, 4)], 100)
    assert null.values == list(s.draws([(10, 5, 4)], 0.0, 100, random.Random(NULL_SEED)))
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    else:
        {"counts": counts, "size": s.size, "forecast": s.forecast, "control": s.control, "score": s.score,
         "sides": sides}[phase](*args)
