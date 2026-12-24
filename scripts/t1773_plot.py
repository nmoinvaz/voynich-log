"""Log odds ratios with 95% intervals, inside words and across the space."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, caption, footnote,
                         host_specs, marker)

OUT = os.environ.get('T1773_OUT') or os.path.join(HERE, '..', 'results', 't1773')
REPO = 'https://github.com/nmoinvaz/voynich-log'
X, Y, W, H = 270, 70, 440, 260
PLANTED = .6
ROWS = (  # top to bottom
    ('inside the word', 'inside the word'),
    ('across the space', 'across the space (decides)'),
    ('after a previous word with no expan', 'after a word written in full'),
    ('after a previous word with an expan', 'after an abbreviated word, post hoc'),
    ('previous letter t left out', 'previous letter t left out, post hoc'),
)


def main():
    with open(os.path.join(OUT, 'posthoc.tsv')) as f:
        lines = [line.split('\t') for line in f.read().splitlines()]
    found = {row[0]: dict(zip(lines[0], row)) for row in lines[1:]}
    place = {len(ROWS) - k: row for k, row in enumerate(ROWS)}

    svg = Svg(800)
    caption(svg, 16, 24, 'Across the space the link is weak, and sits after abbreviated words',
            'Log odds ratio of a dotted first i after a minim letter, word held, with 95% '
            'intervals. Diamonds are post hoc.')
    xmap, ymap = axes(svg, X, Y, W, H, (-0.4, 2.0), (0.5, len(ROWS) + 0.5),
                      'log odds ratio (0 is no link)', 'reading', xfmt=lambda v: f'{v:g}',
                      yfmt=lambda v: place[round(v)][1])
    for value, label in ((0, ''), (PLANTED, f'planted {PLANTED:g}')):
        svg.line(xmap(value), Y, xmap(value), Y + H, INK_SOFT, 1)
        if label:
            svg.text(xmap(value) + 5, Y + 12, label, size=11)
    print('reading\tlog OR\tlow 95\thigh 95\tp')
    for height, (name, label) in place.items():
        row = found[name]
        value, low, high = (float(row[k]) for k in ('log OR', 'low 95', 'high 95'))
        y = ymap(height)
        svg.line(xmap(low), y, xmap(high), y, SERIES[0], 2)
        shape = 'diamond' if row['kind'] == 'post hoc' else 'circle'
        p = float(row['p'])
        shown = 'p = .0001' if p < .00015 else f'p = {p:.4f}'.replace('0.', '.', 1)
        marker(svg, shape, xmap(value), y, SERIES[0],
               f'{label}: {value:.2f} ({low:.2f} to {high:.2f}), {shown}')
        svg.text(xmap(value), y - 10, f'{value:.2f}, {shown}', size=11, fill=INK,
                 anchor='middle', tabular=True)
        print(f'{name}\t{value:.4f}\t{low:.4f}\t{high:.4f}\t{p:.6f}')
    better_hint(svg, X, Y, W, H, where='axis', label='stronger')
    height = footnote(svg, ['t1773_posthoc.py, CPython 3.14', 'Nuremberg Letterbooks'],
                      host_specs(), [], Y + H + 40, repo_url=REPO)
    with open(os.path.join(OUT, 'odds.svg'), 'w') as f:
        f.write(svg.finish(height))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
