"""Independent XML and raw-text comparison for Bible controls."""
import argparse
import csv
import io
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 't1039'


def as_csv(rows):
    stream = io.StringIO()
    csv.writer(stream, lineterminator='\n').writerows(rows)
    return stream.getvalue().encode()


def verses(data, leak=False):
    for _, node in ET.iterparse(io.BytesIO(data), events=('end',)):
        if node.tag != 'seg':
            continue
        ident = node.get('id', '')
        if re.fullmatch(r'b\.[^.]+\.\d+\.\d+', ident):
            yield ident, ('seg ' if leak else '') + ''.join(node.itertext())
        node.clear()


def gate(mutate=False):
    sample = b'''<doc>outside<seg id="else">ignore</seg>
    <seg id="b.GEN.1.1" type="verse">A <!--drop--><sup class="bold">small</sup> word</seg>
    <seg id="b.GEN.1.2" type="verse"/>
    <seg id="b.GEN.1.3" type="verse">The &lt;next&gt; one.</seg>outside</doc>'''
    wanted = [('b.GEN.1.1', 'A small word'), ('b.GEN.1.2', ''),
              ('b.GEN.1.3', 'The <next> one.')]
    got = list(verses(sample, leak=mutate))
    if got != wanted:
        raise SystemExit('XML gate failed: ' + repr(got))
    demo = b'''<doc><seg id="b.GEN.1.1" type="verse">old <sup class="versenum">2</sup> book</seg>
    <seg id="b.GEN.1.2" type="verse"/><seg id="b.GEN.1.3" type="verse">more</seg></doc>'''
    raw = re.findall(r'<seg [^>]*>(.*?)</seg>', demo.decode(), re.S)
    fields = [re.findall('[a-z]+', text.lower()) for text in raw]
    if fields != [['old', 'sup', 'class', 'versenum', 'sup', 'book'],
                  ['seg', 'id', 'b', 'gen', 'type', 'verse', 'more']]:
        raise SystemExit('Tag leak fixture failed')
    if [s for _, s in verses(demo)] != ['old 2 book', '', 'more']:
        raise SystemExit('Text loss on tag leak fixture')
    return as_csv([('case', 'id', 'text'), *(('XML', *row) for row in got),
                   *(('raw', i, ' '.join(words)) for i, words in enumerate(fields))])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mutate', action='store_true')
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    content = gate(args.mutate)
    if args.verify:
        if (OUT/'gate.csv').read_bytes() != content:
            raise SystemExit('Gate changed')
    else:
        (OUT/'gate.csv').write_bytes(content)
    print('XML toy passed')


if __name__ == '__main__':
    main()
