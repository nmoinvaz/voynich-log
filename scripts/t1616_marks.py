"""The fixed abbreviation list and the word splitter."""
import unicodedata

COMBINING = ((0x0300, 0x036F), (0x1DC0, 0x1DFF), (0xFE20, 0xFE2F))
PRIVATE = ((0xE000, 0xF8FF),)
SUPERSCRIPT = ((0x02B0, 0x02C1), (0x02E0, 0x02E4), (0x1D2C, 0x1D6A), (0x1D9B, 0x1DBF), (0x2070, 0x209F))
LETTERS = frozenset(
    "\u204a&\u00f7\u2248\u2125'\u00d8\u0127\u0142\u0111\u00f0\u01b6\u2184"  # et, est, esse, ounce, strokes, con
    "\ua76a\ua76b\ua76c\ua76d\ua76e\ua76f\ua770"  # et, is, con, us
    "\ua750\ua751\ua752\ua753\ua754\ua755"  # p forms
    "\ua756\ua757\ua758\ua759"  # q forms
    "\ua75c\ua75d\ua75e\ua75f\ua775\ua776\u1e9c\u1e9d")  # rum, ver, ser
REMOVED = dict.fromkeys(map(ord, "\u00a8\u23d1\u2038\u2e22\u2e23\u00ad\u2060\u25cc"))
GERMAN_VOWEL_MARKS = frozenset("\u0300\u0301\u0306\u0308\u030a\u0364\u0366")  # side reading only
RANGES = COMBINING + PRIVATE + SUPERSCRIPT


def is_mark(c):
    return c in LETTERS or any(a <= ord(c) <= b for a, b in RANGES)


def abbreviated(word, ignore=frozenset()):
    return any(is_mark(c) and c not in ignore for c in word)


def words(line):
    text = []
    for c in unicodedata.normalize("NFD", line).translate(REMOVED):
        if unicodedata.category(c)[0] == "M":
            while text and text[-1].isspace():
                text.pop()
        text.append(c)
    out, word = [], ""
    for c in text + [" "]:
        cat = unicodedata.category(c)
        if cat[0] in "LMN" or cat == "Co" or c in LETTERS:
            word += c
            continue
        if any(unicodedata.category(x)[0] != "M" for x in word):
            out.append(word)
        word = ""
    return out
