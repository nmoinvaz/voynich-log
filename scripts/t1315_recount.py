"""Recount of words split across line breaks: line-end + next line-start as one mid-line word."""
import collections, csv, math, os, random, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DL = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
DRAWS, SEED = 1000, 1315


# First-pass readings; REVIEWED holds the conventions of the reviewed code for the same steps.
BLIND = dict(illegible='skip-break', empty='keep', at_starts=False, pool='counted', units='letters',
             vocab='section', sd='sample', pagename=r'f\w+')
REVIEWED = dict(illegible='drop-word', empty='drop', at_starts=True, pool='all-nonstart', units='glyphs',
                vocab='section', sd='population', pagename=r'f\d+[rv]\d?')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def words(text, conv):
    text = text.replace('<->', conv.get('gap', '.'))
    text = re.sub(r'<[^>]*>', '', text)
    if conv.get('alternative') == 'second':
        text = re.sub(r'\[[^:\]]*:([^:\]]*)[^\]]*\]', r'\1', text)
    text = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', text)
    text = re.sub(r'@\d+;', '@', text).replace('{', '').replace('}', '')
    if not conv.get('comma', True):
        text = text.replace(',', '')
    out = [w for w in re.split(r'[.,\s]+', text) if w]
    if conv['illegible'] == 'drop-word':
        out = [w for w in out if re.fullmatch('[a-z]+', w)]
    if conv['units'] == 'glyphs':
        return [tuple(GLYPH.findall(w)) if re.fullmatch('[a-z]+', w) else (w,) for w in out]
    return [(w,) if '?' in w or '@' in w else tuple(w) for w in out]


def pages(name, conv):
    """page -> (section, [(words, starts_paragraph, ends_paragraph)])"""
    out = {}
    with open(f'{DL}/{name}.txt', encoding='latin-1') as f:
        for line in f:
            head = re.match(rf"<({conv['pagename']})>\s+<!(.*)>", line)
            if head:
                sec = re.search(r'\$L=(\w)', head[2])
                out[head[1]] = (sec[1] if sec else None, [])
                continue
            m = re.match(rf"<({conv['pagename']})\.\w+,(.)P\w?>\s*(.*)", line)
            if m:
                w = words(m[3], conv)
                if w or conv['empty'] == 'keep':
                    start = '<%>' in m[3] or (conv['at_starts'] and m[2] == '@')
                    out[m[1]][1].append((w, start, '<$>' in m[3]))
    return out


def legible(w):
    return not any('?' in u or '@' in u for u in w)


def score(data, secs, conv):
    mid = collections.Counter()
    vocab_secs = secs if conv['vocab'] == 'section' else {'A', 'B'}
    breaks, pools = [], []
    for page, (sec, lines) in data.items():
        if sec in vocab_secs:
            for w, _, _ in lines:
                mid.update(w[1:-1])
    vocab = {w for w, n in mid.items() if n >= 2}
    for page, (sec, lines) in data.items():
        if sec not in secs:
            continue
        here = []
        for i, (a, b) in enumerate(zip(lines, lines[1:])):
            if a[2] or b[1] or not a[0] or not b[0]:
                continue
            x, y = a[0][-1], b[0][0]
            if conv['illegible'] == 'skip-break' and not (legible(x) and legible(y)):
                continue
            here.append((i + 1, x, y))
        if conv['pool'] == 'counted':
            firsts = [(j, y) for j, _, y in here]
        else:
            firsts = [(j, w[0]) for j, (w, start, _) in enumerate(lines) if w and not start]
        for j, x, y in here:
            others = [f for k, f in firsts if k != j or conv['pool'] == 'all-with-true'] or [y]
            breaks.append((x, y))
            pools.append([x + f in vocab for f in others])
    n = len(breaks)
    joined = sum(x + y in vocab for x, y in breaks)
    rng = random.Random(SEED)
    draws = [sum(p[int(rng.random() * len(p))] for p in pools) / n for _ in range(DRAWS)]
    null = statistics.fmean(draws)
    sd = (statistics.pstdev if conv['sd'] == 'population' else statistics.stdev)(draws)
    return dict(breaks=n, count=joined, joined=joined / n, null=null, sd=sd,
                excess=joined / n - null, z=(joined / n - null) / sd,
                exact_null=sum(sum(p) / len(p) for p in pools) / n)


