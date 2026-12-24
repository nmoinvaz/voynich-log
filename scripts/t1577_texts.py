"""T1577: own text loaders (standard library only)."""
import re, sys, unicodedata
import xml.etree.ElementTree as ET


def bible(path):
    """Return list of (verse_id, text) in file order."""
    out = []
    for ev, el in ET.iterparse(path):
        if el.tag == 'seg' and el.get('type') == 'verse':
            out.append((el.get('id'), ' '.join((el.text or '').split())))
            el.clear()
    return out


def words(text):
    text = unicodedata.normalize('NFC', text).lower()
    return re.findall(r"[^\W\d_]+", text)


def bible_words(path, limit=60000):
    """Whole verses until at least limit words; returns (verse_ids, per-verse word lists)."""
    ids, ws, n = [], [], 0
    for vid, t in bible(path):
        w = words(t)
        ids.append(vid); ws.append(w); n += len(w)
        if n >= limit:
            break
    return ids, ws


def pliny(path, books=range(20, 28)):
    root = ET.parse(path).getroot()
    ns = ''
    out = []
    def strip(tag): return tag.split('}')[-1]
    def collect(el, acc):
        t = strip(el.tag)
        if t in ('note', 'bibl', 'head'):
            return
        if el.text: acc.append(el.text)
        for c in el:
            collect(c, acc)
            if c.tail: acc.append(c.tail)
    for el in root.iter():
        if strip(el.tag) == 'div' and el.get('subtype') == 'book' and el.get('n') in {str(b) for b in books}:
            acc = []
            collect(el, acc)
            out.append(' '.join(acc))
    return words(' '.join(out))


def timm(path):
    ws = []
    for ln in open(path, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        ws.append(ln.split())
    return ws
