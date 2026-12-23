"""Switch the blind recount to each convention found in the reviewed code and count what moves."""
import csv
import io
import os
import random
import sys
import types
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1541_load as L  # noqa: E402
import t1541_recount as R  # noqa: E402

DL = L.default_dl()


def casefold_first(text):
    base = unicodedata.normalize('NFD', text.casefold())
    return ''.join(c if c.isalpha() else ' ' for c in base if not unicodedata.category(c).startswith('M')).split()


def words_with_tokens(line):
    """Every w that yields a token, deleted or not, and any hyphen mark in the line."""
    for el in line.iter():
        name = el.tag.split('}')[-1]
        if name == 'metamark' or (name == 'w' and L.tokens(L.berlin_text(el))):
            yield name, el


def pilcrow_test_differs(data):
    """Berlin lines where the whole line text and the blind loader's w and pc text disagree on a pilcrow start."""
    outer = zipfile.ZipFile(f'{DL}/t652_berlin/Faithful_Transcriptions_all_transcriptions.zip')
    n = 0
    for w, sigil in L.BERLIN.items():
        inner = zipfile.ZipFile(io.BytesIO(outer.read(sigil + '.zip')))
        root = ET.fromstring(inner.read(sigil + '_all_transcriptions.xml'))
        ns = L.nsof(root)
        full = [L.berlin_text(x).strip() for s in root.iter(ns + 'surface') for x in s.iter(ns + 'line')]
        full = [t for t, (raw, _, _) in zip(full, (x for b in L.berlin_blocks(DL, sigil) for x in b), strict=True)
                if L.tokens(raw)]
        mine = [x[0] for block in data[w] for x in block]
        n += sum(a.startswith(L.PILCROWS) != b.lstrip().startswith(L.PILCROWS)
                 for a, b in zip(full, mine, strict=True))
    return n


def herne_splitlines(rows, sigil, works):
    for r in rows:
        if (r['codex_sig'] == sigil and r['language'] == 'middledutch'
                and r['region_type'] in ('paragraph', '') and r['content'] in works):
            yield [(t.strip(), False, False) for t in r['text'].splitlines() if t.strip()]


def alto_exact_labels(dl, files):
    for name in files:
        root = ET.parse(f'{dl}/{name}')
        tags = {t.get('ID'): t.get('LABEL') for t in root.findall('.//{*}OtherTag')}
        for block in root.findall('.//{*}TextBlock'):
            role = tags.get(block.get('TAGREFS'), '')
            if role and not role.startswith('MainZone'):
                continue
            yield [(' '.join(s.get('CONTENT', '') for s in line.findall('{*}String')).strip(), False, False)
                   for line in block.findall('{*}TextLine')
                   if tags.get(line.get('TAGREFS'), '') in ('DefaultLine', 'Main', '')]


def vienna_any_attribute(dl, files):
    for name in files:
        root = ET.parse(f'{dl}/{name}')
        for region in root.findall('.//{*}TextRegion'):
            if 'marginalia' not in str(region.attrib):
                yield [(line.findtext('{*}TextEquiv/{*}Unicode', '').strip(), False, False)
                       for line in region.findall('{*}TextLine')]


class SampleRandom(random.Random):
    def shuffle(self, x):
        x[:] = self.sample(x, len(x))


def streams():
    data = L.load(DL, R.RESULTS)
    pooled, own = L.vocabularies(data)
    out = {}
    for side, vocab, ids in (('pooled', pooled, L.ORDER), ('own', own, L.ADMITTED)):
        for w in ids:
            out[side, w] = [(later, reason, tuple(kept))
                            for block in L.clean(w, data[w], vocab[w])
                            for _, later, reason, _, kept in block]
    return out, data, own


def moved(a, b, side):
    total = 0
    for key in a:
        if key[0] == side:
            total += sum(x != y for x, y in zip(a[key], b[key])) + abs(len(a[key]) - len(b[key]))
    return total


def gate_draws(data, own):
    out = []
    for w in L.ADMITTED:
        r = R.controls(R.later_lines(L.clean(w, data[w], own[w])))
        out.append((r['low'], r['high'], r['false'], r['found']))
    return out


def pilcrow_after_mark(data):
    """Vienna and Berlin lines the code would mark although the blind loader skips first lines."""
    n = 0
    for w in list(L.VIENNA) + list(L.BERLIN):
        for block in data[w]:
            for i, (raw, _, linked, carried) in enumerate(block):
                if i and raw.lstrip().startswith(L.PILCROWS) and not linked:
                    n += carried if w in L.BERLIN else block[i - 1][0].rstrip().endswith('\u00ac')
    return n


VARIANTS = [
    ('token order', 'NFD, drop marks, casefold', 'casefold, NFD, drop marks', {'tokens': casefold_first}),
    ('line-end marks', 'the hyphen list includes U+00AD', 'U+00AD is not in the list',
     {'HYPHENS': L.HYPHENS.replace('\u00ad', '')}),
    ('Berlin linked words', 'first and last w outside expan, note and del',
     'first and last w that yields a token; a hyphen mark anywhere in the line', {'berlin_words': words_with_tokens}),
    ('Herne cell lines', 'remove _x000D_ and split at newline', 'splitlines on the raw cell',
     {'herne_blocks': herne_splitlines}),
    ('ALTO labels', 'any Main-like zone or line label', 'MainZone blocks; DefaultLine, Main or unlabeled lines',
     {'alto_blocks': alto_exact_labels}),
    ('Vienna marginalia', 'custom or type names marginalia', 'any region attribute names marginalia',
     {'vienna_blocks': vienna_any_attribute}),
]


def main():
    base, data, own = streams()
    rows = []
    for step, blind, code, patch in VARIANTS:
        saved = {name: getattr(L, name) for name in patch}
        for name, value in patch.items():
            setattr(L, name, value)
        new = streams()[0]
        for name, value in saved.items():
            setattr(L, name, value)
        rows.append([step, blind, code, moved(base, new, 'pooled'), moved(base, new, 'own'), ''])
    n = pilcrow_after_mark(data)
    rows.append(['explicit marks on pilcrow lines', 'first lines skip previous-line marks',
                 'Vienna and Berlin apply them to every line', n, n, ''])
    n = pilcrow_test_differs(data)
    rows.append(['Berlin pilcrow test', 'reads w text and pc punctuation',
                 'reads all line text outside expan, note and del', n, n, ''])
    before = gate_draws(data, own)
    R.random = types.SimpleNamespace(Random=SampleRandom)
    after = gate_draws(data, own)
    R.random = random
    rows.append(['shuffle call', 'Random(641).shuffle on a copy of each sorted line',
                 'Random(641).sample(line, len(line))', 0, 0,
                 f'{sum(x != y for x, y in zip(before, after))} of 21 gate rows change'])
    with open(os.path.join(HERE, '..', 'results', 't1541', 'readings.csv'), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            rows.append([r['step'], r['planned'], r['used'], '', '',
                         f"the plan's reading gives {r['value_under_plan']} for {r['forcing_pooled_value']}"])
    with open(os.path.join(HERE, '..', 'results', 't1541', 'unstated.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'recount_before_code', 'reviewed_code', 'pooled_lines_moved', 'own_lines_moved', 'effect'])
        w.writerows(rows)
    for r in rows[:-8]:
        print(r[0], r[3], r[4], r[5], sep=' | ')


if __name__ == '__main__':
    main()
