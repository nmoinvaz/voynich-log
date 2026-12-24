"""G of the letterbooks as written, and the verdict. Writes score.json and score.md."""
import json
import statistics
import sys
from pathlib import Path

import t1788_lib as T

RES = Path(__file__).resolve().parent.parent / 'results/t1788'
SUPPORT, SUPPORT_WRITERS = 1.30, 2
REFUTE = 1.003
ARMS = (('main', 'folded, written lines'), ('raw', 'as written, not folded'), ('nine', '9-word chunks'))
OTHER_SEEDS = (1789, 1790, 1791, 1792)


def median(values):
    return None if not values or None in values else statistics.median(values)


def verdict(medians, negative):
    if any(m is None for m in medians):
        return 'undecided'
    if sum(m >= SUPPORT for m in medians) >= SUPPORT_WRITERS:
        return 'supported' if negative else 'control-failed'
    if all(m <= REFUTE for m in medians):
        return 'refuted'
    return 'undecided'


def score(lines, gate):
    writers = {}
    for writer in T.WRITERS:
        main = T.segments(T.words(lines, writer))
        assert len(main) == T.NRUNS, (writer, len(main))
        arms = {'main': main,
                'raw': T.segments(T.words(lines, writer, T.as_written)),
                'nine': [T.chunks(run) for run in main]}
        rows = {name: [T.score(run) for run in arm] for name, arm in arms.items()}
        rows['median'] = {name: median([r['G'] for r in rows[name]]) for name, _ in ARMS}
        rows['seeds'] = {str(s): median([T.score(run, s)['G'] for run in main]) for s in OTHER_SEEDS}
        writers[writer] = rows
    pooled = [T.score(run) for run in T.segments(T.words(lines), None)]
    return {'writers': writers, 'pooled': pooled, 'pooled_median': median([r['G'] for r in pooled]),
            'verdict': verdict([writers[w]['median']['main'] for w in T.WRITERS], gate['negative'])}


def fmt(x):
    return 'undefined' if x is None else f'{x:.3f}'


def table(result):
    md = ['| writer | run | link before | link after | G | types | merged types | one-off | '
          'merged one-off |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    groups = [(w, result['writers'][w]['main']) for w in T.WRITERS] + [('pooled', result['pooled'])]
    for name, rows in groups:
        for i, r in enumerate(rows):
            md.append(f"| {name} | {i} | {r['before']:.4f} | {r['after']:.4f} | {fmt(r['G'])} "
                      f"| {r['types']} | {r['types_merged']} | {r['oneoff']:.1%} "
                      f"| {r['oneoff_merged']:.1%} |")
    md += ['', '| writer | median G, deciding | ' + ' | '.join(label for _, label in ARMS[1:])
           + ' | shuffle seeds 1789 to 1792 |', '|---|---:|---:|---:|---|']
    for w in T.WRITERS:
        r = result['writers'][w]
        md.append(f"| {w} | " + ' | '.join(fmt(r['median'][name]) for name, _ in ARMS)
                  + ' | ' + ', '.join(fmt(x) for x in r['seeds'].values()) + ' |')
    md += ['', '| writer, median of 5 runs | link before | link after | types | merged types '
           '| types removed | one-off | merged one-off |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name, rows in groups:
        m = {k: statistics.median(r[k] for r in rows)
             for k in ('before', 'after', 'types', 'types_merged', 'oneoff', 'oneoff_merged')}
        removed = statistics.median(1 - r['types_merged'] / r['types'] for r in rows)
        md.append(f"| {name} | {m['before']:.4f} | {m['after']:.4f} | {m['types']} "
                  f"| {m['types_merged']} | {removed:.1%} | {m['oneoff']:.1%} "
                  f"| {m['oneoff_merged']:.1%} |")
    md += ['', f"All writers pooled, median G: {fmt(result['pooled_median'])}.", '',
           f"Verdict: {result['verdict']}."]
    return '\n'.join(md) + '\n'


def main():
    gate = json.loads((RES / 'gate.json').read_text())
    if not gate['positive']:
        sys.exit('positive control failed: the manuscript is not scored')
    lines, _ = T.written_lines()
    result = score(lines, gate)
    (RES / 'score.json').write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
    (RES / 'score.md').write_text(table(result), encoding='utf-8')
    print(table(result), end='')


if __name__ == '__main__':
    main()
