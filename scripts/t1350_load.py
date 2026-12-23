"""The 21 manuscripts and the three Voynich readings, rebuilt under the reviewed code's convention."""
import io, json, re, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from zipfile import ZipFile

ADMITTED = 'F1 B2 B3 V06 VA VC D1 D2 D3 D4 P1 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13'.split()
LATIN = {'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'B3', 'P1', 'V02', 'V06', 'V17', 'V19', 'VA', 'VC'}

def words(line):
    base = unicodedata.normalize('NFD', line.casefold())
    return ''.join(c if c.isalpha() else ' ' for c in base
                   if not unicodedata.category(c).startswith('M')).split()

ALTO = {  # collection -> folder -> ID
    'CREMMA-Medieval-LAT': dict(zip('H318 CLM13027 Latin16195 BIS-193 Mazarine915 UBL758 PalLat373'.split(),
                                    'L1 L2 L3 L4 L5 L6 L7'.split())),
    'CREMMA-Medieval': {'bnf_fr_412-wauchier': 'F1', 'bnf_fr_1728': 'F2'},
    'Liber': {'BnF_Naf_27401': 'B1', 'BnF_fr_263': 'B2', 'Lisboa_bibl_nac_134': 'B3',
              'Lisboa_bibl_nac_135': 'B3'},
}

def alto_blocks(path):
    root = ET.parse(path)
    tags = {t.get('ID'): t.get('LABEL') for t in root.findall('.//{*}OtherTag')}
    for b in root.findall('.//{*}TextBlock'):
        role = tags.get(b.get('TAGREFS'), '')
        if role and not role.startswith('MainZone'):
            continue
        out = []
        for line in b.findall('{*}TextLine'):
            if tags.get(line.get('TAGREFS'), '') not in ('DefaultLine', 'Main', ''):
                continue
            text = ' '.join(x.get('CONTENT', '') for x in line.findall('{*}String')).strip()
            if any(c.isalpha() for c in text):
                out.append((text, words(text)))
        if out:
            yield out

def vocab_clean(block, vocab):
    """CREMMA, Liber, Paris and Herne: marked splits plus two vocabulary guesses."""
    out = []
    for i, (text, tokens) in enumerate(block):
        if not (i == 0 or text.startswith(('¶', '⁋'))):
            prev, before = block[i - 1]
            if (prev.endswith(tuple('-‐‑⸗=¬'))
                    or vocab[before[-1] + tokens[0]] > vocab[tokens[0]]
                    or (not vocab[tokens[0]] and not unicodedata.category(prev[-1]).startswith('P'))):
                tokens = tokens[1:]
        if tokens:
            out.append(tokens[0][0])
    return out

def marked(block):
    """Berlin and Vienna: explicit marks only."""
    out = []
    for i, (text, tokens, prev, nxt) in enumerate(block):
        if prev or (i and block[i - 1][3]):
            tokens = tokens[1:]
        if tokens:
            out.append(tokens[0][0])
    return out

def page_regions(data):
    for region in ET.fromstring(data).findall('.//{*}TextRegion'):
        out = []
        for el in region.findall('{*}TextLine'):
            text = el.findtext('{*}TextEquiv/{*}Unicode', '').strip()
            if tokens := words(text):
                out.append((text, tokens))
        yield region, out

def written(node):
    if node.tag.split('}')[-1] in ('expan', 'note', 'del'):
        return ''
    return (node.text or '') + ''.join(written(e) + (e.tail or '') for e in node)

def tei_line(line):
    tokens, prev, nxt = [], False, False
    for w in line.findall('.//{*}w'):
        if found := words(written(w)):
            if not tokens:
                prev = bool(w.get('prev'))
            tokens.extend(found)
            nxt = bool(w.get('next'))
    if tokens:
        hyphen = line.find(".//{*}metamark[@function='hyphen']") is not None
        return written(line).strip(), tokens, prev, nxt or hyphen

def sheet_rows(data):
    with ZipFile(io.BytesIO(data)) as book:
        strings = []
        if 'xl/sharedStrings.xml' in book.namelist():
            strings = [''.join(e.itertext()) for e in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        with book.open('xl/worksheets/sheet1.xml') as sheet:
            for _, e in ET.iterparse(sheet):
                if e.tag.endswith('}row'):
                    row = {}
                    for c in e.findall('{*}c'):
                        value = ''.join(c.itertext())
                        col = ''.join(ch for ch in c.get('r') if ch.isalpha())
                        row[col] = strings[int(value)] if c.get('t') == 's' else value
                    yield row
                    e.clear()

DUTCH = {'1805-1808': ('H1', 'dialogenGreg1_3 dialogenGreg4'), '2485': ('H2', 'regelBened'),
         '2849-51': ('H3', 'handelingenapostelen'), '2877-78': ('H4', 'HadBrief'),
         '2879-80': ('H5', 'HadBrief'), '2979': ('H6', 'evangMat'), '3091': ('H7', 'tabernRuusbr'),
         '941': ('H8', 'HadBrief'), '920': ('H9', 'sevenslotenRuus'), '8224': ('H10', 'horlogium'),
         'O 256': ('H11', 'evangMath evangLuc evangMarc evangJoh'), '12.857': ('H12', 'evang'),
         '65': ('H13', 'horlogium')}
GERMAN = {'SBB_PK_Mgf1108': 'D1', 'SBB_PK_Mgf1413': 'D2', 'SBB_PK_Mgf516': 'D3', 'UBL_Ms688': 'D4'}

def manuscripts(dl):
    """ID -> blocks, each a list of the first letters of its kept lines."""
    alto, vocab = defaultdict(list), {True: Counter(), False: Counter()}
    for collection, folders in ALTO.items():
        for folder, key in folders.items():
            for path in sorted((dl / f't641_{collection}/src/data' / folder).glob('*.xml')):
                if path.name.endswith('.chocomufin.xml'):
                    continue
                for block in alto_blocks(path):
                    alto[key].append(block)
                    for _, tokens in block:
                        vocab[key in LATIN].update(tokens[1:-1])
    out = {k: [vocab_clean(b, vocab[k in LATIN]) for b in alto[k]] for k in ('F1', 'B2', 'B3')}

    marks = defaultdict(list)
    for path in sorted((dl / 't652_vienna25/src').glob('*/page/*.xml')):
        stem = path.parents[1].name.split('_')[0]
        key = 'V' + {'Aeneas': 'A', 'Cosmas': 'C'}.get(stem, stem)
        for region, found in page_regions(path.read_bytes()):
            if 'marginalia' not in str(region.attrib) and found:
                marks[key].append([(s, w, False, s.endswith('¬')) for s, w in found])
    with ZipFile(dl / 't652_berlin/Faithful_Transcriptions_all_transcriptions.zip') as archive:
        for name in sorted(archive.namelist()):
            shelf = name.split('/')[-1].removesuffix('.zip')
            if shelf not in GERMAN:
                continue
            with ZipFile(io.BytesIO(archive.read(name))) as inner:
                doc = ET.fromstring(inner.read(shelf + '_all_transcriptions.xml'))
            for page in doc.findall('.//{*}surface'):
                block = [r for line in page.findall('.//{*}line') if (r := tei_line(line))]
                if block:
                    marks[GERMAN[shelf]].append(block)
    out.update({k: [marked(b) for b in v] for k, v in marks.items()})

    paris = []
    with ZipFile(dl / 't652_endp/xml-only.zip') as archive:
        for name in sorted(archive.namelist()):
            if name.endswith('.xml') and name.split('/')[-1].startswith('LL123_'):
                for region, found in page_regions(archive.read(name)):
                    if len(found) >= 10 and 'dummy' not in region.get('id', ''):
                        paris.append(found)

    herne = defaultdict(list)
    with ZipFile(dl / 't652_herne/spreadsheets.zip') as archive:
        records = sheet_rows(archive.read('spreadsheets/manuscript_data_metadata.xlsx'))
        next(records)
        for row in records:
            shelf = row['B'].split(', ')[-1]
            if shelf not in DUTCH:
                continue
            key, works = DUTCH[shelf]
            if (row.get('R') not in works.split() or row.get('H', 'paragraph') != 'paragraph'
                    or row.get('S') != 'middledutch'):
                continue
            block = [(s.strip(), w) for s in row.get('K', '').splitlines() if (w := words(s))]
            if block:
                herne[key].append(block)
    for group in ({'P1': paris}, herne):
        v = Counter(t for blocks in group.values() for b in blocks for _, tokens in b for t in tokens[1:-1])
        out.update({k: [vocab_clean(b, v) for b in blocks] for k, blocks in group.items()})
    return {k: [b for b in out[k] if b] for k in ADMITTED}

GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
CODE = dict(zip('q ch sh o d y s t k p f'.split(), 'qCHodystkpf'))
BENCH = {'ckh': 'k', 'cth': 't', 'cph': 'p', 'cfh': 'f'}
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)')

def voynich(lines):
    """Paragraph openings of Currier A pages then Currier B pages, as class codes."""
    lang, rows = {}, []
    for raw in lines:
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        start = '<%>' in t or m[3] == '@'
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        found = [x for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if found:
            g = GLYPH.findall(found[0])[0]
            rows.append((lang.get(m[1]), m[1], CODE.get(BENCH.get(g, g), 'X'), start))
    out = []
    for which in 'AB':
        page_now = None
        for lg, page, g, start in rows:
            if lg != which:
                continue
            if start or page != page_now:
                out.append([])
                page_now = page
            out[-1].append(g)
    return out

def render_gc(lines, table):
    for raw in lines:
        m = LOCUS.match(raw)
        if not m:
            yield raw
            continue
        parts = []
        for p in re.split(r'(<[^>]*>|[.,])', m[5]):
            if not p or p.startswith('<') or p in '.,':
                parts.append(p)
                continue
            p = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', p)
            p = re.sub(r'\{([^}]*)\}', r'\1', p)
            parts.append(''.join(table.get(u, '?') for u in re.findall(r'@\d{3};|.', p) if not u.isspace()))
        yield raw[:m.start(5)] + ''.join(parts)

def readings(dl, tables):
    read = lambda n: (dl / f'ivtff/{n}-n.txt').read_text(encoding='utf-8').splitlines()
    table = json.loads(tables.read_text())['GC']
    return {'ZL3b': voynich(read('ZL3b')), 'GC2a': voynich(list(render_gc(read('GC2a'), table))),
            'IT2a': voynich(read('IT2a'))}
