"""Units of i/dotless i and round/long s, case kept, on top of the T1763 loader."""
import unicodedata
from collections import Counter

from t1763_load import BROKEN, Unit, digest, graphemes, line_units, pages

PAIRS = (('i', 'ı'), ('s', 'ſ'))
FORM = {c: (p, v) for p, pair in enumerate(PAIRS) for v, c in enumerate(pair)}
# round or long s is a unit at a word's end and inside it, not at its start
EDGES = (('initial', 'final', 'internal'), ('final', 'internal'))


def classify(edge, grapheme):
    """(pair, form) of a unit, the reason it is left out, or None for another letter."""
    base = grapheme[0]
    if base in FORM:
        pair, form = FORM[base]
        return (pair, form) if edge in EDGES[pair] else None
    plain = unicodedata.normalize('NFD', base)[0]
    known = FORM.get(plain.lower())
    if known is None or edge not in EDGES[known[0]]:
        return None
    return 'left out, capital' if base.isupper() else 'left out, precomposed accented letter'


def units():
    """All units, across-space edges and word-internal, plus loader counts."""
    out = []
    book_pages, stats = pages()
    for page, (book, _, lines) in enumerate(book_pages):
        for writer, text in lines:
            stats['struck, gap or note marks'] += text.count(BROKEN)
            for edge, grapheme, nbr, punct, word in line_units(text):
                found = classify(edge, grapheme)
                if isinstance(found, str):
                    stats[found] += 1
                elif found:
                    pair, form = found
                    stats[f'unit with a combining mark, {grapheme[0]}'] += len(grapheme) > 1
                    out.append(Unit(page, book, writer, pair, edge, form, nbr, False, punct, word))
    stats['pages'] = len(book_pages)
    stats['pages with a used line'] = sum(1 for p in book_pages if p[2])
    stats['pages with two or more writers'] = sum(1 for p in book_pages
                                                  if len({w for w, _ in p[2]}) > 1)
    return out, stats


def words(text):
    """[(graphemes, follows the word before it)] as line_units links them."""
    out, previous = [], True
    for token in text.split():
        letters = graphemes(token)
        if BROKEN in token:
            previous = False
        elif letters:
            out.append((letters, previous and bool(out)))
            previous = True
    return out


def letter_pairs(texts):
    """Counters of adjacent letters across a space and inside words, pairs with a capital left out."""
    across, within = Counter(), Counter()

    def add(counter, a, b):
        if not (a[0].isupper() or b[0].isupper()):
            counter[unicodedata.normalize('NFD', a[0])[0], unicodedata.normalize('NFD', b[0])[0]] += 1

    for text in texts:
        line = words(text)
        for n, (letters, linked) in enumerate(line):
            if linked:
                add(across, line[n - 1][0][-1], letters[0])
            for a, b in zip(letters, letters[1:]):
                add(within, a, b)
    return across, within


def texts():
    return [text for _, _, lines in pages()[0] for _, text in lines]


if __name__ == '__main__':
    rows, stats = units()
    for key in sorted(stats):
        print(f'{key}\t{stats[key]}')
    print('units\t%d' % len(rows))
    print('unit digest\t%s' % digest(rows))
