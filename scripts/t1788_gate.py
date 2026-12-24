"""Controls on planted spellings; computes no unplanted G. Writes gate.json and gate.md."""
import json
import random
import statistics
from pathlib import Path

import t1788_lib as T

RES = Path(__file__).resolve().parent.parent / 'results/t1788'
NSPELL = 3
EDGE_BAR, EDGE_RUNS = 1.5, 4
INNER_BAR = 1.30


def gate(streams):
    """{writer: lines} to the two controls' runs and verdicts."""
    out = {}
    for writer, lines in streams.items():
        letters = T.alphabet(lines)
        rows = {'alphabet': ''.join(letters), 'words': sum(map(len, lines)), 'edge': [], 'inner': []}
        for i, run in enumerate(T.segments(lines)):
            for kind, how in (('edge', T.plant), ('inner', T.plant_inner)):
                rng = random.Random(f'{T.SEED}:{kind}:{writer}:{i}')
                rows[kind].append(T.score(how(run, NSPELL, letters, rng)))
        g = [r['G'] for r in rows['edge']]
        h = [r['G'] for r in rows['inner']]
        rows['edge_pass'] = sum(x is not None and x >= EDGE_BAR for x in g)
        rows['inner_median'] = None if None in h or not h else statistics.median(h)
        rows['positive'] = len(g) == T.NRUNS and rows['edge_pass'] >= EDGE_RUNS
        rows['negative'] = (len(h) == T.NRUNS and rows['inner_median'] is not None
                            and rows['inner_median'] < INNER_BAR)
        out[writer] = rows
    return {'writers': out,
            'positive': all(r['positive'] for r in out.values()),
            'negative': all(r['negative'] for r in out.values())}


def fmt(x):
    return 'undefined' if x is None else f'{x:.3f}'


def table(result):
    md = ['| writer | run | planted | link before | link after | G |', '|---|---:|---|---:|---:|---:|']
    for writer, rows in result['writers'].items():
        for kind, label in (('edge', 'edge'), ('inner', 'interior')):
            for i, r in enumerate(rows[kind]):
                md.append(f"| {writer} | {i} | {label} | {r['before']:.4f} | {r['after']:.4f} "
                          f"| {fmt(r['G'])} |")
    md += ['', '| writer | words | letters | edge runs at G 1.5 or more | positive | interior median G '
           '| negative |', '|---|---:|---:|---:|---|---:|---|']
    for writer, r in result['writers'].items():
        md.append(f"| {writer} | {r['words']} | {len(r['alphabet'])} | {r['edge_pass']}/{T.NRUNS} "
                  f"| {'pass' if r['positive'] else 'fail'} | {fmt(r['inner_median'])} "
                  f"| {'pass' if r['negative'] else 'fail'} |")
    md += ['', f"Positive control: {'pass' if result['positive'] else 'fail'}. "
           f"Negative control: {'pass' if result['negative'] else 'fail'}."]
    return '\n'.join(md) + '\n'


def main():
    lines, stats = T.written_lines()
    result = gate({w: T.words(lines, w) for w in T.WRITERS})
    result['loader'] = dict(sorted(stats.items()))
    RES.mkdir(parents=True, exist_ok=True)
    (RES / 'gate.json').write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')
    (RES / 'gate.md').write_text(table(result), encoding='utf-8')
    print(table(result), end='')


if __name__ == '__main__':
    main()
