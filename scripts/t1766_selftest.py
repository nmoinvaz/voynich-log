"""Checks of the T1766 loader and the F062 measure on made-up lines."""
from t1763_load import line_units
from t1766_load import classify, letter_pairs, words
from t1766_test import ranks, spearman

text = 'Sas is ı / Iſaſ // eſ \x00x as'

found = []
for edge, grapheme, nbr, _, _ in line_units(text):
    unit = classify(edge, grapheme)
    if isinstance(unit, tuple):
        found.append((edge, grapheme, nbr))
assert found == [
    ('final', 's', 'i'),                # Sas: capital S is no unit
    ('initial', 'i', 's'),              # is
    ('final', 's', 'ı'),
    ('initial', 'ı', 's'),              # one letter, both edges
    ('final', 'ı', 'i'),                # capital I is lowercased as a neighbor
    ('final', 'ſ', 'e'),                # Iſaſ: line_units gives both ends before the inside
    ('internal', 'ſ', 'i'),
], found
assert classify('initial', 's') is None and classify('initial', 'ſ') is None
assert classify('initial', 'I') == 'left out, capital'
assert classify('initial', 'S') is None
assert classify('final', 'í') == 'left out, precomposed accented letter'
print('units ok')

# every across-space pair of words() is one first letter of line_units()
linked = [line[n - 1][0][-1] for line in [words(text)] for n, (_, on) in enumerate(line) if on]
assert len(linked) == sum(edge == 'initial' for edge, *_ in line_units(text)) == 4
across, within = letter_pairs([text])
assert across == {('s', 'i'): 1, ('s', 'ı'): 1, ('ſ', 'e'): 1}, across
assert within['ſ', 'a'] == 1 and ('I', 'ſ') not in within and ('S', 'a') not in within
print('letter pairs ok')

assert ranks([3, 1, 3, 2]) == [3.5, 1.0, 3.5, 2.0]
assert abs(spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1) < 1e-12
assert abs(spearman([1, 2, 3], [3, 2, 1]) + 1) < 1e-12
print('spearman ok')
