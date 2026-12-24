"""Share of word-final s written long, by the next word's first letter, with and without words the
editor expanded."""
import os

from data_graphs import (SERIES, Svg, axes, better_hint, callout, caption, footnote, host_specs,
                         legend, marker)

OUT = os.environ.get('T1766_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1766')
REPO = 'https://github.com/nmoinvaz/voynich-log'
X, Y, W, H = 70, 92, 590, 300


def main():
    points = []
    with open(os.path.join(OUT, 'shares.tsv')) as f:
        for line in f.read().splitlines()[1:]:
            pair, edge, letter, *counts = line.split('\t')
            if pair != 's/ſ' or edge != 'final' or letter == 'other':
                continue
            plain, marked, plain_x, marked_x = map(int, counts)
            full = plain - plain_x + marked - marked_x
            points.append((letter, marked / (plain + marked), (marked - marked_x) / full,
                           plain + marked, full))
    points.sort(key=lambda p: (-p[1], p[0]))

    print('next letter\tall words\tunits\tnot expanded\tunits')
    for letter, every, full, n, n_full in points:
        print(f'{letter}\t{every:.1%}\t{n}\t{full:.1%}\t{n_full}')

    svg = Svg(700)
    caption(svg, 16, 24, "Most long ſ at a word's end belongs to an abbreviated word",
            'Share of word-final s written long, by the first letter of the next word on the line.')
    legend(svg, X + W, 66, [('all words (scored)', SERIES[0]),
                            ('words with no expansion (post hoc)', SERIES[1])])
    xmap, ymap = axes(svg, X, Y, W, H, (-0.5, len(points) - 0.5), (0, 50),
                      "first letter of the next word", 'written long (%)', xfmt=lambda v: '')
    for k, (letter, every, full, n, n_full) in enumerate(points):
        svg.text(xmap(k), Y + H + 15, letter, size=12, anchor='middle')
        marker(svg, 'circle', xmap(k), ymap(100 * every), SERIES[0],
               f'before {letter}, all words: {every:.1%} of {n}')
        marker(svg, 'square', xmap(k), ymap(100 * full), SERIES[1],
               f'before {letter}, not expanded: {full:.1%} of {n_full}')
    letter, every, full, *_ = points[0]
    callout(svg, xmap(0), ymap(100 * every), f'before {letter}: {every:.1%}', dx=34, dy=-6)
    callout(svg, xmap(0), ymap(100 * full), f'same, not expanded: {full:.1%}', dx=34, dy=-44)
    better_hint(svg, X, Y, W, H, where='right', label='more long ſ')
    height = footnote(svg, ['t1766_posthoc.py, CPython 3.14', 'Nuremberg Letterbooks'],
                      host_specs(), [], Y + H + 40, repo_url=REPO)
    with open(os.path.join(OUT, 'final_s.svg'), 'w') as f:
        f.write(svg.finish(height))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
