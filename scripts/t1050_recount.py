"""Independent first-word and page-resampling checks for labels and rings."""
import argparse
import csv
import io
import math
import os
from pathlib import Path
import re
from bisect import bisect_right
from collections import Counter, defaultdict

OUT = Path(__file__).resolve().parents[1] / 'results' / 't1050'
PAGE = r'f[0-9]+[rv][0-9]?'
GLYPHS = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
TAGGED = re.compile(rf'<({PAGE})>\s.*?\$L=([AB])')
ENTRY = re.compile(rf'<({PAGE})\.(\d+[a-z]?),[@+*=~&]?([LCRP])(\w?)>\s*(.*)')
PREFIX = {'ch', 'sh'}


def read(lines):
    languages = {}
    kinds = {'label': [], 'ring': []}
    totals = Counter()
    middle = []
    for line in lines:
        head = TAGGED.match(line)
        if head:
            languages[head[1]] = head[2]
            continue
        entry = ENTRY.match(line)
        if not entry:
            continue
        page, serial, code, suffix, text = entry.groups()
        lang = languages.get(page, 'none')
        text = re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)
        text = re.sub('<[^>]*>', '', text.replace('<->', '.|.'))
        text = re.sub(r'\{([^}]*)\}', r'\1', text)
        tokens = [t for t in re.split(r'[.,]', text) if t]
        if code != 'P':
            if not suffix:
                continue
            group = 'label' if code == 'L' else 'ring'
            totals[group] += 1
            first = next((t for t in tokens if t != '|'), '')
            if re.fullmatch('[a-z]+', first):
                totals[group+'_readable'] += 1
                word = tuple(GLYPHS.findall(first))
                if len(word) >= 2 and word[0] in PREFIX:
                    kinds[group].append((lang, page, word))
        elif serial.isdigit():
            line_words, gaps = [], set()
            for t in tokens:
                if t == '|':
                    gaps.add(len(line_words))
                elif re.fullmatch('[a-z]+', t):
                    line_words.append(tuple(GLYPHS.findall(t)))
            for i in range(1, len(line_words)-1):
                middle.append((lang, page, line_words[i], i in gaps or i+1 in gaps))
    return kinds, totals, middle


def contrast(groups, mutate=False):
    terms, weight = [], 0
    for n, total, m, pool in groups:
        if n >= 2 and m >= 5:
            if mutate and not terms:
                mutate = False
                continue
            terms.append(total-n*pool/m)
            weight += n
    return math.fsum(terms)/weight if weight else None


def toy(mutate):
    lines = """<f1r> <! $L=B>
<f1r.1,@L0> [cha:shu],shy
<f1r.2,@L0> ?.chok
<f1r.3,+R0> shckh
<f1r.4,@P0> xx.chy<->aaa.bb.oo
<f2v> <! $I=A>
<f2v.1a,=C1> {ch}or
<f2v.2,@L0> sh
<f2v.3,@L0> <->shy""".splitlines()
    groups, totals, middle = read(lines)
    observed = contrast([(2, 6, 5, 5), (3, 0, 6, 6), (1, 9, 8, 1), (3, 9, 0, 0)], mutate)
    tests = {
        'label': groups['label'] == [('B', 'f1r', ('ch', 'a')), ('none', 'f2v', ('sh', 'y'))],
        'ring': groups['ring'] == [('B', 'f1r', ('sh', 'ckh')), ('none', 'f2v', ('ch', 'o', 'r'))],
        'readable': totals['label_readable'] == 3 and totals['label'] == 4,
        'gap': [w[-1] for w in middle] == [True, True, False],
        'one sided': contrast([(2, 3, 0, 0), (0, 0, 6, 6)]) is None,
        'weighted D': observed == .2,
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: '+str([k for k in tests if not tests[k]]))
    return [('check', 'status')] + [(name, 'pass') for name in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    target = OUT / (name+'.csv')
    if verify:
        if target.read_bytes() != data:
            raise SystemExit('Replay mismatch in '+name)
    else:
        target.write_bytes(data)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    opts = p.parse_args()
    emit('toy', toy(opts.mutate), opts.verify)
    print("Toy passed")
