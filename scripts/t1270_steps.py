"""One-at-a-time effect of each unstated parse step. Usage: t1270_steps.py unstated.csv"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1270_recount as R  # noqa: E402

STEPS = {
    'language_pages_only': ('Which pages count', 'only pages with $L=A or B', 'every page with P loci'),
    'bridge_empty_lines': ('A P line with no readable word', 'dropped, so its neighbours become consecutive',
                           'kept, so it breaks both pairs'),
    'at_starts_paragraph': ('Paragraph start', '<%> or locus indicator @', '<%> only'),
    'tilde_joins': ('<~> inside a line', 'removed, joining the two sides', 'word break'),
    'bench_is_gallows': ('Class of cth ckh cph cfh', 'the gallows class (t k p f)', 'other'),
    'numbered_folios_only': ('Rosettes page fRos', 'left out: page names must be f<number><r|v>', 'its P loci included'),
}
OTHER = [
    ('Words', 'a-z only; first of [a:b]; comma splits; braces kept as text', 'same', 'none'),
    ('Loci', 'every P type, Pt included', 'same', 'none'),
    ('Exchange draws', 'Random(759).shuffle of lower words, pages in sorted order', 'sort by Random(759) keys, file order',
     'draw-based values only'),
    ('Bootstrap draws', 'numpy default_rng(759), pages sorted', 'random.Random(759)', 'draw-based values only'),
    ('Gate random stream', 'one Random(759) runs through null, fresh copies, goals and plants', 'separate seeds',
     'draw-based values only'),
    ("T708's plant", 'uniform among improving swaps, no overshoot', 'rejection sampling, no overshoot',
     'none: detection depends only on the total reached'),
]


def counts(rule):
    data = Path.home() / 'Source/voynich-log/dl/ivtff'
    out = {}
    for name, filename in R.READINGS.items():
        for unit, pages in R.unit_sets(R.load(data / filename, rule), rule).items():
            t = R.Table(pages)
            out[name, unit] = (t.n, len(t.pages), t.o, round(float(t.e), 1))
    return out


def main():
    full = counts(R.CODE)
    with open(sys.argv[1], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'code_convention', 'blind_choice', 'effect_of_blind_choice_alone'])
        for key, (step, code, blind) in STEPS.items():
            alone = counts({**R.CODE, key: False})
            effect = '; '.join(f'{r} {u} pairs/pages/O/E {full[r, u]} -> {alone[r, u]}'
                               for r, u in full if full[r, u] != alone[r, u]) or 'none'
            w.writerow([step, code, blind, effect])
        w.writerows(OTHER)


if __name__ == '__main__':
    main()
