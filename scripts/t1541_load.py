"""Loaders, tokens and split filter for T1541, written from the T641 and T652 reports."""
import collections
import io
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HYPHENS = '-\u2010\u2011=\u00ac\u2e17\u00ad'
PILCROWS = ('\u00b6', '\u204b')

ALTO = {
    'L1': ('LAT', ['H318']), 'L2': ('LAT', ['CLM13027']), 'L3': ('LAT', ['Latin16195']),
    'L4': ('LAT', ['BIS-193']), 'L5': ('LAT', ['Mazarine915']), 'L6': ('LAT', ['UBL758']),
    'L7': ('LAT', ['PalLat373']),
    'F1': ('FRO', ['bnf_fr_412-wauchier']), 'F2': ('FRO', ['bnf_fr_1728']),
    'B1': ('LIB', ['BnF_Naf_27401']), 'B2': ('LIB', ['BnF_fr_263']),
    'B3': ('LIB', ['Lisboa_bibl_nac_134', 'Lisboa_bibl_nac_135']),
}
ALTO_ROOT = {'LAT': 't641_CREMMA-Medieval-LAT', 'FRO': 't641_CREMMA-Medieval', 'LIB': 't641_Liber'}
VIENNA = {'V02': '02_', 'V06': '06_', 'V17': '17_', 'V19': '19_', 'VA': 'Aeneas', 'VC': 'Cosmas'}
BERLIN = {'D1': 'SBB_PK_Mgf1108', 'D2': 'SBB_PK_Mgf1413', 'D3': 'SBB_PK_Mgf516', 'D4': 'UBL_Ms688'}
HERNE = {
    'H1': ('Brussel, KBR, 1805-1808', ['dialogenGreg1_3', 'dialogenGreg4']),
    'H2': ('Brussel, KBR, 2485', ['regelBened']),
    'H3': ('Brussel, KBR, 2849-51', ['handelingenapostelen']),
    'H4': ('Brussel, KBR, 2877-78', ['HadBrief']),
    'H5': ('Brussel, KBR, 2879-80', ['HadBrief']),
    'H6': ('Brussel, KBR, 2979', ['evangMat']),
    'H7': ('Brussel, KBR, 3091', ['tabernRuusbr']),
    'H8': ('Gent, UB, 941', ['HadBrief']),
    'H9': ('Parijs, Bibliothèque Mazarine, 920', ['sevenslotenRuus']),
    'H10': ("Parijs, Bibliothèque de l'Arsenal, 8224", ['horlogium']),
    'H11': ('Sint-Petersburg, BAN, O 256', ['evangMath', 'evangLuc', 'evangMarc', 'evangJoh']),
    'H12': ('Wenen, ÖNB, 12.857', ['evang']),
    'H13': ('Wenen, ÖNB, 65', ['horlogium']),
}
ORDER = ['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'F1', 'F2', 'B1', 'B2', 'B3',
         'V02', 'V06', 'V17', 'V19', 'VA', 'VC', 'D1', 'D2', 'D3', 'D4', 'P1'] + list(HERNE)
ADMITTED = ['F1', 'B2', 'B3', 'V06', 'VA', 'VC', 'D1', 'D2', 'D3', 'D4', 'P1',
            'H1', 'H2', 'H3', 'H4', 'H5', 'H7', 'H9', 'H11', 'H12', 'H13']


def pool_of(wid):
    if wid[0] == 'L' or wid == 'B3':
        return 'Latin'
    if wid in ('F1', 'F2', 'B1', 'B2'):
        return 'French'
    if wid == 'P1':
        return 'Paris'
    if wid[0] == 'H':
        return 'Herne'
    return 'explicit'


def tokens(text):
    s = unicodedata.normalize('NFD', text)
    s = ''.join(c for c in s if unicodedata.category(c)[0] != 'M').casefold()
    return ''.join(c if c.isalpha() else ' ' for c in s).split()


def manifest(path):
    with open(path, encoding='utf-8') as f:
        return [line.rstrip('\n').split('  ', 1)[1] for line in f if line.strip()]


def nsof(root):
    return root.tag.split('}')[0] + '}' if '}' in root.tag else ''


