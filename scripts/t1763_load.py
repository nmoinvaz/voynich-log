"""Units of the four letter pairs from the Nuremberg Letterbooks line transcription."""
import glob
import hashlib
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, namedtuple

ROOT = os.path.expanduser('~/Source/voynich-log/dl/t1762_nuremberg')
BOOKS = ('Band2', 'Band3', 'Band4', 'Band5')
PAIRS = (('i', 'ı'), ('z', 'ʒ'), ('j', 'ȷ'), ('s', 'ſ'))
FORM = {c: (p, v) for p, pair in enumerate(PAIRS) for v, c in enumerate(pair)}
PLAIN = str.maketrans({marked: plain for plain, marked in PAIRS})
BROKEN = '\x00'

Unit = namedtuple('Unit', 'page book writer pair edge form nbr cap punct word')


def local(tag):
    return tag.split('}')[-1]


def surface(element):
    """Written text: editorial expansions dropped; struck, missing and note text marked."""
    out = []

    def walk(e):
        tag = local(e.tag)
        if tag == 'ex':
            return
        if tag in ('del', 'gap', 'note'):
            out.append(BROKEN)
            return
        out.append(e.text or '')
        for child in e:
            walk(child)
            out.append(child.tail or '')

    walk(element)
    return unicodedata.normalize('NFC', ''.join(out))


def files(kind, book):
    return glob.glob(os.path.join(ROOT, kind, book, '*.xml'))


def pages():
    """[(book, image, [(writer, text), ...])] in the order of the basic files."""
    order, ids = [], {}
    for book in BOOKS:
        for path in sorted(files('basic', book)):
            page = ET.parse(path).getroot().find('{*}Page')
            image = page.get('imageFilename')
            order.append((book, image))
            ids[image] = [l.get('id') for l in page.iter() if local(l.tag) == 'TextLine']
    lines, seen, stats = {}, Counter(), Counter()
    for book in BOOKS:
        for path in sorted(files('diplomatic-regularised', book),
                           key=lambda p: int(os.path.basename(p)[:-4])):
            for page in ET.parse(path).getroot().findall('{*}Page'):
                image = page.get('imageFilename')
                for line in page.iter():
                    if local(line.tag) != 'TextLine':
                        continue
                    key = (image, line.get('id'))
                    seen[key] += 1
                    unicode_ = line.find('{*}TextEquiv/{*}Unicode')
                    text = '' if unicode_ is None else surface(unicode_)
                    lines[key] = (line.get('writerID'), text)
    out = []
    for book, image in order:
        known = ids[image]
        extra = [k[1] for k in lines if k[0] == image and k[1] not in set(known)]
        kept = []
        for line_id in known + extra:
            key = (image, line_id)
            if key not in lines:
                stats['basic line without text'] += 1
            elif seen[key] > 1:
                stats['line id in two letters'] += 1
            else:
                writer, text = lines[key]
                if not writer or ',' in writer:
                    stats['line without a single writer'] += 1
                else:
                    stats['lines used'] += 1
                    stats['lines used, not in basic'] += line_id in extra
                    kept.append((writer, text))
        out.append((book, image, kept))
    return out, stats


def graphemes(token):
    out = []
    for ch in token:
        kind = unicodedata.category(ch)[0]
        if kind == 'L':
            out.append(ch)
        elif kind == 'M' and out:
            out[-1] += ch
    return out


def neighbor(grapheme):
    return unicodedata.normalize('NFD', grapheme[0].lower())[0]


def line_units(text):
    """Yield (edge, grapheme, neighbor, punct, word) for one line."""
    words, previous, punct = [], True, False
    for token in text.split():
        letters = graphemes(token)
        if BROKEN in token:
            previous, punct = False, False
        elif not letters:
            punct = True
        else:
            # linked: may pair with the word before it
            words.append((letters, previous and bool(words), punct))
            previous, punct = True, False
    for n, (letters, linked, between) in enumerate(words):
        word = ''.join(letters).lower().translate(PLAIN)
        if linked:
            yield 'initial', letters[0], neighbor(words[n - 1][0][-1]), between, word
        if n + 1 < len(words) and words[n + 1][1]:
            yield 'final', letters[-1], neighbor(words[n + 1][0][0]), words[n + 1][2], word
        for k in range(1, len(letters) - 1):
            yield 'internal', letters[k], neighbor(letters[k - 1]), False, word


def units():
    """All units, across-space edges and word-internal, plus loader counts."""
    out = []
    book_pages, stats = pages()
    for page, (book, _, lines) in enumerate(book_pages):
        for writer, text in lines:
            stats['struck, gap or note marks'] += text.count(BROKEN)
            for edge, grapheme, nbr, punct, word in line_units(text):
                base = grapheme[0]
                low = base.lower()
                if low in FORM:
                    pair, form = FORM[low]
                    out.append(Unit(page, book, writer, pair, edge, form, nbr, base != low,
                                    punct, word))
    stats['pages'] = len(book_pages)
    stats['pages with a used line'] = sum(1 for p in book_pages if p[2])
    stats['pages with two or more writers'] = sum(1 for p in book_pages
                                                  if len({w for w, _ in p[2]}) > 1)
    return out, stats


def digest(rows):
    h = hashlib.sha256()
    for u in rows:
        h.update(repr(tuple(u)).encode())
    return h.hexdigest()


if __name__ == '__main__':
    rows, stats = units()
    for key in sorted(stats):
        print(f'{key}\t{stats[key]}')
    print('units\t%d' % len(rows))
    print('unit digest\t%s' % digest(rows))
    sys.exit(0)
