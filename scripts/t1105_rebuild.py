"""Reconstruct the FG2a panel input without writing any transcription to disk."""
import argparse
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/t1105'
LOCATION = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*')
HEADER = re.compile(r'<(f\d+[rv]\d?)>\s.*\$L=[AB]')
DIGRAPHS = ('DZ', 'HZ', 'PZ', 'FZ')
UNITS = re.compile(r'@\d{3};|.')
SPECIAL = re.compile(r'<[^>]*>|[.,]')
TAG = re.compile(r'<[^>]*>')


def unbrace(s):
    return re.sub(r'\{([^}]*)\}', r'\1', s)


def first_choice(s):
    return re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], s)


def gap_keys(reference):
    for line in reference.splitlines():
        m = LOCATION.match(line)
        if not m or not m[4].startswith('P'):
            continue
        text = first_choice(line[m.end():])
        text = unbrace(re.sub(r'<[!@][^>]*>', '', text))
        plain = TAG.sub('', re.sub(r'<[-~]>', '\t', text.replace('\t', ' ')))
        # A gap is a preceding separator, so a trailing flag alone has no token.
        if re.search(r'\t[\s.,]*[^\s.,]', plain):
            yield m[1], int(m[2])


def construct(native, references, mapping, mutate=False):
    flagged = set().union(*(gap_keys(ref) for ref in references))
    table = dict(mapping)
    # Reserve single units before splitting off tags or normalizing braces.
    codes = {s: f'@{200+i};' for i, s in enumerate(DIGRAPHS)}
    if any(code in native for code in codes.values()):
        raise ValueError('A reserved unit already occurs in the source')
    if not mutate:
        native = re.sub(r'[DHPF]Z', lambda m: codes[m[0]], native)
        table.update({code: mapping.get(s, '?') for s, code in codes.items()})

    def convert(part):
        chars = UNITS.findall(unbrace(first_choice(part)))
        return ''.join(table.get(c, '?') for c in chars if not c.isspace())

    out = io.StringIO()
    added = 0
    for line in native.splitlines():
        m = LOCATION.match(line)
        if not m:
            out.write(line+'\n')
            continue
        offset = m.end()
        out.write(line[:offset])
        for token in SPECIAL.finditer(line, offset):
            out.write(convert(line[offset:token.start()]))
            out.write(token[0])
            offset = token.end()
        out.write(convert(line[offset:]))
        if m[4].startswith('P') and (m[1], int(m[2])) in flagged:
            out.write('<->')
            added += 1
        out.write('\n')
    return out.getvalue().encode('utf-8'), added


def inventory(blob):
    lines = blob.decode('utf-8').splitlines()
    labeled = {h[1] for line in lines if (h := HEADER.match(line))}
    eligible = skipped = none = unreadable = total = 0
    for line in lines:
        m = LOCATION.match(line)
        if not m or m[3] in ('/', '!') or not m[4].startswith('P'):
            continue
        raw = first_choice(line[m.end():]).replace('<->', '.')
        text = unbrace(TAG.sub('', raw))
        tokens = [t for t in re.split('[.,]', text) if t]
        total += len(tokens)
        unreadable += sum('?' in t for t in tokens)
        if tokens and m[1] in labeled:
            eligible += 1
            index = next((i for i,t in enumerate(tokens) if not t.startswith('?')), None)
            if index is None:
                none += 1
            elif index:
                skipped += 1
    return eligible, skipped, none, unreadable, total


def toy(mutate):
    # Invented forms and mapping isolate the conversion and the two denominators.
    table = dict(DZ='ab', HZ='cd', PZ='ef', FZ='gh', D='d', Z='z', A='a')
    source = ('<f1r> <! $L=A>\n<f1r.1,@P0> DZ.HZ,PZ.FZ\n'
              '<f1r.2,+P0> X.A\n<f1r.3,+P0> A@123;.A\n'
              '<f1r.4,+P0> X\n<f1r.5,=L0> A\n'
              '<f2v> <! $I=H>\n<f2v.1,@P0> {A}.[A:X]<$>\n')
    one = ('<f1r.1,@P0> a<->b\n<f1r.2,+P0> a<~>b\n'
           '<f1r.3,+P0> a<->\n<f1r.5,+P0> a<->b\n')
    two = '<f1r.1,@P0> a<~>b\n<f1r.4,+P0> a<->b\n'
    want = (b'<f1r> <! $L=A>\n<f1r.1,@P0> ab.cd,ef.gh<->\n'
            b'<f1r.2,+P0> ?.a<->\n<f1r.3,+P0> a?.a\n'
            b'<f1r.4,+P0> ?<->\n<f1r.5,=L0> a\n'
            b'<f2v> <! $I=H>\n<f2v.1,@P0> a.a<$>\n')
    result, flags = construct(source, (one, two), table, mutate)
    repeats = construct(source, (two, one), table, mutate)
    counts = inventory(result)
    tests = {
        'single digraphs': b'ab.cd,ef.gh' in result,
        'unmapped units': b'?.a<->' in result and b'a?.a' in result,
        'gap union and page separation': flags == 3 and result.endswith(b'a.a<$>\n'),
        'skipped and missing openers': counts[:3] == (4, 1, 1),
        'internal unknown and unlabeled page': counts[3:] == (3, 11),
        'known bytes': result == want,
        'deterministic bytes': repeats == (result, flags),
    }
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'status')]+[(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    payload = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != payload:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(payload)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify)