def rows(conv):
    for tr, name in (('ZL', 'ZL3b-n'), ('IT', 'IT2a-n')):
        data = pages(name, conv)
        for label, secs in (('A+B', 'AB'), ('A', 'A'), ('B', 'B')):
            yield f'{tr} {label}', score(data, set(secs), conv)


def table(conv):
    print('row     breaks count joined null   sd      excess  z     exact_null')
    out = dict(rows(conv))
    for label, r in out.items():
        print(f"{label:7} {r['breaks']:6} {r['count']:5} {r['joined']:.4f} {r['null']:.4f} "
              f"{r['sd']:.5f} {r['excess']:+.4f} {r['z']:+.2f} {r['exact_null']:.5f}")
    return out


def reported():
    """T404's manuscript rows: label -> (file line, values)."""
    out = {}
    with open(ROOT / 'results/t404/t404.md', encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cells[0].startswith('Voynich '):
                out[cells[0][8:]] = (n, dict(zip(('breaks', 'joined', 'null', 'excess', 'z'), map(float, cells[1:]))))
    return out


def tolerance(key, r):
    if key == 'breaks' or key == 'joined':
        return 0
    if key == 'z':
        return 3 * math.sqrt((1 + r['z'] ** 2 / 2) / DRAWS) + 0.05
    return 3 * r['sd'] / math.sqrt(DRAWS) + 0.00005


def checks(res):
    out = []

    def add(name, theirs, mine, key, r, where, deciding='yes'):
        tol = tolerance(key, r)
        shown = round(mine, 4) if key == 'joined' else mine
        ok = abs(theirs - shown) <= tol + 1e-12
        # exploratory: the same test without the half printed digit
        strict = '' if not tol else ('yes' if abs(theirs - mine) <= tol - (0.05 if key == 'z' else 0.00005) else 'no')
        out.append([name, f'{theirs:g}', f'{mine:.6g}', f'{tol:.6g}', deciding, 'pass' if ok else 'fail', where, strict])

    for label, (n, vals) in reported().items():
        for key, v in vals.items():
            add(f'{label} {key}', v, res[label][key], key, res[label], f'results/t404/t404.md:{n}')
    with open(ROOT / 'findings.csv', encoding='utf-8') as f:
        where = next(f'findings.csv:{n}' for n, line in enumerate(f, 1) if line.startswith('F428,'))
    for name, v, label, key in (('F428 ZL z', -0.1, 'ZL A+B', 'z'), ('F428 IT z', -0.4, 'IT A+B', 'z'),
                                ('F428 ZL joined', .0079, 'ZL A+B', 'joined'), ('F428 ZL null', .0081, 'ZL A+B', 'null'),
                                ('F428 IT joined', .0058, 'IT A+B', 'joined'), ('F428 IT null', .0063, 'IT A+B', 'null')):
        add(name, v, res[label][key], key, res[label], where)
    ab = [(k, r) for k, r in res.items() if not k.endswith('A+B')]
    for name, v, pick in (('F428 A and B z, highest', -0.3, max), ('F428 A and B z, lowest', -1.5, min)):
        label, r = pick(ab, key=lambda kr: kr[1]['z'])
        add(name, v, r['z'], 'z', r, where)
    none = all(res[k]['z'] < 2 for k in ('ZL A+B', 'IT A+B'))
    out.append(['verdict: no split words (z < 2 in ZL and IT2a)', 'yes', 'yes' if none else 'no', '0', 'yes',
                'pass' if none else 'fail', 'results/t404/t404.md:16', ''])
    for name in ('Latin plain row', 'Latin 10% split row'):
        line = 7 if 'plain' in name else 8
        out.append([name, '', '', '', 'no', 'not run (out of scope)', f'results/t404/t404.md:{line}', ''])
    return out


def effects(res):
    """Each unstated step set back to the first-pass or another natural reading, one at a time."""
    steps = [
        ('1', 'Words with ?, @NNN; or an apostrophe', 'dropped from the line, so the next legible word becomes the line end', 'illegible', 'skip-break', 'word kept; break not counted'),
        ('2', 'Paragraph line with no legible word', 'removed, so the lines around it form a break', 'empty', 'keep', 'kept; no break across it'),
        ('3', 'What starts a paragraph', '<%> or an @ locus marker', 'at_starts', False, '<%> only'),
        ('4', 'Lines the null draws from', 'every non-paragraph-first line of the page but the true next one', 'pool', 'counted', 'only second lines of counted breaks'),
        ('5', 'Whether the true next line can be drawn', 'no, unless it is the only one', 'pool', 'all-with-true', 'yes'),
        ('6', 'Unit of a word', 'glyphs (cth ckh cph cfh ch sh single)', 'units', 'letters', 'EVA letters'),
        ('7', 'Pages the mid-line vocabulary comes from', "the row's own section", 'vocab', 'all', 'all A and B pages'),
        ('8', 'Standard deviation of the draws', 'population', 'sd', 'sample', 'sample'),
        ('9', 'Page names read', 'f<number><r|v>[digit] only', 'pagename', r'f\w+', 'any f page'),
        ('10', 'Comma (uncertain space)', 'separates words', 'comma', False, 'ignored'),
        ('11', 'Alternative readings [a:b]', 'first', 'alternative', 'second', 'second'),
        ('12', 'Drawing gap <->', 'separates words', 'gap', '', 'ignored'),
    ]
    out = [['step', 'unstated', 'reviewed code', 'other reading', 'largest change', 'rows with breaks changed', 'values failing']]
    for num, what, theirs, key, value, other in steps:
        alt = dict(rows(dict(REVIEWED, **{key: value})))
        change = '; '.join(f"{k} {max(abs(alt[r][k] - res[r][k]) for r in res):.{d}f}"
                           for k, d in (('breaks', 0), ('joined', 4), ('null', 4), ('z', 2)))
        moved = sum(alt[r]['breaks'] != res[r]['breaks'] for r in res)
        fails = sum(c[5] == 'fail' for c in checks(alt))
        out.append([num, what, theirs, other, change, moved, fails])
    return out


def write(name, rows_):
    with open(ROOT / 'results/t1315' / name, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerows(rows_)


if __name__ == '__main__':
    if sys.argv[1:] == ['blind']:
        table(BLIND)
        sys.exit()
    blind = [c for c in checks(dict(rows(BLIND))) if c[4] == 'yes']
    print(f"first-pass readings: {sum(c[5] == 'fail' for c in blind)} of {len(blind)} deciding checks fail:",
          '; '.join(c[0] for c in blind if c[5] == 'fail'))
    res = table(REVIEWED)
    done = checks(res)
    write('checks.csv', [['name', 't404', 'recount', 'tolerance', 'deciding', 'pass', 'where',
                          'exploratory_within_3se_without_rounding']] + done)
    write('unstated.csv', effects(res))
    failed = [c for c in done if c[5] == 'fail']
    decided = [c for c in done if c[4] == 'yes']
    print(f'deciding checks: {len(decided) - len(failed)}/{len(decided)} pass')
    for c in failed:
        print('FAIL', *c)
    print('exploratory, fail without the rounding allowance:', '; '.join(c[0] for c in done if c[7] == 'no') or 'none')
    ab = res['ZL A+B']
    print(f"exploratory, ZL A+B z with the exact null mean: {(ab['joined'] - ab['exact_null']) / ab['sd']:+.3f}")
