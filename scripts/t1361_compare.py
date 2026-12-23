"""Judge T365's report against the T1361 recount.

usage: t1361_compare.py DLDIR REPORT OUTDIR
"""
import csv
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1361_recount as R  # noqa: E402

SRC = 'dl/ivtff/ZL3b-n.txt'
FLIPS = [('alt', 'second'), ('bad', 'drop'), ('comma', 'join'), ('gap', 'join'), ('tilde', 'split'),
         ('rare', 'delete'), ('brace', 'drop'), ('other', 'inner'), ('para', 'marks'),
         ('para', 'nomark'), ('para', 'end'), ('empty', 'keep'), ('pages', 'all'), ('loci', 'all')]
EDGES = {'first': 'start', 'last': 'end', 'ofirst': 'other first', 'olast': 'other last'}


def reported(text):
    """(row, item) -> printed value."""
    out = {}
    names = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) != 6 or cells[0] not in ('A', 'B'):
            continue
        row = f'{cells[0]} {cells[1]}'
        names.append(row)
        out[row, 'paragraphs'] = cells[2]
        for key, cell in (('first', cells[3]), ('last', cells[4])):
            word, pct, top3 = re.fullmatch(r'`(\w+)` \((\d+)%\), (\d+)%', cell).groups()
            out[row, f'{key} word'], out[row, f'{key} share'], out[row, f'{key} top 3'] = word, pct, top3
        (w1, p1), (w2, p2) = re.findall(r'`(\w+)` (\d+)%', cells[5])
        out[row, 'ofirst word'], out[row, 'ofirst share'] = w1, p1
        out[row, 'olast word'], out[row, 'olast share'] = w2, p2
    out['all', 'sections with 30+'] = '; '.join(sorted(names))
    verdict = re.search(r'- Verdict: (.*)', text).group(1)
    for part in verdict.split(';'):
        sec, edge, call = re.fullmatch(r'\s*(\w\w) (start|end): (\w+)', part).groups()
        out[f'{sec[0]} {sec[1]}', f'{edge} call'] = call
    return out


def recounted(res):
    out = {('all', 'sections with 30+'): '; '.join(res['sections_30_plus'])}
    for row, r in res['rows'].items():
        out[row, 'paragraphs'] = str(r['paragraphs'])
        for key in EDGES:
            d = r[key]
            out[row, f'{key} word'], out[row, f'{key} share'] = d['top'], str(d['pct'])
            if key in ('first', 'last'):
                out[row, f'{key} top 3'] = str(d['top3_pct'])
                out[row, f'{EDGES[key]} call'] = d['call']
    return out


def judge(want, got):
    return [(row, item, v, got.get((row, item), 'missing'), got.get((row, item)) == v)
            for (row, item), v in want.items()]


def edge_lines(res, row, item):
    """Source lines behind a value: every line counted at that edge of the row."""
    if row not in res['rows']:
        return []
    key = item.split()[0]
    key = {'start': 'first', 'end': 'last', 'paragraphs': 'first'}.get(key, key)
    return sorted({n for _, n, _ in res['rows'][row][key]['all']})


def write(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def checks(path, want, res, other=None):
    """A failing case lists the lines on which this reading and the other one differ."""
    rows = []
    for row, item, v, g, ok in judge(want, recounted(res)):
        cases = []
        if not ok:
            mine = set(edge_lines(res, row, item))
            cases = sorted(mine ^ set(edge_lines(other, row, item))) if other else []
            cases = cases or sorted(mine)
        rows.append((row, item, v, g, 'yes' if ok else 'no', ' '.join(f'{SRC}:{n}' for n in cases)))
    write(path, ['row', 'item', 'reported', 'recounted', 'match', 'failing_cases'], rows)
    return sum(r[4] == 'no' for r in rows), len(rows)


def control(want, res):
    """The comparison must fail on exactly the values that were changed."""
    bad = dict(want)
    changed = [('B B', 'paragraphs'), ('A P', 'last word'), ('B S', 'ofirst share'), ('A H', 'end call')]
    for k, v in zip(changed, ['88', 'dain', '7', 'refuted']):
        assert bad[k] != v
        bad[k] = v
    return {(r, i) for r, i, _, _, ok in judge(bad, recounted(res)) if not ok} == set(changed)


def main():
    R.low_priority()
    args = sys.argv[1:]
    dl, report, outdir = args
    os.makedirs(outdir, exist_ok=True)
    want = reported(Path(report).read_text(encoding='utf-8'))
    judged = R.run(dl, dict(R.DEFAULTS))
    blind = R.run(dl, dict(R.DEFAULTS, **R.BLIND))

    fails, total = checks(os.path.join(outdir, 'checks.csv'), want, judged)
    print(f'judged reading: {total - fails} of {total} match')
    fails, total = checks(os.path.join(outdir, 'blind_checks.csv'), want, blind, judged)
    print(f'blind reading: {total - fails} of {total} match')
    print('negative control:', 'pass' if control(want, judged) else 'FAIL')

    calls = [k for k in want if k[1].endswith('call')]
    rows = []
    for k, v in FLIPS:
        got = recounted(R.run(dl, dict(R.DEFAULTS, **{k: v})))
        diff = [f'{r} {i} {w}->{got.get((r, i), "missing")}' for (r, i), w in want.items() if got.get((r, i)) != w]
        moved = sum(got.get(c) != want[c] for c in calls)
        rows.append((k, R.DEFAULTS[k], v, len(diff), moved, '; '.join(diff)))
    write(os.path.join(outdir, 'unstated.csv'),
          ['step', 'judged', 'flipped', 'values_failing', 'calls_changed', 'which'], rows)
    for r in rows:
        print(f'{r[0]}={r[2]}: {r[3]} values, {r[4]} calls')

    halves, ties = [], []
    for row, r in judged['rows'].items():
        for key in EDGES:
            d = r[key]
            for label, c in (('share', d['count']), ('top 3', d['top3_count'])):
                if label == 'top 3' and key not in ('first', 'last'):
                    continue
                if (200 * c) % d['den'] == 0 and (100 * c) % d['den']:
                    halves.append(f'{row} {key} {label}')
                assert f"{c / d['den']:.0%}" == f"{R.percent(c, d['den'])}%", (row, key, label)
            if len(d['ties']) > 1:
                ties.append(f"{row} {key}: {' '.join(d['ties'])}")
    print('exact half percents:', halves or 'none')
    print('tied top words:', ties or 'none')


if __name__ == '__main__':
    main()
