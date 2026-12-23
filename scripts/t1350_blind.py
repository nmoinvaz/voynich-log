"""Blind first pass: natural-reading parsers, unit inventory. Usage: DL_DIR"""
import io, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

def tag(e):
    return e.tag.rsplit('}', 1)[-1]

def walk_text(e, skip=('am', 'del', 'note', 'fw')):
    if tag(e) in skip:
        return ''
    s = e.text or ''
    if tag(e) == 'choice':
        s = ''
        kids = [c for c in e if tag(c) in ('abbr', 'sic', 'orig')] or list(e)
        return walk_text(kids[0], ()) if kids else ''
    for c in e:
        s += walk_text(c, skip) + (c.tail or '')
    return s

def page_blocks(data):
    root = ET.fromstring(data)
    for r in root.iter():
        if tag(r) != 'TextRegion':
            continue
        lines = []
        for l in r:
            if tag(l) != 'TextLine':
                continue
            eq = [c for c in l if tag(c) == 'TextEquiv']
            u = [c.text or '' for q in eq[:1] for c in q if tag(c) == 'Unicode']
            lines.append(u[0] if u else '')
        yield lines

def alto_blocks(data):
    root = ET.fromstring(data)
    main = {e.get('ID') for e in root.iter() if tag(e) == 'OtherTag'
            and e.get('LABEL', '').lower().startswith('mainzone')}
    for b in root.iter():
        if tag(b) == 'TextBlock' and main & set(b.get('TAGREFS', '').split()):
            yield [' '.join(s.get('CONTENT', '') for s in l if tag(s) == 'String')
                   for l in b if tag(l) == 'TextLine']

def units(dl):
    u = defaultdict(list)
    z = zipfile.ZipFile(dl / 't652_berlin/Faithful_Transcriptions_all_transcriptions.zip')
    for n in sorted(z.namelist()):
        y = zipfile.ZipFile(io.BytesIO(z.read(n)))
        for f in sorted(x for x in y.namelist() if x.endswith('.xml')):
            root = ET.fromstring(y.read(f))
            u['berlin/' + n[:-4]].append([walk_text(l) for l in root.iter() if tag(l) == 'line'])
    z = zipfile.ZipFile(dl / 't652_enhg/transcriptions.zip')
    for f in sorted(x for x in z.namelist() if x.endswith('.xml') and '__MACOSX' not in x):
        name = re.sub(r'_[0-9]+[rv]?\.xml$', '', f.split('/')[-1])
        u['enhg/' + name] += list(page_blocks(z.read(f)))
    for d in sorted((dl / 't652_vienna25/src').iterdir()):
        for f in sorted(d.glob('page/*.xml')):
            u['vienna25/' + d.name] += list(page_blocks(f.read_bytes()))
    for rep in ('CREMMA-Medieval', 'CREMMA-Medieval-LAT', 'Liber'):
        for d in sorted((dl / f't641_{rep}/src/data').iterdir()):
            if not d.is_dir():
                continue
            fs = sorted(d.rglob('*.xml'))
            plain = [f for f in fs if not f.name.endswith(('.chocomufin.xml', '.mufichecker.xml'))]
            for f in plain or fs:
                u[f'{rep}/{d.name}'] += list(alto_blocks(f.read_bytes()))
    z = zipfile.ZipFile(dl / 't652_endp/xml-only.zip') if zipfile.is_zipfile(dl / 't652_endp/xml-only.zip') else None
    if z:
        for f in sorted(x for x in z.namelist() if '/page_xml/' in x and x.endswith('.xml')):
            u['endp'] += list(page_blocks(z.read(f)))
    z = zipfile.ZipFile(dl / 't652_herne/spreadsheets.zip')
    x = zipfile.ZipFile(io.BytesIO(z.read('spreadsheets/manuscript_data_metadata_rich.xlsx')))
    head = None
    for _, row in ET.iterparse(x.open('xl/worksheets/sheet1.xml')):
        if tag(row) != 'row':
            continue
        cells = {}
        for c in row:
            col = re.match(r'[A-Z]+', c.get('r')).group()
            cells[col] = ''.join(t.text or '' for t in c.iter() if tag(t) in ('t', 'v'))
        row.clear()
        if head is None:
            head = {v: k for k, v in cells.items()}
            continue
        if cells.get(head['region_type']) == 'paragraph':
            u['herne/' + cells.get(head['codex_sig'], '')].append(cells.get(head['text'], '').split('\n'))
    return u

HYPHEN = re.compile(r'(-|¬|⸗|=)\s*$')

def openings(blocks):
    out = []
    for b in blocks:
        ops, broken = [], False
        for line in b:
            toks = line.split()
            if broken:
                toks = toks[1:]
            broken = bool(HYPHEN.search(line))
            m = re.search(r'[^\W\d_]', ''.join(toks[:1]))
            if m:
                ops.append(m.group().lower())
        if ops:
            out.append(ops)
    return out

if __name__ == '__main__':
    for k, v in sorted(units(Path(sys.argv[1])).items()):
        o = openings(v)
        print(k, len(o), sum(map(len, o)))
