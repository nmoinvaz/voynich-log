"""After the recount: run T365's own code and compare it with the recount word by word.

usage (Python 3.12+, which T365's import chain needs): t1361_reviewed.py DLDIR REPORT OUTDIR RESEARCH
"""
import contextlib
import io
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1361_compare as C  # noqa: E402
import t1361_recount as R  # noqa: E402


def lists(units):
    return {
        'first': [''.join(next(w for l in u['lines'] for w in l)) for u in units],
        'last': [''.join([w for l in u['lines'] for w in l][-1]) for u in units],
        'ofirst': [''.join(l[0]) for u in units for l in u['lines'][1:] if l],
        'olast': [''.join(l[-1]) for u in units for l in u['lines'][:-1] if l],
        'lines per paragraph': [len(u['lines']) for u in units],
    }


def main():
    R.low_priority()
    dl, report, outdir, research = sys.argv[1:]
    import t362_square as Q
    res = R.run(dl, dict(R.DEFAULTS))
    rows = []
    for row, r in res['rows'].items():
        layout, sec = row.split()
        units = [u for u in Q.layout_units(Path(research), layout) if u['sec'] == sec and any(u['lines'])]
        for key, theirs in lists(units).items():
            if key == 'lines per paragraph':
                mine = [len(p) for p in r['para_lines']]
            else:
                mine = [w for w, _, _ in r[key]['all']]
            rows.append((row, key, len(theirs), len(mine), 'yes' if theirs == mine else 'no'))
    C.write(os.path.join(outdir, 'against_reviewed.csv'),
            ['row', 'list', 'reviewed_n', 'recount_n', 'identical'], rows)
    print(f"T365's loader: {sum(x[4] == 'yes' for x in rows)} of {len(rows)} lists identical")

    out, argv = io.StringIO(), sys.argv
    sys.argv = ['t365', research, dl + '/bible', outdir, dl]
    with contextlib.redirect_stdout(out):
        runpy.run_path(str(HERE / 't365_paragraph_formulas.py'), run_name='__main__')
    sys.argv = argv
    same = out.getvalue().split() == Path(report).read_text(encoding='utf-8').split()
    print("T365's script reprints its report:", 'yes' if same else 'no')


if __name__ == '__main__':
    main()
