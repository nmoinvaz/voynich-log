"""Power curve of the T1763 forecast: copies below .01 against the planted shift."""
import os
import sys

from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,
                         host_specs, marker)

OUT = os.environ.get('T1763_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1763')
REPO = 'https://github.com/nmoinvaz/voynich-log'
X, Y, W, H = 70, 66, 560, 280


def main():
    with open(os.path.join(OUT, 'curve.tsv')) as f:
        rows = [line.split('\t') for line in f.read().splitlines()[1:]]
    points = [(float(s), int(n) / int(of)) for s, n, of in rows]
    for shift, share in points:
        print(f'{shift:.1f}\t{share:.1%}')

    svg = Svg(700)
    caption(svg, 16, 24, 'The planted effect the rule asks for is too small for this test',
            'Copies of the across-space table with p below .01, 1,000 per shift. '
            'No observed association is used.')
    last = max(s for s, _ in points)
    xmap, ymap = axes(svg, X, Y, W, H, (0, last), (0, 100),
                      'planted shift of the commoner form (log odds)',
                      'copies with p below .01 (%)')
    svg.line(X, ymap(97), X + W, ymap(97), INK)
    svg.text(X + 8, ymap(97) - 6, '97% needed', size=11, fill=INK)
    path = ' '.join(f'{xmap(s):.1f},{ymap(100 * v):.1f}' for s, v in points)
    svg.add(f'<polyline points="{path}" fill="none" stroke="{SERIES[0]}" stroke-width="2"/>')
    for shift, share in points:
        marker(svg, 'circle', xmap(shift), ymap(100 * share), SERIES[0],
               f'shift {shift:.1f}: {share:.1%}')
    values = dict(points)
    callout(svg, xmap(0.3), ymap(100 * values[0.3]), f'rule, shift .3: {values[0.3]:.1%}',
            dx=-30, dy=-28)
    callout(svg, xmap(0), ymap(100 * values[0.0]), f'no effect: {values[0.0]:.1%}',
            dx=120, dy=-10)
    better_hint(svg, X, Y, W, H, where='right', label='more power')
    height = footnote(svg, ['t1763_sim.py, CPython 3.14', 'Nuremberg Letterbooks'],
                      host_specs(), [], Y + H + 40, repo_url=REPO)
    with open(os.path.join(OUT, 'power.svg'), 'w') as f:
        f.write(svg.finish(height))
    return 0


if __name__ == '__main__':
    sys.exit(main())
