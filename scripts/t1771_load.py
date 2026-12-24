"""First-letter and inside-word i/dotless i units, on top of the T1763 pages and graphemes."""
import hashlib
import re
import unicodedata
from collections import Counter, namedtuple

import t1763_load
from t1763_load import BROKEN, graphemes, local, neighbor

EXPANDED = '\x01'
FORMS = {'i': 1, 'ı': 0}  # 1 is dotted
MINIM = ('m', 'n', 'u', 'i', 'ı')

Unit = namedtuple('Unit', 'writer book word prev form prev_expanded final')


def surface(element):
    """Written text, not yet NFC: every token touching an expansion carries EXPANDED."""

    def walk(e, out):
        tag = local(e.tag)
        if tag == 'ex':
            out.append(EXPANDED)
        elif tag in ('del', 'gap', 'note'):
            out.append(BROKEN)
        else:
            inner = [e.text or '']
            for child in e:
                walk(child, inner)
                inner.append(child.tail or '')
            text = ''.join(inner)
            if tag in ('expan', 'expand'):
                text = re.sub(r'\S+', lambda m: m.group() + EXPANDED, text)
            out.append(text)

    out = []
    walk(element, out)
    return ''.join(out)


def words(text, stats):
    """[(graphemes, expanded, linked previous (graphemes, expanded) or None, lost to a sign)]"""
    out, previous, signed = [], None, False
    for token in text.split():
        expanded = EXPANDED in token
        letters = graphemes(unicodedata.normalize('NFC', token.replace(EXPANDED, '')))
        if BROKEN in token:
            previous, signed = None, False
        elif letters:
            out.append((letters, expanded, previous, signed))
            previous, signed = (letters, expanded), False
        elif expanded:
            stats['tokens that are only an expansion'] += 1
            previous, signed = None, signed or previous is not None
    return out


def line_units(text, stats):
    """(first-letter fields, inside-word fields), each (word, prev, form, prev_expanded, final)."""
    first, inside = [], []
    for letters, expanded, previous, signed in words(text, stats):
        head = letters[0][0]
        if head in FORMS:
            if not (previous or signed):
                stats['first-letter unit with no previous word, left out'] += 1
            elif expanded:
                stats['first-letter unit in an expanded word, left out'] += 1
            elif signed:
                stats['first-letter unit after an expansion-only token, left out'] += 1
            else:
                stats['first-letter unit with a combining mark'] += len(letters[0]) > 1
                word = 'i' + ''.join(letters)[1:]
                first.append((word, neighbor(previous[0][-1]), FORMS[head], previous[1], False))
        elif head == 'I':
            stats['first letter is capital I, not a unit'] += 1
        elif unicodedata.normalize('NFD', head)[0] in ('i', 'I'):
            stats['first letter is a precomposed accented i, not a unit'] += 1
        if expanded:
            continue
        word = ''.join(letters).replace('ı', 'i')
        for k in range(1, len(letters)):
            form = FORMS.get(letters[k][0])
            if form is not None:
                inside.append((word, neighbor(letters[k - 1]), form, False, k == len(letters) - 1))
    return first, inside


def units():
    """First-letter units, inside-word units and loader tallies."""
    original = t1763_load.surface
    t1763_load.surface = surface
    try:
        book_pages, stats = t1763_load.pages()
    finally:
        t1763_load.surface = original
    first, inside = [], []
    for book, _, lines in book_pages:
        for writer, text in lines:
            stats['struck, gap or note marks'] += text.count(BROKEN)
            for rows, found in zip((first, inside), line_units(text, stats)):
                for word, prev, form, prev_expanded, final in found:
                    rows.append(Unit(writer, book, word, prev, form, prev_expanded, final))
    return first, inside, Counter(stats)


def digest(rows):
    h = hashlib.sha256()
    for u in rows:
        h.update(repr(tuple(u)).encode())
    return h.hexdigest()
