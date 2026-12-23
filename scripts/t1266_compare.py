"""T1266: compare the recount with T677's plan, report, tables, gate and F767.
Usage: t1266_compare.py REPO DL SRC LOG OUTDIR  (OUTDIR holds exact.json and draws.json)"""
import copy
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1266_recount as recount
import t1266_texts as texts

SEVEN = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]
PROBS = ('upper', 'lower', 'two', 'bh', 'orientation')
ALIKE = recount.ALIKE


# ---------- the reviewed files ----------

def tables_of(path):
    """(heading, header cells, [(line number, cells)]) for every markdown table."""
    out, heading, table = [], '', None
    for number, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        if line.startswith('#'):
            heading = line.lstrip('# ').strip()
        if not line.startswith('|'):
            table = None
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if table is None:
            table = []
            out.append((heading, cells, table))
        elif not set(line) <= set('|-: '):
            table.append((number, cells))
    return out


def reviewed(log):
    base = log / 'results/t677'
    out = dict(gate={}, classes={}, scores={}, excess={}, same={}, seven={}, pairs={})
    for name in ('report.md', 'gate.md'):
        for heading, head, rows in tables_of(base / name):
            where = lambda n: f'results/t677/{name}:{n}'
            key = lambda k: (name, k)
            if 'Found 16/20 or more' in head:
                for n, c in rows:
                    out['gate'][key(c[0])] = dict(at=where(n), paragraphs=int(c[2]), lines=int(c[3]),
                                                  eligible=int(c[4]), found=int(c[5]), gate=c[6],
                                                  quiet=int(c[7].split('/')[0]), calls=int(c[8]))
            elif head[1].startswith('Eleven named'):
                for n, c in rows:
                    out['classes'][key(c[0])] = dict(at=where(n), classes=c[1].split())
            elif 'Excess pairs' in head and 'Eligible' in head:
                for n, c in rows:
                    out['scores'][c[0]] = dict(at=where(n), values=c[2:6])
            elif head[1].startswith('Above→below'):
                for n, c in rows:
                    out['excess'][c[0]] = dict(at=where(n), text=c[1])
            elif head[1:] == ['A', 'B', 'Own lines']:
                for n, c in rows:
                    out['same'][c[0]] = dict(at=where(n), values=c[1:])
            elif head[1] == 'y→o':
                for n, c in rows:
                    out['seven'][c[0]] = dict(at=where(n), values=c[1:])
    for heading, head, rows in tables_of(base / 'tables.md'):
        for n, c in rows:
            out['pairs'].setdefault(heading, {})[c[0], c[1]] = dict(at=f'results/t677/tables.md:{n}', cells=c)
    return out


# ---------- comparisons ----------

def near(a, b):
    return abs(a - b) <= 1e-6 * max(abs(a), abs(b))


def pair_fails(mine, cells):
    """Names of the columns of one tables.md row that differ from the recount."""
    bad = []
    if int(cells[2]) != mine['observed']:
        bad.append('observed')
    if cells[3] != mine['expected']:
        bad.append('expected')
    if cells[4] != mine['ratio']:
        bad.append('ratio')
    for key, cell in zip(PROBS, (cells[5], cells[6], cells[7], cells[8], cells[10])):
        if not near(float(cell), mine[key]):
            bad.append(key)
    if (cells[9] == 'yes') != mine['pass']:
        bad.append('pass')
    if cells[11] != mine['displaced']:
        bad.append('displaced-by')
    return bad


