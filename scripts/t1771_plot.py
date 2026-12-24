"""Forecast power by planted log odds ratio, against the plan's bar."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption, footnote,
                         host_specs, marker)

OUT = os.environ.get('T1771_OUT') or os.path.join(HERE, '..', 'results', 't1771')
REPO = 'https://github.com/nmoinvaz/voynich-log'
X, Y, W, H = 70, 70, 580, 300
BAR = 970


def main():
    with open(os.path.join(OUT, 'needed.tsv')) as f:
        points = [(float(shift), int(found)) for shift, found in
                  (line.split('\t') for line in f.read().splitlines()[1:])]
    print('planted log OR\tcopies of 1,000 below .01')
    for shift, found in points:
        print(f'{shift:.2f}\t{found}')

    svg = Svg(700)
    caption(svg, 16, 24, 'The planted effect of .4 was too small to find reliably',
            'Copies of 1,000 reaching p below .01, from margins only. The manuscript was not scored.')
    xmap, ymap = axes(svg, X, Y, W, H, (0.38, 0.62), (600, 1000), 'planted log odds ratio',
                      'copies below .01 (of 1,000)', xfmt=lambda v: f'{v:.2f}')
    svg.line(X, ymap(BAR), X + W, ymap(BAR), INK_SOFT, 1)
    svg.text(X + 8, ymap(BAR) - 6, f'bar: {BAR}', size=12)
    for (a, m), (b, n) in zip(points, points[1:]):
        svg.line(xmap(a), ymap(m), xmap(b), ymap(n), SERIES[0], 2)
    for shift, found in points:
        marker(svg, 'circle', xmap(shift), ymap(found), SERIES[0], f'{shift:.2f}: {found} of 1,000')
    callout(svg, xmap(points[0][0]), ymap(points[0][1]), f"the issue's .4: {points[0][1]}",
            dx=34, dy=18)
    callout(svg, xmap(points[-1][0]), ymap(points[-1][1]),
            f'first to pass, {points[-1][0]:.2f}: {points[-1][1]}', dx=-70, dy=-2)
    better_hint(svg, X, Y, W, H, where='right', label='more power')
    height = footnote(svg, ['t1771_run.py gates, CPython 3.14', 'Nuremberg Letterbooks'],
                      host_specs(), [], Y + H + 40, repo_url=REPO)
    with open(os.path.join(OUT, 'power.svg'), 'w') as f:
        f.write(svg.finish(height))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
