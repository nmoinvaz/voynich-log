"""T1528: effect of each step T692's plan leaves unstated, one reverted at a time on ZL3b.
Usage: python3 -B t1528_unstated.py DL CONV.json OUTDIR"""
import csv, json, math, sys
import t1528_conv as C
from t1528_recount import moments

dl, conv, outdir = sys.argv[1:]
R = json.load(open(conv))['ZL3b']
G = C.by_hand(C.load(dl, 'ZL3b-n.txt'), C.hands(dl))


def item6(L, gap=True, para=True, end=False, by_word=False, ds=(-2, 0, 2)):
    out = {d: {} for d in ds}
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or (para and (b[4] or a[5])) or (gap and (any(a[3]) or any(b[3]))):
            continue
        oa, na = C.offsets(a[2])
        ob, nb = C.offsets(b[2])
        for k in range(1, len(b[2])):
            if end and ob[k] >= na:
                continue
            fifth = min(4, 5 * k // len(b[2]) if by_word else 5 * ob[k] // max(nb, 1))
            for d in ds:
                c = C.cover(a[2], oa, ob[k]) + d
                if 0 <= c < len(a[2]):
                    low, up = out[d].setdefault((b[1], fifth, i % 2), ([], []))
                    low.append(b[2][k][0])
                    up.append(a[2][c][0])
    m = {d: moments(out[d]) for d in ds}
    oe = {d: v[0] / v[1] for d, v in m.items()}
    obs, mean, var, n = m[0]
    return f'n {n} peak {oe[0] - (oe[-2] + oe[2]) / 2:+.4f} z {(obs - mean) / math.sqrt(var):.2f}'


def all_groups(**kw):
    return '; '.join(f'{g}: {item6(G[g], **kw)}' for g in ('all', '1', '2', '3'))


adopted = all_groups()
rows = [('item 6 (exact moments): lines holding a drawing gap are left out of every pair', 't357_null_audit.py:40', all_groups(gap=False)),
        ('item 6 (exact moments): pairs stay inside one paragraph', 't357_null_audit.py:35', all_groups(para=False)),
        ('item 6 (exact moments): a lower word past the upper line end pairs with the last upper word', 't348_vertical_avoid.py:24', all_groups(end=True)),
        ('item 6 (exact moments): the null fifth is by glyph offset, not word index', 't357_null_audit.py:29', all_groups(by_word=True))]
with open(f'{outdir}/unstated.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['step', 'source', 'adopted', 'other reading'])
    for step, src, other in rows:
        w.writerow([step, 'scripts/' + src, adopted, other])
    hand = lambda g: R[g]['item10']['value']
    w.writerows([
        ['loader: paragraph loci on pages named f<number> with $L A or B; fRos and pages without $L are out', 'scripts/t328_gap_junction.py:20',
         'all 4023 lines; hand 3 1180 lines; hand 4 0 lines', 'keeping pages without $L gives hand 3 1186 lines'],
        ['loader: <~> is removed, not a word break; braces go and their letters stay (committed loader, same as when logged)', 'scripts/t328_gap_junction.py:29',
         'hand 2 10773 words', 'breaking at <~> gives hand 2 10779 words'],
        ['item 10: window start is below len - 150, so the last window is never drawn', 'scripts/t402_end_lock.py:36',
         f"hand 1 {hand('1'):.4f}", 'blind reading (len - 150 inclusive) gave the same to four places'],
        ['item 10: threshold is the unrounded pooled value .776788, not .777', 'scripts/t692_score.py:16',
         f"hand 5 {hand('5'):.4f} no; hand 1 {hand('1'):.4f} yes", 'no flag changes at .777'],
        ['gate: calibration plants use seeds 691500+i; 14 bisection steps keeping the closest share', 'scripts/t692_gate.py:52',
         'share and added peak as printed', 'blind reading (seeds 691000+i, 12 steps) gave the same pass/fail calls'],
        ['plant: partner is on a later line of the page; lines opening a paragraph are not planted', 'scripts/t549_glance_habits.py:216',
         'detections as printed', 'blind reading also passed no hand'],
        ['item 6: the run draws one far-line choice per line from the same Random(358) before the permutations', 'scripts/t357_null_audit.py:55',
         'z0 and peak identical to the printed digits', 'without the draw: pooled z 7.12, peak .0532, hand 1 peak .0269'],
        ['bootstrap: 500 page resamples for item 6, one Random(692) over the groups in order', 'scripts/t692_score.py:16',
         'bounds identical', 'blind reading used 1000 as plan.md states'],
    ])
