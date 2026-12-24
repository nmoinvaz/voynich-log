"""Post hoc, not deciding: the marked form's share by neighbor letter, and the across-space test
without words the editor expanded, whose last written letter is not the word's end."""
import os
from collections import Counter

import t1763_load
from t1763_load import BROKEN, Unit, digest, line_units, pages
from t1763_stats import Table, by_word
from t1766_load import EDGES, PAIRS, classify, words
from t1766_test import HEADER, run

OUT = os.environ.get('T1766_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1766')
MINIMUM = 50
EXPANDED = '\x01'  # not a letter, so line_units drops it from the word


def surface(element):
    """t1763_load.surface, leaving a mark where an expansion is removed."""
    out = []

    def walk(e):
        tag = t1763_load.local(e.tag)
        if tag == 'ex':
            out.append(EXPANDED)
            return
        if tag in ('del', 'gap', 'note'):
            out.append(BROKEN)
            return
        out.append(e.text or '')
        for child in e:
            walk(child)
            out.append(child.tail or '')

    walk(element)
    return t1763_load.unicodedata.normalize('NFC', ''.join(out))


def flags(text):
    """For each word of the line, whether it was expanded."""
    return [EXPANDED in token for token in text.split()
            if BROKEN not in token and t1763_load.graphemes(token)]


def line_flagged(text):
    """line_units, each with whether its own word was expanded."""
    line, expanded = words(text), flags(text)
    assert len(line) == len(expanded)
    # line_units walks the words in order: initial if linked, final if the next is, then inside
    owner = []
    for n, (letters, linked) in enumerate(line):
        count = linked + (n + 1 < len(line) and line[n + 1][1]) + max(len(letters) - 2, 0)
        owner += [expanded[n]] * count
    found = list(line_units(text))
    assert len(found) == len(owner)
    return zip(found, owner)


def units():
    t1763_load.surface = surface
    rows, expanded = [], []
    for page, (book, _, lines) in enumerate(pages()[0]):
        for writer, text in lines:
            for (edge, grapheme, nbr, punct, word), flag in line_flagged(text):
                found = classify(edge, grapheme)
                if isinstance(found, tuple):
                    pair, form = found
                    rows.append(Unit(page, book, writer, pair, edge, form, nbr, False, punct, word))
                    expanded.append(flag)
    return rows, expanded


def main():
    rows, expanded = units()
    with open(os.path.join(OUT, 'loader.tsv')) as f:
        # the same units as the scored run
        assert f'unit digest\t{digest(rows)}\n' in f.read()

    with open(os.path.join(OUT, 'shares.tsv'), 'w') as f:
        f.write('letter pair\tedge\tneighbor\tplain\tmarked\tplain, expanded word\t'
                'marked, expanded word\n')
        for k, pair in enumerate(PAIRS):
            for edge in EDGES[k]:
                sel = [(u, x) for u, x in zip(rows, expanded) if u.pair == k and u.edge == edge]
                letters = Counter(u.nbr for u, _ in sel)
                table = Counter((u.nbr if letters[u.nbr] >= MINIMUM else 'other', u.form, x)
                                for u, x in sel)
                for label in sorted({key[0] for key in table}):
                    both = [table[label, v, False] + table[label, v, True] for v in (0, 1)]
                    f.write(f'{"/".join(pair)}\t{edge}\t{label}\t{both[0]}\t{both[1]}\t'
                            f'{table[label, 0, True]}\t{table[label, 1, True]}\n')

    full = [u for u, x in zip(rows, expanded) if not x]
    with open(os.path.join(OUT, 'posthoc.tsv'), 'w') as f:
        f.write(HEADER)
        run(f, 'across the space, no expanded words', [u for u in full if u.edge != 'internal'])
        for k, pair in enumerate(PAIRS):
            for edge in EDGES[k]:
                run(f, f'{edge} {"/".join(pair)}, no expanded words',
                    [u for u in full if u.pair == k and u.edge == edge])
        run(f, 'across the space, no expanded words, word held',
            [u for u in full if u.edge != 'internal'], by_word)
        for k, edge in ((0, 'initial'), (1, 'final')):
            run(f, f'{edge} {"/".join(PAIRS[k])}, no expanded words, word held',
                [u for u in full if u.pair == k and u.edge == edge], by_word)

    # only units in a cell with both forms move under the word-held permutation
    with open(os.path.join(OUT, 'held_cells.tsv'), 'w') as f:
        f.write('pair\tedge\tunits, no expanded words\tof which can move with the word held\n')
        for k, edge in ((0, 'initial'), (1, 'final')):
            sel = [u for u in full if u.pair == k and u.edge == edge]
            moving = sum(len(where) for where, _ in Table(sel, by_word).mixed)
            f.write(f'{"/".join(PAIRS[k])}\t{edge}\t{len(sel)}\t{moving}\n')

    print('pair\tedge\tform\tunits\tof which in expanded words')
    for k, pair in enumerate(PAIRS):
        for edge in EDGES[k]:
            for v in (0, 1):
                sel = [x for u, x in zip(rows, expanded)
                       if u.pair == k and u.edge == edge and u.form == v]
                print(f'{"/".join(pair)}\t{edge}\t{pair[v]}\t{len(sel)}\t{sum(sel)}')


if __name__ == '__main__':
    main()
