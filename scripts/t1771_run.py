"""Steps of T1771: `counts`, `reference`, `gates`, `score` or `beside`."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from collections import Counter

from t1771_load import MINIM, digest, units
from t1771_mh import (HEADER, cells, copies, extreme, moving, permutations, row, strata, test)

OUT = os.environ.get('T1771_OUT') or os.path.join(HERE, '..', 'results', 't1771')
SHIFT = 0.4
COPIES = 1000
MINIMUM = 50


def write(name, lines):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w') as f:
        f.writelines(lines)
    sys.stdout.writelines(lines)


def counts(first, inside, stats):
    import t1766_load

    before = sum(u.edge == 'initial' and u.pair == 0 for u in t1766_load.units()[0])
    lost = ('first-letter unit in an expanded word, left out',
            'first-letter unit after an expansion-only token, left out')
    assert before == len(first) + sum(stats[k] for k in lost), (before, len(first))
    write('loader.tsv', [f'{k}\t{stats[k]}\n' for k in sorted(stats)] + [
        f'T1766 initial i/dotless i units\t{before}\n',
        f'first-letter units\t{len(first)}\n', f'first-letter digest\t{digest(first)}\n',
        f'inside-word units\t{len(inside)}\n', f'inside-word digest\t{digest(inside)}\n'])
    lines = ['set\twriter\tbook\tunits\tafter minim\tdotted\tstrata\tstrata that move\t'
             'units in them\tafter minim in them\tdotted in them\n']
    for name, rows in (('first letter', first), ('inside word', inside)):
        groups = {}
        for u in rows:
            groups.setdefault((int(u.writer), u.book), []).append(u)
        for key in sorted(groups) + [None]:
            sel = rows if key is None else groups[key]
            table = cells(sel)
            used = [c for c in table.values() if moving(c)]
            writer, book = ('all', 'all') if key is None else key
            lines.append('\t'.join(map(str, [
                name, writer, book, len(sel), sum(u.prev in MINIM for u in sel),
                sum(u.form for u in sel), len(table), len(used),
                sum(c[0] + c[1] for c in used), sum(c[0] for c in used),
                sum(c[2] for c in used)])) + '\n')
    write('counts.tsv', lines)
    return 0


def reference(inside):
    result = test(inside)
    write('reference.tsv', [HEADER, row('inside the word', result)])
    return 0 if result[-1] is not None and result[-1] < 0.001 else 3


def gates(first):
    # margins only: the observed count after a minim letter is dropped here
    margins = [c[:3] for c in strata(first)]
    null = permutations(margins)
    ordered = sorted(null, reverse=True)
    lines = ['check\tshift\tcopies below .01\tof\tbar\tpass\n']
    passed = True
    for name, shift, bar, sign in (('size', 0.0, 20, 'at most'),
                                   ('power', SHIFT, 970, 'at least')):
        found = sum(extreme(null, value)[1] < 0.01 for value in copies(margins, shift, COPIES))
        good = found <= bar if name == 'size' else found >= bar
        passed &= good
        lines.append(f'{name}\t{shift:.2f}\t{found}\t{COPIES}\t{sign} {bar}\t'
                     f'{"yes" if good else "no"}\n')
    write('gates.tsv', lines)
    write('null.tsv', ['draws above it\t|log OR| in the permutations\n'] +
          [f'{k}\t{ordered[k]:.4f}\n' for k in (99, 499)])
    if found < 970:
        shift = SHIFT
        steps = ['shift\tcopies below .01\n', f'{shift:.2f}\t{found}\n']
        while found < 970 and shift < 3:
            shift = round(shift + 0.05, 2)
            found = sum(extreme(null, value)[1] < 0.01
                        for value in copies(margins, shift, COPIES))
            steps.append(f'{shift:.2f}\t{found}\n')
        write('needed.tsv', steps)
    return 0 if passed else 3


def passed_gates():
    with open(os.path.join(OUT, 'gates.tsv')) as f:
        rows = f.read().splitlines()[1:]
    with open(os.path.join(OUT, 'reference.tsv')) as f:
        p = float(f.read().splitlines()[1].split('\t')[-1])
    return p < 0.001 and len(rows) == 2 and all(r.endswith('\tyes') for r in rows)


def score(first):
    assert passed_gates()
    write('score.tsv', [HEADER, row('first letter', test(first))])
    return 0


def beside(first, inside):
    assert passed_gates()
    lines = [HEADER]
    lines.append(row('after a previous word with no expan',
                     test([u for u in first if not u.prev_expanded])))
    lines.append(row('inside the word, final letters left out',
                     test([u for u in inside if not u.final])))
    for writer in sorted({u.writer for u in first}, key=int):
        lines.append(row(f'writer {writer}', test([u for u in first if u.writer == writer])))
    write('beside.tsv', lines)

    table = cells(first)
    held = [u for u in first if moving(table[u.word, int(u.writer), u.book])]
    letters = Counter(u.prev for u in held)
    shares = ['previous letter\tminim\tunits that move\tdotted\texpected dotted\t'
              'dotted minus expected, share\tlog OR against the rest\tp\n']
    groups = sorted((x for x, n in letters.items() if n >= MINIMUM), key=lambda x: (-letters[x], x))
    for letter in groups + ['other']:
        def chosen(u):
            return u.prev == letter if letter != 'other' else u.prev not in groups

        sel = [u for u in held if chosen(u)]
        if not sel:
            continue
        dotted = sum(u.form for u in sel)
        expected = 0.0
        for u in sel:
            cell = table[u.word, int(u.writer), u.book]
            expected += cell[2] / (cell[0] + cell[1])
        result = test(first, chosen)
        value, p = result[5], result[8]
        shares.append(f'{letter}\t{"yes" if letter in MINIM else "no"}\t{len(sel)}\t{dotted}\t'
                      f'{expected:.1f}\t{(dotted - expected) / len(sel):+.4f}\t'
                      + ('\t\n' if value is None else f'{value:.4f}\t{p:.6f}\n'))
    write('letters.tsv', shares)
    return 0


def main(mode):
    first, inside, stats = units()
    if mode == 'counts':
        return counts(first, inside, stats)
    if mode == 'reference':
        return reference(inside)
    if mode == 'gates':
        return gates(first)
    if mode == 'score':
        return score(first)
    if mode == 'beside':
        return beside(first, inside)
    raise SystemExit(f'unknown step {mode}')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