def compare(theirs, exact, draws):
    """checks.csv rows: check, case, recount, reviewed, deciding, verdict, where."""
    out = []

    def check(name, case, mine, other, ok, where='', deciding=True):
        out.append(dict(check=name, case=case, recount=mine, reviewed=other,
                        deciding='yes' if deciding else 'no', verdict='ok' if ok else 'FAIL', where=where))

    rows = {r['name']: r for r in exact['rows']}
    drawn = {r['name']: r for r in draws['rows']}
    passed = {n for n, d in drawn.items() if d['found_centre'] >= 16}

    for (source, name), g in theirs['gate'].items():
        r, d = rows[name], drawn[name]
        case = f'{source} {name}'
        for key in ('paragraphs', 'lines', 'eligible'):
            check(key, case, r[key], g[key], r[key] == g[key], g['at'])
        mine = 'pass' if name in passed else 'set aside'
        check('gate', case, mine, g['gate'], mine == g['gate'], g['at'])
        for check_name, centre, sd, value in (
                ('found 16/20', d['found_centre'], d['found_sd'], g['found']),
                ('shuffles with no call', d['clean_centre'], d['clean_sd'], g['quiet']),
                ('calls in 20 shuffles', d['calls_centre'], d['calls_sd'], g['calls'])):
            ok = abs(value - centre) <= 3 * sd if sd else value == centre
            z = f'{(value - centre) / sd:+.2f} SD' if sd else 'SD 0'
            check(check_name, case, f'{centre:.2f} +- {sd:.2f} ({z})', value, ok, g['at'])

    for (source, name), c in theirs['classes'].items():
        r = rows[name]
        check('classes', f'{source} {name}', ' '.join(r['classes']), ' '.join(c['classes']),
              r['classes'] == c['classes'], c['at'])

    for name, s in theirs['scores'].items():
        r = rows[name]
        if 'set aside' in s['values']:
            check('not scored', name, 'set aside' if name not in passed else 'pass', 'set aside',
                  name not in passed, s['at'])
            continue
        for key, value in zip(('eligible', 'excess', 'short', 'displaced'), s['values']):
            check(f'scores {key}', name, r[key], int(value), r[key] == int(value), s['at'])

    for name, r in rows.items():
        table = theirs['pairs'].get(name)
        scored = name.startswith('Voynich') or name in passed
        if not scored:
            continue
        if table is None:
            check('tables.md rows', name, len(r['pairs']), 'no section', False, 'results/t677/tables.md')
            continue
        mine = {(p['above'], p['below']): p for p in r['pairs']}
        check('tables.md pair set', name, len(mine), len(table), set(mine) == set(table),
              ' '.join(table[k]['at'] for k in sorted(set(table) - set(mine))))
        bad = []
        for k in set(mine) & set(table):
            columns = pair_fails(mine[k], table[k]['cells'])
            if columns:
                bad.append((int(table[k]['at'].rsplit(':', 1)[1]), f"{table[k]['at']}({'/'.join(columns)})"))
        check('tables.md values', name, f'{11 * len(set(mine) & set(table))} values',
              f'{len(bad)} rows differ', not bad, ' '.join(w for _, w in sorted(bad)))

    for name, s in theirs['same'].items():
        mine = exact['same_opening'][name]
        values = ([f"{mine['A']:.3f}", f"{mine['B']:.3f}", '—'] if 'A' in mine
                  else ['—', '—', f"{mine['X']:.3f}"])
        check('same-opening O/E', name, ' '.join(values), ' '.join(s['values']), values == s['values'], s['at'])

    # beside: the report's own summaries of the tables
    for name, s in theirs['excess'].items():
        found = {f"{p['above']}→{p['below']} {p['observed']}/{float(p['expected']):.1f}"
                 for p in rows[name]['pairs'] if p['pass'] and p['observed'] > float(p['expected'])}
        listed = set() if s['text'] == 'none' else set(s['text'].split(', '))
        check('report excess list', name, f'{len(found)} pairs', f'{len(listed)} pairs', found == listed,
              s['at'], False)
    for name, s in theirs['seven'].items():
        by = {(p['above'], p['below']): p for p in rows[name]['pairs']}
        values = [f"{p['observed'] / float(p['expected']):.2f}" + ('*' if p['pass'] and p['observed'] >
                  float(p['expected']) else '') if p else '—' for p in (by.get(k) for k in SEVEN)]
        check('report T658 seven', name, ' '.join(values), ' '.join(s['values']), values == s['values'],
              s['at'], False)
    return out


