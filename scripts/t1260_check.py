"""Compare every number in F610, and T528's printed outputs, with the recount."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/t1260'
OLD = ROOT / 'results/t528'
N = 200


def line_of(rel, needle):
    for i, text in enumerate((ROOT / rel).read_text().splitlines(), 1):
        if needle in text:
            return f'{rel}:{i}'
    raise LookupError(f'{needle} not in {rel}')


def main():
    mine = json.loads((OUT / 'reviewed.json').read_text())
    score = json.loads((OLD / 'score.json').read_text())
    control = json.loads((OLD / 'control.json').read_text())
    with open(ROOT / 'findings.csv', newline='') as f:
        finding = next(r for r in csv.DictReader(f) if r['id'] == 'F610')
    text = ' '.join(finding.values())
    for literal in ('+.00094', '.012', '0.8% of o', 'p .739', 'z -0.64', 'a 20/20', 'o 5/20',
                    'e-run 9/20', 'line-final 1/20', 'about 15%', 'over 20%', 'false alarms 0/20'):
        assert literal in text, literal
    f610 = line_of('findings.csv', 'F610,')
    rows = []

    def add(name, old, new, tol, ok, source):
        rows.append((name, old, new, tol, 'yes' if ok else 'NO', source))

    def exact(name, old, new, source):
        add(name, old, new, 'exact', old == new, source)

    def near(name, old, new, tol, source):
        add(name, f'{old:g}', f'{new:.6g}', f'{tol:.3g}', abs(old - new) <= tol, source)

    plan = 'results/t528/plan.md'
    hq = mine['hand_quire']
    exact('herbal B pages', 32, mine['pages'], line_of(plan, '32 herbal B pages'))
    exact('paragraph lines', 377, mine['lines'], line_of(plan, '377 lines'))
    for hand, total in (('2', 20), ('3', 6), ('5', 6)):
        exact(f'hand {hand} pages', total,
              sum(v for k, v in hq.items() if k.startswith(hand)), line_of(plan, 'hand 2: 20 in'))
    exact('hand and quire pages', '2 D 4;2 E 8;2 F 4;2 G 4;3 Q 6;5 F 4;5 H 2',
          ';'.join(f'{k} {v}' for k, v in hq.items()), line_of(plan, 'hand 2: 20 in'))

    primary = {h: line_of('results/t528/score.log', f'PRIMARY {h} ') for h in score['primary']}
    s = mine['score']
    near('F610 a gap (hand 2 minus 3+5)', 0.00094, s['a']['gap'][0], 0.000005, f610)
    effect = line_of('results/t528/score.log', 'EXPL effect size')
    by_hand = score['exploratory']['means_by_hand']
    for h in ('o', 'a', 'erun'):
        near(f'{h} gap', score['exploratory']['effect'][h]['hand2_minus_3and5'],
             s[h]['gap'][0], 1e-12, effect)
        near(f'{h} mean page value hand 2', by_hand['2'][h][0], s[h]['mean_hand2'][0], 1e-12,
             'results/t528/score.json')
        near(f'{h} mean page value hands 3+5', (by_hand['3'][h][0] + by_hand['5'][h][0]) / 2,
             s[h]['mean_hand35'][0], 1e-12, 'results/t528/score.json')
    for h, old in score['primary'].items():
        near(f'{h} observed t^2', old['obs'], s[h]['stat'], 1e-9, primary[h])
    exact('final classes', ' '.join(score['classes']), ' '.join(mine['classes']),
          line_of('results/t528/score.log', 'final classes'))

    for h, old in score['primary'].items():
        p = s[h]['p']
        tol = 3 * math.sqrt(p * (1 - p) / 100_000) + 0.000005
        near(f'{h} p', old['p'], p, tol, primary[h])
        near(f'{h} z', old['z'], s[h]['z'], 3 * s[h]['z_se'] + 0.000005, primary[h])
    p, z = s['a']['p'], s['a']['z']
    near('F610 a p', 0.739, p, 3 * math.sqrt(p * (1 - p) / 100_000) + 0.0005, f610)
    near('F610 a z', -0.64, z, 3 * s['a']['z_se'] + 0.005, f610)

    cell = mine['control']['a 0.10']
    shift, sd = cell['shift_mean'], cell['shift_sd']
    se = sd * math.sqrt(1 / 20 + 1 / N)
    near('F610 planted a gap at 10%', 0.012, shift, 3 * se + 0.0005, f610)
    share = 100 * 0.10 * s['a']['gap'][0] / shift
    near('F610 gap as percent of o', 0.8, share, 3 * share * se / shift + 0.05, f610)
    for h, kind in (('o', 'oa'), ('a', 'oa'), ('erun', 'erun')):
        near(f"{h} planted shift, T528's own draws",
             control['page_value_shift_at_10'][kind][h][0],
             mine['reviewed_seed_shifts'][h], 1e-12, effect)

    def rate(habit, f):
        c = mine['control'][f'{habit} {f:.2f}']
        return (c['hits'] + 0.5) / (c['draws'] + 1)

    def count_tol(p):
        return 3 * math.sqrt(20 * p * (1 - p) * (1 + 20 / N))

    for key, block in control['rows'].items():
        family, f = block['planting'], block['f']
        habits = ('o', 'a') if family == 'oa' else (family,)
        for h in habits:
            p = rate(h, f)
            near(f'{h} detections of 20 at f={f:.2f}', block['habits'][h]['p01'], 20 * p,
                 count_tol(p), line_of('results/t528/control.log', f'control plant {family} f={f:.2f}'))

    for f, lower in ((0.10, True), (0.15, False)):
        p = rate('erun', f)
        new, tol = 20 * p, count_tol(p)
        ok = new - tol < 18 if lower else new + tol >= 18
        add(f'F610 e-run needs about 15% (f={f:.2f})', '<18' if lower else '>=18', f'{new:.3g}',
            f'{tol:.3g}', ok, f610)
    p = rate('final', 0.20)
    add('F610 line-final over 20% (f=0.20)', '<18', f'{20 * p:.3g}', f'{count_tol(p):.3g}',
        20 * p - count_tol(p) < 18, f610)
    passed = [h for h in ('o', 'a', 'erun', 'final')
              if 20 * rate(h, 0.10) >= 18 and 20 * rate(h, 0.0) <= 1]
    exact('habits passing their control', ' '.join(control['controlled']), ' '.join(passed),
          line_of('results/t528/control.log', 'CONTROL a:'))
    verdict = 'refuted' if passed and all(s[h]['p'] > 0.2 for h in passed) else 'other'
    exact('F610 verdict under its decision rule', finding['verdict'], verdict, f610)

    with open(OUT / 'checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(('name', 'T528', 'recount', 'tolerance', 'pass', 'source'))
        w.writerows(rows)
    bad = [r for r in rows if r[4] != 'yes']
    print(len(rows), 'checks,', len(bad), 'failed')
    for r in bad:
        print('FAILED', r)

    base = mine['score']
    steps = [
        ('words', 'scripts/t130_133.py', 'w = [vx.glyphs(x)',
         'only words made of a-z are kept', 'kept words with ? and dropped apostrophes'),
        ('tilde', 'scripts/t130_133.py', 't = re.sub(r"\\{',
         '<~> is deleted and joins its two words', '<~> breaks the word'),
        ('compound', 'scripts/song_check.py', 'TOK = re.compile',
         'ch sh cth ckh cph cfh are one glyph each', 'one EVA letter is one glyph'),
        ('oa', 'scripts/t520_line_hands.py', 'c = a[(int(st), wp',
         'o and a context: paragraph start, word place, glyph place, both neighbors',
         'previous glyph only'),
        ('erun', 'scripts/t520_line_hands.py', 'c = a[(g[i - 1], g[j + 1])]',
         'e-run context: both neighbors', 'previous glyph only'),
        ('final', 'scripts/t520_line_hands.py', 'word = w[-1]; c = a[',
         'line-final context: paragraph end and second-last glyph', 'no context'),
        ('minn', 'scripts/t520_line_hands.py', 'NPERM, NCTRL, ALPHA, MINN',
         'back off to a wider context below 20 positions on other pages',
         'back off only when the context is unseen'),
        ('shift', 'scripts/t528_hands_10pct.py', 'return {q: (X[m].mean(0)',
         'planted gap is planted pages minus others on planted values',
         'planted minus unplanted gap'),
    ]
    with open(OUT / 'unstated.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(('step', 'source', 'reviewed_code', 'blind_choice', 'effect_of_blind_choice'))
        for name, rel, needle, theirs, ours in steps:
            v = mine['variants'][name]
            parts = []
            if 'score' in v:
                for h in ('o', 'a', 'erun', 'final'):
                    new = v['score'][h]
                    if (new['gap'], new['stat']) != (base[h]['gap'], base[h]['stat']):
                        what = (f"gap {base[h]['gap'][0]:+.5f}->{new['gap'][0]:+.5f}"
                                if h != 'final' else
                                f"t^2 {base[h]['stat']:.3f}->{new['stat']:.3f}")
                        parts.append(f"{h} {what} p {base[h]['p']:.3f}->{new['p']:.3f}")
            else:
                for h in ('o', 'a', 'erun'):
                    key = f'{h} 0.10'
                    parts.append(f"{h} planted gap {mine['control'][key]['shift_mean']:+.5f}->"
                                 f"{v['control'][key]['shift_mean']:+.5f}")
            for h in ('o', 'a', 'erun', 'final'):
                key = f'{h} 0.10'
                old, new = mine['control'][key]['hits'], v['control'][key]['hits']
                if old != new:
                    parts.append(f'{h} detections {old}->{new} of {N}')
            w.writerow((name, line_of(rel, needle), theirs, ours, '; '.join(parts) or 'none'))
        for name, rel, needle, theirs in (
                ('lines', 'scripts/t130_133.py', 'm = re.match(r"<(f', 'P loci only'),
                ('classes', 'scripts/t528_hands_10pct.py', 'classes = sorted(',
                 'no "other" final class; classes fixed before planting'),
                ('z', 'scripts/t520_line_hands.py', 'def zs(obs, null)',
                 'z is (observed - null mean) / null sd'),
                ('rate', 'scripts/t520_line_hands.py', 'res[p] = r / max(n, 1)',
                 'o and a are counted over every glyph position')):
            w.writerow((name, line_of(rel, needle), theirs, 'same', 'none'))


main()
