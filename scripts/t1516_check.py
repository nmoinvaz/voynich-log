"""Compare t1516_count.py output with every number in T673's report and F752.

usage: t1516_check.py counts.csv base60_result.md findings.csv checks.csv
"""
import csv
import re
import sys

COLUMNS = ['words', 'types', 'once', 'top10', 'top60', 'length', 'glyphs', 'h1', 'h2', 'repeat']
DECIDING = {'words', 'types', 'top10', 'h2', 'repeat'}
TABLES = {'sun mean motion': 'sun', 'moon mean motion': 'moon', 'sine table': 'sine'}
STYLES = {'one sign per digit': 'sign', 'letter numerals': 'letter', 'wedge tallies': 'wedge'}


def key(label):
    if label == 'Voynich ZL':
        return 'voynich'
    if label.startswith('Latin'):
        return 'latin'
    table, style, unit = label.split(', ')
    return f'{TABLES[table]}.{STYLES[style]}.{unit.split()[0].replace("whole", "number")}'


def same_print(logged, value):
    """Format value with as many decimals as the logged text and compare."""
    text = logged.replace(',', '').rstrip('%')
    places = len(text.partition('.')[2])
    mine = f'{value:.{places}f}'
    if text.startswith('.'):
        mine = mine.removeprefix('0')
    return mine == text, mine


def main(counts, report, findings, out):
    with open(counts, newline='', encoding='utf-8') as f:
        data = {r['text']: {c: float(r[c]) for c in COLUMNS} for r in csv.DictReader(f)}
    rows = []

    def add(name, logged, value, deciding):
        ok, mine = same_print(logged, value)
        rows.append([name, logged, mine, 'exact to printed digit', 'yes' if deciding else 'no',
                     'pass' if ok else 'fail'])

    with open(report, encoding='utf-8') as f:
        for line in f:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if len(cells) != 11 or cells[0] == 'Text' or cells[0].startswith('-'):
                continue
            name = key(cells[0])
            for column, logged in zip(COLUMNS, cells[1:]):
                add(f'report {name} {column}', logged, data[name][column],
                    name in ('voynich', 'latin') and column in DECIDING)

    with open(findings, newline='', encoding='utf-8') as f:
        found = next(r for r in csv.reader(f) if r[0] == 'F752')
    text = ' '.join(found)

    def grab(pattern):
        return re.search(pattern, text).groups()

    for name, pattern in (('voynich', r'Voynich ([\d,]+) types, top 10 ([\d.]+%), H2 ([\d.]+), same word twice ([\d.]+%)'),
                          ('latin', r'Latin \(Apuleius\) ([\d,]+), ([\d.]+%), ([\d.]+), ([\d.]+%)')):
        for column, logged in zip(('types', 'top10', 'h2', 'repeat'), grab(pattern)):
            add(f'F752 {name} {column}', logged, data[name][column], True)

    tables = {k: v for k, v in data.items() if k.startswith(('sun.', 'moon.', 'sine.'))}
    digit = [v for k, v in tables.items() if k.endswith('.digit')]
    number = [v for k, v in tables.items() if k.endswith('.number')]
    for label, group, column, pattern in (
            ('tables', list(tables.values()), 'top10', r'tables top 10 ([\d.]+)-([\d.]+%)'),
            ('tables', list(tables.values()), 'h2', r'H2 ([\d.]+)-([\d.]+);'),
            ('digit=word', digit, 'types', r'digit = word ([\d,]+)-([\d,]+) types'),
            ('number=word', number, 'types', r'whole number = word ([\d,]+)-([\d,]+) types'),
            ('number=word', number, 'once', r'([\d.]+)-([\d.]+)% seen once')):
        for end, pick, logged in zip(('low', 'high'), (min, max), grab(pattern)):
            add(f'F752 {label} {column} {end}', logged, pick(v[column] for v in group), True)

    add('F752 table versions', '18', len(tables), False)
    add('F752 equal sample words', '37,958', data['voynich']['words'], False)
    for words in ('27,000', '10,800'):
        hits = {v['words'] for v in tables.values() if v['words'] == float(words.replace(',', ''))}
        add(f'F752 sine sample {words}', words, hits.pop() if hits else 0, False)

    inside = []
    for name in ('voynich', 'latin'):
        for column in ('top10', 'h2'):
            values = [v[column] for v in tables.values()]
            ok = min(values) <= data[name][column] <= max(values)
            inside.append(ok)
            rows.append([f'call {name} {column} inside table range', 'inside', 'inside' if ok else 'outside',
                         'exact', 'yes', 'pass' if ok else 'fail'])

    with open(out, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['name', 'T673', 'recount', 'tolerance', 'deciding', 'pass'])
        writer.writerows(rows)
    decided = [r for r in rows if r[4] == 'yes']
    print(f'rows {len(rows)} pass {sum(r[5] == "pass" for r in rows)}; '
          f'deciding {len(decided)} pass {sum(r[5] == "pass" for r in decided)}')
    for r in rows:
        if r[5] == 'fail':
            print('fail', r)


main(*sys.argv[1:])
