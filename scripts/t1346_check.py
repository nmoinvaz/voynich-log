"""Compare every number in F760 and T668's report with the recount; size each unstated step."""
import csv, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
sys.dont_write_bytecode = True
import t1346_count as C

OUT = os.path.join(ROOT, 'results/t1346')
REPORT, PLAN = 'results/t668/t668.md', 'results/t668/plan.md'
COUNTS = json.load(open(os.path.join(OUT, 'counts.json')))
MAIN = ('ZL3b', 'IT2a')
rows = []


def add(name, target, got, tol, deciding, ok, source):
    rows.append([name, target, got, tol, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL', source])


def exact(name, target, got, deciding, source):
    add(name, target, got, 'exact', deciding, str(target) == str(got), source)


def decimal(name, text, got, deciding, source, extra=0.0):
    half = .5 * 10 ** -len(text.split('.')[1]) if '.' in text else .5
    tol = extra + half
    add(name, text, f'{got:.6f}', f'{tol:.6g}', deciding, abs(float(text) - got) <= tol + 1e-12, source)


def pvalue(name, text, got, deciding, source):
    t = float(text)
    se = lambda p: math.sqrt(p * (1 - p) / C.DRAWS)
    decimal(name, text, got, deciding, source, 4 * math.hypot(se(t), se(got)))


def hand_key(h):
    return {'A minus 1': 'A-1', 'A minus hand 1': 'A-1'}.get(h, h)


def gate_cell(tag, h, x, field, text, source):
    sd = x.get('null_sd', 0)
    name = f'{tag} hand {h} gate {field}'
    if field in ('planted', 'completed'):
        exact(name, int(text), x[field], False, source)
    elif field == 'cut':
        se = sd * math.sqrt(.01 * .99 / C.DRAWS) / .02665
        decimal(name, text, x['cut'], False, source, 4 * math.sqrt(2) * se)
    elif field in ('detected', 'false'):
        rate = .01 if field == 'false' else int(text) / 20
        se = math.sqrt(20 * rate * (1 - rate))
        decimal(name, text, x[field], False, source, 4 * math.sqrt(2) * se)
    elif field == 'null mean':
        decimal(name, text, x['null_mean'], False, source, 4 * math.sqrt(2) * sd / math.sqrt(C.DRAWS))
    elif field == 'null sd':
        decimal(name, text, x['null_sd'], False, source, 4 * sd / math.sqrt(C.DRAWS))
    else:
        exact(name, text, 'testable' if x.get('detected', 0) >= 16 else 'untestable', False, source)


def report():
    tag = section = head = None
    for n, line in enumerate(open(os.path.join(ROOT, REPORT), encoding='utf-8'), 1):
        src = f'{REPORT}:{n}'
        m = re.match(r'##+ (ZL3b_davis|ZL3b|IT2a): (pairs per hand|observed|O/E)', line)
        if m:
            tag, section, head = m.group(1), m.group(2), None
            if section == 'observed':
                verdict = re.search(r'\*\*(.+)\*\*', line).group(1)
                exact(f'{tag} call', verdict, call(tag), tag in MAIN, src)
            continue
        m = re.match(r'Planted ratio ([\d.]+) \(T658\'s pooled ZL count of (\d+)', line)
        if m:
            z = COUNTS['ZL3b']
            decimal(f'{tag} planted ratio', m.group(1), sum(z['pooled'].values()) / z['pooled_E'], False, src)
            exact(f'{tag} pooled ZL count', int(m.group(2)), sum(z['pooled'].values()), False, src)
            continue
        if line.startswith('ZL3b verdict'):
            exact('headline ZL3b call', 'shared', call('ZL3b'), True, src)
        if not line.startswith('|') or line.startswith('|---'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells[0] == 'Hand':
            head = cells
            continue
        h = hand_key(cells[0])
        x = COUNTS[tag]['hands'][h]
        dec = tag in MAIN and h in '123' and len(h) == 1
        base = f'{tag} hand {h}'
        for col, text in zip(head[1:], cells[1:]):
            if section == 'O/E':
                o, e = x['per_pair'][col]
                got_o, rest = text.split('/')
                exact(f'{base} {col} O', int(got_o), o, dec, src)
                if '=' in rest:
                    te, tr = [s.strip() for s in rest.split('=')]
                    decimal(f'{base} {col} E', te, e, dec, src)
                    decimal(f'{base} {col} O/E', tr, o / e, dec, src)
                else:
                    decimal(f'{base} {col} E', rest, e, dec, src)
            elif text == '—':
                continue
            elif section == 'observed':
                if col == 'Testable':
                    exact(f'{base} testable', text, 'yes' if x.get('detected', 0) >= 16 else 'no', False, src)
                elif col == 'Total O':
                    exact(f'{base} O', int(text), x['O'], dec, src)
                elif col == 'Total E':
                    decimal(f'{base} E', text, x['E'], dec, src)
                elif col == 'O/E':
                    decimal(f'{base} O/E', text, x['O'] / x['E'], dec, src)
                else:
                    pvalue(f'{base} p', text, x['p'], dec, src)
            else:
                field = {'Paragraphs': 'paragraphs', 'Lines': 'lines', 'Adjacent-pairs': 'pairs'}.get(col)
                if field:
                    exact(f'{base} {field}', int(text), x[field], dec, src)
                elif col == 'Exact-E':
                    decimal(f'{base} E (gate table)', text, x['E'], dec, src)
                else:
                    gate_cell(tag, h, x, col.lower(), text, src)


def call(tag):
    hands = COUNTS[tag]['hands']
    return 'shared' if all(hands[h]['p'] < .01 for h in '123') else 'not shared'


def plan_and_notes():
    for n, line in enumerate(open(os.path.join(ROOT, PLAN), encoding='utf-8'), 1):
        src = f'{PLAN}:{n}'
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if re.match(r'\| (ZL3b|IT2a)', line) and len(cells) == 10:
            cells[0] = cells[0].replace('ZL3b Davis', 'ZL3b_davis')
            h, x = hand_key(cells[1]), COUNTS[cells[0]]['hands'][hand_key(cells[1])]
            for field, text in (('null mean', cells[2]), ('null sd', cells[3])):
                gate_cell(cells[0], h, x, field, text, src)
        if 'pooled ZL pair counts must equal' in line:
            target = [int(v) for v in re.search(r'\(([\d, ]+)\)', line).group(1).split(',')]
            for pair, t in zip(C.NAMES, target):
                exact(f'ZL3b pooled {pair}', t, COUNTS['ZL3b']['pooled'][pair], False, src)
    for tag, text in (('ZL3b', ('7', '80')), ('IT2a', ('9', '80'))):
        x = COUNTS[tag]['hands']['A-1']
        exact(f'{tag} note A-1 paragraphs', int(text[0]), x['paragraphs'], False, REPORT + ' notes')
        exact(f'{tag} note A-1 lines', int(text[1]), x['lines'], False, REPORT + ' notes')
    davis = COUNTS['ZL3b_davis']
    exact('note hand 5 lines', 94, COUNTS['ZL3b']['hands']['5']['lines'], False, REPORT + ' notes')
    exact('note hand 4 lines', 22, davis['hands']['4']['lines'], False, REPORT + ' notes')
    exact('note Davis hand 4 pages', "['f85r2']", str(davis['hand4_pages']), False, REPORT + ' notes')
    for tag in ('ZL3b', 'IT2a', 'ZL3b_davis'):
        for h in '123':
            x = COUNTS[tag]['hands'][h]
            add(f'{tag} hand {h} no null total reached O', 'max < O', f"{x['null_max']} < {x['O']}", 'strict',
                False, x['null_max'] < x['O'], REPORT + ' notes')


def finding():
    with open(os.path.join(ROOT, 'findings.csv'), encoding='utf-8') as fh:
        for n, line in enumerate(fh, 1):
            if line.startswith('F760,'):
                break
    src = f'findings.csv:{n}'
    z, i = COUNTS['ZL3b']['hands'], COUNTS['IT2a']['hands']
    for h, o, e, zr, ir in (('1', 281, '204.9', '1.37', '1.37'), ('2', 230, '154.1', '1.49', '1.51'),
                            ('3', 122, '102.8', '1.19', '1.20')):
        exact(f'F760 hand {h} O', o, z[h]['O'], True, src)
        decimal(f'F760 hand {h} E', e, z[h]['E'], True, src)
        decimal(f'F760 hand {h} ZL O/E', zr, z[h]['O'] / z[h]['E'], True, src)
        decimal(f'F760 hand {h} IT2a O/E', ir, i[h]['O'] / i[h]['E'], True, src)
        pvalue(f'F760 hand {h} ZL p', '.0001', z[h]['p'], True, src)
    for h, pair, text in (('3', 'y>o', '1.00'), ('3', 's>q', '0.99'), ('2', 'q>sh', '2.54')):
        o, e = z[h]['per_pair'][pair]
        decimal(f'F760 hand {h} {pair} O/E', text, o / e, True, src)
    exact('F760 call', 'shared', call('ZL3b'), True, src)
    pooled = COUNTS['ZL3b']
    decimal('F760 planted ratio', '1.37', sum(pooled['pooled'].values()) / pooled['pooled_E'], False, src)
    for h, found in (('1', 20), ('2', 20), ('3', 20), ('5', 0), ('A-1', 0)):
        exact(f'F760 hand {h} plants detected', found, z[h]['detected'], False, src)
    exact('F760 false calls in hands 1-3 (ZL)', 0, sum(z[h]['false'] for h in '123'), False, src)


STEPS = [
    ('any_sign', 'Which words give the opening: only words of plain a-z count, a line with none is dropped, '
     'and the opening is the first glyph of the first such word (blind: first sign of the line)'),
    ('no_language_filter', 'Only pages with $L=A or B are read, as in the loader (blind: every page with $H)'),
    ('end_marker', 'A paragraph starts at <%> or an @ locus or a new page; <$> is ignored (blind: <$> also ends one)'),
    ('no_at_start', 'An @ locus starts a paragraph even without <%> (variant: <%> and page only)'),
    ('all_page_names', 'Only page names of the form f<number><r|v> are read (variant: all pages, fRos included)'),
    ('start_kept_on_empty', 'A paragraph start on a dropped line is lost (variant: kept)'),
]


def unstated():
    base = {tag: COUNTS[tag]['hands'] for tag in MAIN}
    with open(os.path.join(OUT, 'unstated.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['step', 'convention', 'reading', 'hand', 'lines', 'paragraphs', 'O', 'E', 'O/E', 'p',
                    'reviewed_O', 'reviewed_E', 'call'])
        for key, text in STEPS:
            for tag in MAIN:
                paras = C.load(tag + '-n.txt', (key,))
                res = {h: C.hand_result([p for p in paras if p['hand'] == h], False) for h in '123'}
                verdict = 'shared' if all(r['p'] < .01 for r in res.values()) else 'not shared'
                for h, r in res.items():
                    w.writerow([key, text, tag, h, r['lines'], r['paragraphs'], r['O'], f"{r['E']:.2f}",
                                f"{r['O'] / r['E']:.3f}", f"{r['p']:.5f}", base[tag][h]['O'],
                                f"{base[tag][h]['E']:.2f}", verdict])


def rule(res):
    ok = [r for r in res.values() if r.get('detected', 0) >= 16]
    low = [r for r in ok if r['p'] < .01]
    if len(ok) < 2:
        return 'untestable'
    if len(low) == len(ok):
        return 'shared'
    if len(low) == 1 and all(r['p'] > .05 for r in ok if r is not low[0]):
        return "one hand's"
    return 'mixed'


def hand4():
    """Exploratory: the gate and call when the steps that hide hand 4 are undone."""
    combos = [(), ('no_language_filter',), ('no_language_filter', 'all_page_names'), C.ALL_BLIND]
    with open(os.path.join(OUT, 'hand4.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['steps_undone', 'reading', 'paragraphs', 'lines', 'O', 'E', 'p', 'planted', 'cut',
                    'detected', 'false', 'tail_at_planted_200000', 'call_with_all_gated_hands'])
        for on in combos:
            for tag in MAIN:
                paras = C.load(tag + '-n.txt', on)
                sel = {h: [p for p in paras if p['hand'] == h] for h in '12345'}
                res = {h: C.hand_result(v, True) for h, v in sel.items() if v}
                label = 'all' if on == C.ALL_BLIND else '+'.join(on) or 'none'
                if '4' not in res:
                    w.writerow([label, tag, 0, 0, '', '', '', '', '', '', '', '', rule(res)])
                    continue
                r = res['4']
                groups, rng = [p['lines'] for p in sel['4']], C.random.Random(4)
                tail = ''
                if 'planted' in r:
                    hits = sum(C.total(C.shuffled(groups, rng)) >= r['planted'] for _ in range(200000))
                    tail = f'{hits / 200000:.5f}'
                w.writerow([label, tag, r['paragraphs'], r['lines'], r['O'], f"{r['E']:.2f}", f"{r['p']:.5f}",
                            r.get('planted', ''), r.get('cut', ''), r.get('detected', ''), r.get('false', ''),
                            tail, rule(res)])


report()
plan_and_notes()
finding()
with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['name', 'T668', 'recount', 'tolerance', 'deciding', 'pass', 'source'])
    w.writerows(rows)
unstated()
hand4()
bad = [r for r in rows if r[5] == 'FAIL']
print(len(rows), 'checks,', sum(r[4] == 'yes' for r in rows), 'deciding,', len(bad), 'fail')
for r in bad:
    print(r)
