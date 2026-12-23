"""Recount under the reviewed code's conventions. Usage: t1501_recount.py DL REPO OUT"""
import csv, gzip, html, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL, REPO, OUT = map(Path, sys.argv[1:4])


def voynich(keep_braces):
    pages = {}
    for raw in (DL / 'ivtff/ZL3b-n.txt').read_text(encoding='utf-8').splitlines():
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        if keep_braces:
            t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t))
        else:
            t = re.sub(r'<[^>]*>|\{[^}]*\}', '', t)
        words = [w for w in t.replace(',', '.').split('.') if re.fullmatch(r'[a-z]+', w)]
        if words:
            pages.setdefault(m[1], []).append(words)
    return pages


def dioscorides(footnotes):
    s = (DL / 'dioscorides/dioscorides.xml').read_text(encoding='utf-8').split('<body', 1)[1]
    if not footnotes:
        s = re.sub(r'<note\b[^>]*?(/>|>.*?</note>)', ' ', s, flags=re.S)
    pages = []
    for chapter in re.split(r'<div type="textpart" subtype="chapter"', s)[1:]:
        t = html.unescape(re.sub(r'<[^>]*>', ' ', chapter.split('>', 1)[1]))
        t = ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')
        w = re.findall(r'[α-ως]+', t)
        if len(w) >= 20:
            pages.append([w[k:k + 10] for k in range(0, len(w), 10)])
    return pages


def macer():
    notices = {}
    path = REPO / 'research/2026-11-18-opcheor-paralleles/latin/vers.tsv'
    for row in path.read_text(encoding='utf-8').splitlines()[1:]:
        f = row.split('\t')
        verse = f[-1].casefold().replace('j', 'i').replace('v', 'u')
        notices.setdefault(f[0], []).append(re.findall(r'[a-z]+', verse))
    return list(notices.values())


def score(pages):
    pages = [p for p in pages if len(p) >= 2]
    seen = Counter(w for p in pages for w in {w for line in p for w in line})
    first = [w for p in pages for w in p[0]]
    later = [w for p in pages for line in p[1:] for w in line]
    a = sum(seen[w] == 1 for w in first)
    b = sum(seen[w] == 1 for w in later)
    return [len(pages), a, len(first), b, len(later), a / len(first), b / len(later),
            (a / len(first)) / (b / len(later))]


def number(p):
    return int(re.match(r'f(\d+)', p)[1])


res = {('dioscorides', 'footnotes_kept'): score(dioscorides(True)),
       ('dioscorides', 'footnotes_removed'): score(dioscorides(False)),
       ('macer', 'vers_tsv'): score(macer())}
for name, keep in (('braces_dropped', False), ('braces_kept', True)):
    v = voynich(keep)
    res['herbal', name] = score([x for p, x in v.items() if number(p) <= 57])
    res['nonherbal', name] = score([x for p, x in v.items() if number(p) > 57])
    res['all', name] = score(list(v.values()))

OUT.mkdir(parents=True, exist_ok=True)
with open(OUT / 'values.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow('text loader pages first_unique first_tokens later_unique later_tokens first_share later_share ratio'.split())
    for k, r in res.items():
        w.writerow([*k, *r[:5], f'{100 * r[5]:.3f}', f'{100 * r[6]:.3f}', f'{r[7]:.4f}'])

# the logged-era reading decides
pick = {'dioscorides': 'footnotes_kept', 'macer': 'vers_tsv', 'herbal': 'braces_dropped',
        'nonherbal': 'braces_dropped', 'all': 'braces_dropped'}
committed = dict(pick, herbal='braces_kept', nonherbal='braces_kept', all='braces_kept')
logged = {'dioscorides': ('800', '10.0', '13.6', '0.73'), 'macer': ('77', '27.9', '16.5', '1.69'),
          'herbal': ('111', '35.0', '17.6', '1.98'), 'nonherbal': ('95', '30.6', '14.1', '2.16'),
          'all': ('206', '27.4', '12.6', '2.18')}


def shown(r):
    return (str(r[0]), f'{100 * r[5]:.1f}', f'{100 * r[6]:.1f}', f'{r[7]:.2f}')


rows = []
for text, want in logged.items():
    got, other = shown(res[text, pick[text]]), shown(res[text, committed[text]])
    for name, t, g, o in zip(('pages', 'first_share_pct', 'later_share_pct', 'ratio'), want, got, other):
        rows.append([f'{text}_{name}', t, g, o, 'exact', 'yes', 'pass' if t == g else 'FAIL'])


def call(name, logged_call, fn):
    a, b = fn(pick), fn(committed)
    rows.append([name, logged_call, a, b, 'exact', 'yes', 'pass' if a == logged_call else 'FAIL'])


ratio = lambda s, t: res[t, s[t]][7]
call('T078_control', 'fails', lambda s: 'fails' if ratio(s, 'dioscorides') < 2 else 'passes')
call('T081_control', 'fails', lambda s: 'fails' if ratio(s, 'macer') < 2 else 'passes')
call('herbal_specific', 'no', lambda s: 'yes' if ratio(s, 'herbal') - ratio(s, 'nonherbal') >= 0.5 else 'no')
with open(OUT / 'checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow('name logged recount recount_committed_loader tolerance deciding pass'.split())
    w.writerows(rows)
failed = [r[0] for r in rows if r[-1] == 'FAIL']
print(f'{len(rows) - len(failed)}/{len(rows)} pass; failing: {failed}')