def alto_blocks(dl, files):
    for name in files:
        root = ET.parse(f'{dl}/{name}').getroot()
        ns = nsof(root)
        tags = {t.get('ID'): t.get('LABEL') for t in root.iter(ns + 'OtherTag')}
        for block in root.iter(ns + 'TextBlock'):
            label = tags.get(block.get('TAGREFS'))
            if not (label is None or label.lower().startswith('mainzone') or label == 'Main'):
                continue
            lines = []
            for line in block.iter(ns + 'TextLine'):
                kind = tags.get(line.get('TAGREFS'))
                if not (kind is None or kind == 'DefaultLine' or kind.startswith('Main')):
                    continue
                lines.append((' '.join(s.get('CONTENT', '') for s in line.iter(ns + 'String')), False, False))
            yield lines


def page_text(line, ns):
    el = line.find(f'{ns}TextEquiv/{ns}Unicode')
    return (el.text or '') if el is not None else ''


def vienna_blocks(dl, files):
    for name in files:
        root = ET.parse(f'{dl}/{name}').getroot()
        ns = nsof(root)
        for region in root.iter(ns + 'TextRegion'):
            if 'marginalia' in (region.get('custom') or '') or region.get('type') == 'marginalia':
                continue
            yield [(page_text(l, ns), False, False) for l in region.findall(ns + 'TextLine')]


def berlin_text(el):
    name = el.tag.split('}')[-1]
    if name in ('expan', 'note', 'del'):
        return ''
    parts = [el.text or '']
    for child in el:
        parts.append(berlin_text(child))
        parts.append(child.tail or '')
    return ''.join(parts)


def berlin_words(el):
    """Words and punctuation of one TEI line in order, outside expansions, notes and deletions."""
    for child in el:
        name = child.tag.split('}')[-1]
        if name in ('expan', 'note', 'del'):
            continue
        if name in ('w', 'pc', 'metamark'):
            yield name, child
        else:
            yield from berlin_words(child)


def berlin_blocks(dl, sigil):
    outer = zipfile.ZipFile(f'{dl}/t652_berlin/Faithful_Transcriptions_all_transcriptions.zip')
    inner = zipfile.ZipFile(io.BytesIO(outer.read(sigil + '.zip')))
    member = [n for n in inner.namelist() if n.endswith('_all_transcriptions.xml')]
    assert len(member) == 1
    root = ET.fromstring(inner.read(member[0]))
    ns = nsof(root)
    for surface in root.iter(ns + 'surface'):
        lines, carried = [], False
        for line in surface.iter(ns + 'line'):
            linked, first_word, tail, hyphen = False, True, None, False
            for name, el in berlin_words(line):
                if name == 'metamark':
                    hyphen = hyphen or el.get('function') == 'hyphen'
                    continue
                if name == 'w':
                    tail = el
                    if first_word:
                        linked, first_word = el.get('prev') is not None, False
            text = [berlin_text(e) if e.tag == ns + 'w' else ''.join(c for c in berlin_text(e) if not c.isalpha())
                    for e in line.iter() if e.tag in (ns + 'w', ns + 'pc')]
            lines.append((' '.join(t for t in text if t), linked, carried))
            carried = hyphen or (tail is not None and tail.get('next') is not None)
        yield lines


def read_sheet(dl):
    outer = zipfile.ZipFile(f'{dl}/t652_herne/spreadsheets.zip')
    book = zipfile.ZipFile(io.BytesIO(outer.read('spreadsheets/manuscript_data_metadata.xlsx')))
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    shared = [''.join(t.text or '' for t in si.iter(ns + 't'))
              for si in ET.fromstring(book.read('xl/sharedStrings.xml')).iter(ns + 'si')]
    rows, header = [], None
    for row in ET.fromstring(book.read('xl/worksheets/sheet1.xml')).iter(ns + 'row'):
        cells = {}
        for c in row.findall(ns + 'c'):
            col = 0
            for ch in re.match(r'[A-Z]+', c.get('r')).group():
                col = col * 26 + ord(ch) - 64
            v, kind = c.find(ns + 'v'), c.get('t')
            if kind == 's':
                value = shared[int(v.text)]
            elif kind == 'inlineStr':
                value = ''.join(t.text or '' for t in c.iter(ns + 't'))
            else:
                value = v.text if v is not None else ''
            cells[col] = value
        if header is None:
            header = {i: n for i, n in cells.items()}
        else:
            rows.append({n: cells.get(i, '') for i, n in header.items()})
    return rows