def prose(log, exact, draws, apicius_b):
    out = []
    rows = {r['name']: r for r in exact['rows']}
    drawn = {r['name']: r for r in draws['rows']}
    panel = [n for _, n in texts.PANEL]
    passed = [n for n in panel if drawn[n]['found_centre'] >= 16]
    aside = [n for n in panel if n not in passed]
    lines = (log / 'findings.csv').read_text(encoding='utf-8').split('\n')
    f767 = next(i for i, l in enumerate(lines, 1) if l.startswith('F767,'))
    report = (log / 'results/t677/report.md').read_text(encoding='utf-8').split('\n')

    def at(needle):
        return f'results/t677/report.md:{next(i for i, l in enumerate(report, 1) if needle in l)}'

    def check(case, mine, other, where):
        out.append(dict(check='prose', case=case, recount=mine, reviewed=other, deciding='no',
                        verdict='ok' if str(mine) == str(other) else 'FAIL', where=where))

    finding = f'findings.csv:{f767}'
    check('excess pairs ZL GC IT', ' '.join(str(rows[f'Voynich {n}']['excess']) for n in ('ZL3b', 'GC2a', 'IT2a')),
          '10 7 8', finding)
    check('panel texts passing of 19', len(passed), 15, finding)
    check('set aside', ', '.join(aside), 'Apicius, Regimen, Hymns, Timm (own lines)', finding)
    check('fewest lines set aside', min(rows[n]['lines'] for n in aside), 397, finding)
    check('most lines set aside', max(rows[n]['lines'] for n in aside), 1200, finding)
    check('excess pairs across passing panel texts', sum(rows[n]['excess'] for n in passed), 0, finding)
    check('Dante same-opening O/E', f"{exact['same_opening']['Dante']['X']:.2f}", '0.75', finding)
    ratios = [float(p['ratio']) for n in ('ZL3b', 'GC2a', 'IT2a') for p in rows[f'Voynich {n}']['pairs']
              if (p['above'], p['below']) in SEVEN]
    check('lowest ratio of the seven', f'{min(ratios):.2f}', '1.25', at('at 1.25'))
    check('highest ratio of the seven', f'{max(ratios):.2f}', '1.73', at('to 1.73'))
    check('eligible rows per reading', ' '.join(str(rows[f'Voynich {n}']['eligible']) for n in ('ZL3b', 'GC2a', 'IT2a')),
          '89 89 89', finding)
    for name, value in (('Regimen', 397), ('Hymns', 391), ('Apicius', 1088), ('Timm (own lines)', 1200)):
        check(f'{name} lines', rows[name]['lines'], value, at('Regimen (397 lines)'))
    check('Apicius B same-opening O/E', f"{exact['same_opening']['Apicius']['B']:.2f}", '0.53', at("Apicius B's"))
    check('Apicius B lines', apicius_b, 198, at('198 lines'))
    return out


def control(theirs, exact, draws):
    """Spoil three reviewed values; exactly those three comparisons must turn to FAIL."""
    def failing(data):
        return {(r['check'], r['case']) for r in compare(data, exact, draws) if r['verdict'] == 'FAIL'}
    spoiled = copy.deepcopy(theirs)
    spoiled['gate']['report.md', 'Dante']['lines'] += 1
    spoiled['gate']['report.md', 'Latin Bible']['found'] += 40
    cells = spoiled['pairs']['Voynich ZL3b']['q', 'ch']['cells']
    cells[2] = str(int(cells[2]) + 1)
    new = failing(spoiled) - failing(theirs)
    wanted = {('lines', 'report.md Dante'), ('found 16/20', 'report.md Latin Bible'),
              ('tables.md values', 'Voynich ZL3b')}
    return dict(check='negative control', case='three spoiled values', recount=f'{len(new)} new failures',
                reviewed='3 expected', deciding='yes', verdict='ok' if new == wanted else 'FAIL', where='')


# ---------- unstated steps ----------

def variant(text, any_language=False, marker=True, first_token=False, braces=True):
    """voynich_lines with one convention turned the other way."""
    lang, out = {}, []
    for raw in text.split('\n'):
        h = texts.HEADER.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = texts.PTEXT.match(raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        start = '<%>' in t or (marker and m[3] == '@')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if braces else '', t).replace(',', '.')
        if first_token:
            words = [texts.EVA.findall(w) or [w[0]] for w in t.split('.') if w]
        else:
            words = [texts.EVA.findall(w) for w in t.split('.') if re.fullmatch('[a-z]+', w)]
        if words:
            out.append((lang.get(m[1], '-' if any_language else None), m[1], words, start))
    return out


def openings_of(lines, any_language=False):
    out = []
    for want in 'AB-' if any_language else 'AB':
        page = None
        for lang, p, words, start in lines:
            if lang != want:
                continue
            if start or page != p:
                out.append([])
                page = p
            out[-1].append(words[0][0])
    return out


def toggles(repo, dl):
    zl = texts.read(Path(repo) / 'voynich_20261028/data/ZL3b-n.txt')

    def summary(paragraphs):
        coded = texts.classify_fixed(paragraphs)
        r = recount.score(texts.FIXED, coded, recount.eligible(coded)[0])
        return (f"paragraphs {len(coded)}, lines {sum(map(len, coded))}, eligible {r['eligible']}, "
                f"excess {r['excess']}, shortages kept {r['short']}, displaced {r['displaced']}")

    out = dict(base=summary(openings_of(variant(zl))))
    for name, options in (('any_language', dict(any_language=True)), ('marker', dict(marker=False)),
                          ('first_token', dict(first_token=True)), ('braces', dict(braces=False))):
        out[name] = summary(openings_of(variant(zl, **options), options.get('any_language', False)))
    raw = texts.voynich_paragraphs(texts.voynich_lines(texts.read(Path(dl) / 'ivtff/GC2a-n.txt')))
    seen, coded = texts.classify_ranked(raw)
    r = recount.score(seen, coded, recount.eligible(coded)[0])
    out['gc_raw'] = (f"v101 read as is: paragraphs {len(raw)}, eligible {r['eligible']}, "
                     f"excess {r['excess']}")
    return out


