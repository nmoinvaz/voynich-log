"""G of each run, as written and with planted spellings, from score.json and gate.json."""
import json
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / 'results/t1788'
score = json.loads((RES / 'score.json').read_text())
gate = json.loads((RES / 'gate.json').read_text())
WRITERS = ('9', '1', '7')
ARMS = (('as written', SERIES[0], -0.24, lambda w: score['writers'][w]['main']),
        ('planted at word edges', SERIES[1], 0.0, lambda w: gate['writers'][w]['edge']),
        ('planted inside words', SERIES[-1], 0.24, lambda w: gate['writers'][w]['inner']))

x, y, w, h = 80, 84, 760, 420
svg = Svg(920)
svg.text(16, 24, "Does a 15th-century writer's own spelling gain word links under the Voynich's merge?",
         size=15, fill='#0b0b0b')
svg.text(16, 42, 'G = link after the merge / link before. One dot per run of 11,000 words. '
         'Above 1 the merge strengthens the link.', size=11)
legend(svg, x + w, 68, [(name, color) for name, color, _, _ in ARMS])
xmap, ymap = axes(svg, x, y, w, h, (0.5, 3.5), (0.4, 2.4), 'Nuremberg council writer',
                  'G (link after / link before)',
                  xfmt=lambda v: f'writer {WRITERS[int(v) - 1]}', yfmt=lambda v: f'{v:.1f}')
for value, label, dy in ((1.93, 'Voynich A 1.93', -5), (1.64, 'Voynich B 1.64', -5),
                         (1.5, 'gate 1.5', 12), (1.3, 'supported 1.30', -5),
                         (1.003, 'refuted 1.003', -5)):
    svg.add(f'<line x1="{x}" y1="{ymap(value):.1f}" x2="{x + w}" y2="{ymap(value):.1f}" '
            f'stroke="{INK_SOFT}" stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(x + 6, ymap(value) + dy, label, size=10)

print('| writer | arm | median G | runs |\n|---|---|---:|---|')
for i, writer in enumerate(WRITERS, 1):
    for name, color, shift, rows in ARMS:
        values = [r['G'] for r in rows(writer)]
        for k, g in enumerate(values):
            marker(svg, 'circle', xmap(i + shift + (k - 2) * 0.035), ymap(g), color,
                   f'writer {writer}, {name}, run {k}: G {g:.3f}')
        print(f"| {writer} | {name} | {statistics.median(values):.3f} | "
              + ', '.join(f'{g:.3f}' for g in values) + ' |')
medians = [score['writers'][wr]['median']['main'] for wr in WRITERS]
callout(svg, xmap(2 - 0.24), ymap(medians[1]),
        f'as written {min(medians):.2f} to {max(medians):.2f}: the merge weakens the link',
        dx=26, dy=34)
better_hint(svg, x, y, w, h, where='right', label='more gain')
height = footnote(svg, ['scripts/t1788_*.py, plan bce3b86a',
                        'Nuremberg Letterbooks 2-5'], host_specs(), [],
                  y + h + 44, repo_url='https://github.com/nmoinvaz/voynich-log')
(RES / 't1788.svg').write_text(svg.finish(height), encoding='utf-8')