def herne_blocks(rows, sigil, works):
    for r in rows:
        if (r['codex_sig'] == sigil and r['language'] == 'middledutch'
                and r['region_type'] in ('paragraph', '') and r['content'] in works):
            yield [(t, False, False) for t in r['text'].replace('_x000D_', '').split('\n') if t.strip()]


def paris_blocks(dl):
    z = zipfile.ZipFile(f'{dl}/t652_endp/xml-only.zip')
    for name in sorted(n for n in z.namelist() if re.search(r'page_xml/LL123_.*\.xml$', n)):
        root = ET.fromstring(z.read(name))
        ns = nsof(root)
        for region in root.iter(ns + 'TextRegion'):
            if 'dummy' in (region.get('id') or ''):
                continue
            lines = [(page_text(l, ns), False, False) for l in region.findall(ns + 'TextLine')]
            if sum(1 for t, _, _ in lines if tokens(t)) >= 10:
                yield lines


def load(dl, results):
    """Return {id: [block]}; a block is [(raw, tokens, own link, previous line's link)]."""
    m641 = manifest(f'{results}/t641/SHA256SUMS')
    m652 = manifest(f'{results}/t652/SHA256SUMS')
    sheet = read_sheet(dl)
    out = {}
    for wid in ORDER:
        if wid in ALTO:
            coll, dirs = ALTO[wid]
            files = [n for d in dirs for n in sorted(m641)
                     if n.startswith(f'{ALTO_ROOT[coll]}/src/data/{d}/') and n.endswith('.xml')]
            blocks = alto_blocks(dl, files)
        elif wid in VIENNA:
            files = sorted(n for n in m652 if n.startswith('t652_vienna25/src/' + VIENNA[wid])
                           and '/page/' in n and n.endswith('.xml'))
            blocks = vienna_blocks(dl, files)
        elif wid in BERLIN:
            blocks = berlin_blocks(dl, BERLIN[wid])
        elif wid in HERNE:
            blocks = herne_blocks(sheet, *HERNE[wid])
        else:
            blocks = paris_blocks(dl)
        kept = []
        for b in blocks:
            lines = [(t, tokens(t), own, carried) for t, own, carried in b]
            lines = [x for x in lines if x[1]]
            if lines:
                kept.append(lines)
        out[wid] = kept
    return out


def vocabulary(blocks_list):
    v = collections.Counter()
    for blocks in blocks_list:
        for block in blocks:
            for _, toks, _, _ in block:
                v.update(toks[1:-1])
    return v


def clean(wid, blocks, vocab):
    """Per block, a record per line: (ordinal, later, reason, slot, retained tokens)."""
    explicit = pool_of(wid) == 'explicit'
    out = []
    for block in blocks:
        recs, prev = [], None
        for i, (raw, toks, own, carried) in enumerate(block):
            later = i > 0 and not raw.lstrip().startswith(PILCROWS)
            reason = 'keep'
            if own:
                reason = 'marked'
            elif later:
                end = prev[0].rstrip()[-1:]
                if wid in BERLIN:
                    marked = carried
                elif wid in VIENNA:
                    marked = end == '\u00ac'
                else:
                    marked = end != '' and end in HYPHENS
                if marked:
                    reason = 'marked'
                elif not explicit:
                    joined = prev[1][-1] + toks[0]
                    if vocab[joined] > 0 and vocab[toks[0]] < vocab[joined]:
                        reason = 'joined'
                    elif vocab[toks[0]] == 0 and not (end and unicodedata.category(end)[0] == 'P'):
                        reason = 'rare'
            kept = toks if reason == 'keep' else toks[1:]
            slot = 1 if reason == 'keep' else (2 if kept else 0)
            recs.append((i + 1, later, reason, slot, kept))
            prev = (raw, toks)
        out.append(recs)
    return out


def vocabularies(data):
    pools = {p: vocabulary([data[w] for w in ORDER if pool_of(w) == p])
             for p in ('Latin', 'French', 'Herne', 'Paris')}
    pools['explicit'] = collections.Counter()
    pooled = {w: pools[pool_of(w)] for w in ORDER}
    own = {w: (collections.Counter() if pool_of(w) == 'explicit' else vocabulary([data[w]]))
           for w in ORDER}
    return pooled, own


def default_dl():
    return os.path.expanduser('~/Source/voynich-log/dl')
