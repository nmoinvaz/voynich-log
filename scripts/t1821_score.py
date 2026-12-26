"""T1821 lexicon share, to T1820's definition (results/t1820/plan.md, "Scorer"): the letter stream is cut into words by
an exact Viterbi search under an order-5 character model with the space as a symbol (backoff weight 2), trained on the
training words; the share is, among tokens of 3 or more letters, the fraction found in the training word types.

Usage: t1821_score.py LATIN_XML FILE...   (FILE: a solver state report with a `letters` line, or plain letters)
"""
import collections
import html
import math
import re
import sys
import unicodedata
from pathlib import Path

ORDER, BACKOFF, HOLD, CONTROL, MIN_LEN = 5, 2.0, 30000, 56000, 3


def clean(text):
    """t231_naibbe_hybrid.clean."""
    t = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c) for c in t.lower())
    return "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")


def words_and_books(xml):
    """Every verse word as t227_228.bible_u reads it, cleaned, a-z words only, with its book."""
    raw, out = Path(xml).read_text(encoding="utf-8"), []
    for book, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            w = clean(w)
            if re.fullmatch("[a-z]+", w):
                out.append((book, w))
    return out


def passage(words, book, letters=CONTROL):
    """Word positions from the start of a book until they hold `letters` letters."""
    at = next(i for i, (b, _) in enumerate(words) if b == book)
    n, end = 0, at
    while n < letters:
        n += len(words[end][1])
        end += 1
    return range(at, end)


class Scorer:
    def __init__(self, xml):
        words = words_and_books(xml)
        rom, heb = passage(words, "ROM"), passage(words, "HEB")
        self.control = "".join(words[i][1] for i in rom)
        self.training = [w for i, (_, w) in enumerate(words) if i >= HOLD and i not in rom and i not in heb]
        self.lexicon = set(self.training)
        text = " ".join(self.training)
        self.n, self.A = len(text), len(set(text))
        self.counts, self.context = collections.Counter(), collections.Counter()
        for k in range(1, ORDER + 1):
            for i in range(len(text) - k + 1):
                self.counts[text[i:i + k]] += 1
        for gram, c in self.counts.items():
            if len(gram) > 1:
                self.context[gram[:-1]] += c
        self.cache = {}

    def p(self, h, z):
        if not h:
            return (self.counts.get(z, 0) + 1) / (self.n + self.A)
        got = self.cache.get((h, z))
        if got is None:
            got = (self.counts.get(h + z, 0) + BACKOFF * self.p(h[1:], z)) / (self.context.get(h, 0) + BACKOFF)
            self.cache[h, z] = got
        return got

    def segment(self, letters):
        """The likeliest way to put spaces into a letter stream."""
        keep = ORDER - 1
        states, back = {" ": 0.0}, []
        for z in letters:
            new, step = {}, {}
            for h, score in states.items():
                options = [(z, score + math.log(self.p(h, z)))]
                if h[-1] != " ":
                    spaced = (h + " ")[-keep:]
                    options.append((" " + z, score + math.log(self.p(h, " ")) + math.log(self.p(spaced, z))))
                for put, s in options:
                    nh = (h + put)[-keep:]
                    if nh not in new or s > new[nh]:
                        new[nh], step[nh] = s, (h, put)
            states = new
            back.append(step)
        h = max(states, key=lambda h: states[h] + math.log(self.p(h, " ")))
        out = []
        for step in reversed(back):
            h, put = step[h]
            out.append(put)
        return "".join(reversed(out)).split()

    def share(self, letters):
        tokens = [w for w in self.segment(letters) if len(w) >= MIN_LEN]
        found = sum(w in self.lexicon for w in tokens)
        return dict(share=found / len(tokens) if tokens else 0.0, tokens=len(tokens), found=found, letters=len(letters))


def letters_of(path):
    text = Path(path).read_text()
    for line in text.splitlines():
        if line.startswith("letters "):
            return line.split(" ", 1)[1]
    return "".join(text.split())


if __name__ == "__main__":
    scorer = Scorer(sys.argv[1])
    for name in sys.argv[2:]:
        print(name, scorer.share(letters_of(name)))