def line_of(log, script, needle):
    lines = (log / 'scripts' / script).read_text(encoding='utf-8').split('\n')
    return f'scripts/{script}:{next(i for i, l in enumerate(lines, 1) if needle in l)}'


def unstated(log, t):
    steps = [
        ('Which pages count', 'only pages with a $L language (A or B)', 'nulls_hapax_confirm.py', 'w: out.append((lang.get(m[1])', f"keep the rest: {t['any_language']}"),
        ('Paragraph start', '<%> or locus marker @, or a new page', 'nulls_hapax_confirm.py', 'start, end = "<%>" in t', f"<%> and page only: {t['marker']}"),
        ('Opening word', 'first word made only of a-z; <-> splits words', 'nulls_hapax_confirm.py', 're.fullmatch(r"[a-z]+", x)', f"first token as is: {t['first_token']}"),
        ('Braces', '{x} kept as x; [a:b] read as a', 'nulls_hapax_confirm.py', r'r"\{([^}]*)\}"', f"braces dropped: {t['braces']}"),
        ('GC2a alphabet', "rendered to EVA with T442's table", 't677_gate.py', 't658.gc.iv.render', t['gc_raw']),
        ('Paragraphs of 4 lines or fewer', 'no line moves', 't658_screen.py', 'if len(p) <= 3', 'follows from first two and last staying'),
        ('Two-sided p above 1', 'capped at 1', 't658_pairs.py', 'result[k] = (up, low, min(1', 'no BH pass changes'),
        ('Displacement', 'a shortage is hidden by an excess with smaller p sharing its upper or lower symbol; ties by class code', 't658_pairs.py', 'def displaced', 'excess counts do not depend on it'),
        ('Orientation-upper', "forward count, each paragraph's two-way total held", 't658_pairs.py', 'def orientation', 'not used by the verdict'),
        ('Planted count', '1.7 x mean rounded half up; a count outside the null support is not found', 't658_pairs.py', 'goal = rounded(expected[k]*Fraction(17, 10))', 'not measured'),
        ('Found', 'BH pass among all eligible pairs and observed above expected', 't658_pairs.py', 'hits += k in passed', 'not measured'),
        ('Calls in shuffles', 'every BH pass, excess or shortage', 't677_gate.py', 'calls.append(len(hits))', 'not measured'),
        ('Same-opening O/E', 'per language; adjacent same-page lines; expected sum c(c-1)/n per page', 't677_score.py', 'expected += sum(c * (c - 1)', 'four report columns follow it'),
        ('Poured layout', "whole pages of ZL's lines that the stream covers; the page that overflows is dropped", 't389_panel.py', 'def fit_L', 'sets lines and paragraphs of Apicius and Timm (re-cut)'),
        ('Panel paragraph', "a start flag or a page change in T389's lines", 't389_panel.py', 'def L_to_P', 'stated in part by the plan'),
        ('Panel word streams', 'per-text cleaning, sources and ciphers as in T389', 't389_panel.py', 'def stream', 'classes and counts follow it'),
        ('Own-line pages', '30 lines a page (Timm 29); Gibberish by its ____ and - marks', 't389_panel.py', 'def own(name)', 'sets paragraphs and lines of stage 2'),
    ]
    return [dict(n=i, step=s, convention=c, source=line_of(log, f, needle), other_reading=o)
            for i, (s, c, f, needle, o) in enumerate(steps, 1)]


def write(path, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main(repo, dl, src, log, out):
    recount.lower_priority()
    log, out = Path(log), Path(out)
    exact = json.loads((out / 'exact.json').read_text(encoding='utf-8'))
    draws = json.loads((out / 'draws.json').read_text(encoding='utf-8'))
    theirs = reviewed(log)
    layout = texts.voynich_lines(texts.read(Path(repo) / 'voynich_20261028/data/ZL3b-n.txt'), keep_gaps=True)
    apicius = texts.pour(layout, texts.stream('Apicius', repo, dl, src, log))
    rows = compare(theirs, exact, draws) + prose(log, exact, draws, sum(l[0] == 'B' for l in apicius))
    rows.append(control(theirs, exact, draws))
    write(out / 'checks.csv', rows)
    write(out / 'unstated.csv', unstated(log, toggles(repo, dl)))
    print(len(rows), 'checks;', sum(r['deciding'] == 'yes' for r in rows), 'deciding')
    for r in rows:
        if r['verdict'] != 'ok':
            print('FAIL', r['deciding'], r['check'], '|', r['case'], '| recount', r['recount'], '| reviewed',
                  r['reviewed'], '|', r['where'][:200])


if __name__ == '__main__':
    main(*sys.argv[1:])
