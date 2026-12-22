"""T837: audit STRUCTURE.md numbers against the findings.csv rows they cite.
usage: python3 -I -B t837_audit.py REPO_DIR OUT_DIR
"""
import csv, json, random, re, sys, collections
from pathlib import Path

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = {r['id']: r for r in csv.DictReader(open(repo / 'findings.csv', newline=''))}
by_task = collections.defaultdict(list)
for r in rows.values():
    by_task[r['task_id']].append(r['id'])
FIELDS = ('finding', 'key_numbers', 'controls', 'caveats')

ID_RE = re.compile(r'\b[TF]\d+[a-z0-9]*\b')
FILE_RE = re.compile(r'\bf\d+[rv]?(?:\.\d+)?\b')
ALNUM_RE = re.compile(r'\b[A-Za-z]+\d+[a-z0-9]*\b|\b\d+[a-wyz]\b')
DATE_RE = re.compile(r'\b\d{4}-\d{2}-\d{2}\b')
YEAR_RE = re.compile(r'(?<![\d,.])(?:12|13|14|15|16|17|18|19|20)\d\d(?!\d|,\d)')
LAB_RE = re.compile(
    r'\b(?:hands?|items?|steps?|quires?|lines?|rows?|layers?|round|models?|phases?|words?|'
    r'panels?|sections?|columns?|slots?)\s+\d+(?:\s*[–-]\s*\d+)?(?:\s*(?:,|and|&)\s*\d+)*', re.I)
NUM_RE = re.compile(
    r'(?<![A-Za-z0-9_.])([−\-]?)((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(%|x(?![A-Za-z])|×)?')
UNITS = {'z', 'o/e', 'bits', 'bit', 'p', 'd', 'se', 'points', 'point', 'times', '%', 'x', '×', 'f', 'g',
         'delta', 'rho', 'r', 'odds', 'ratio'}
STOP = set('the a an of in and or to is are was were as at by for on it its be with from that this than '
           'not no vs per but so if then into out up over under only also both each all any about '
           'zl it2a gc2a a b'.split())


def mask(text, years=True, labels=True):
    t = ID_RE.sub(lambda m: '_' * len(m.group()), text)
    t = FILE_RE.sub(lambda m: '_' * len(m.group()), t)
    t = ALNUM_RE.sub(lambda m: '_' * len(m.group()), t)
    if years:
        t = DATE_RE.sub(lambda m: '_' * len(m.group()), t)
        t = YEAR_RE.sub(lambda m: '_' * len(m.group()), t)
    if labels:
        t = LAB_RE.sub(lambda m: '_' * len(m.group()), t)
    return t


def ctx_words(t, s, e):
    toks = lambda x: [w.lower().strip('.,;:()[]`*"\'') for w in re.split(r'[\s/]+|(?<=\d)(?=[A-Za-z])', x)]
    before = [w for w in toks(t[max(0, s - 60):s]) if w][-4:]
    after = [w for w in toks(t[e:e + 40]) if w][:3]
    return before, after


def numbers(text, years=True, labels=True):
    t = mask(text, years, labels)
    res = []
    for m in NUM_RE.finditer(t):
        sign, body, suf = m.group(1), m.group(2), m.group(3) or ''
        s = body.replace(',', '')
        d = len(s.split('.')[1]) if '.' in s else 0
        v = float(s)
        if sign:
            v = -v
        b, a = ctx_words(t, m.start(), m.end())
        res.append(dict(tok=m.group(0), v=v, d=d, pct=(suf == '%'), suf=suf, pos=m.start(),
                        end=m.end(), before=b, after=a))
    for i in range(len(res) - 1):
        gap = t[res[i]['end']:res[i + 1]['pos']]
        if res[i + 1]['pct'] and not res[i]['pct'] and re.fullmatch(r'\s*(?:[–-]|to)\s*', gap):
            res[i]['pct'] = True
    return res


def row_text(r):
    return ' | '.join(r[f] for f in FIELDS)


def row_numbers(ids):
    res = []
    for i in ids:
        r = rows.get(i)
        if not r:
            continue
        txt = row_text(r)
        for n in numbers(txt, years=False, labels=False):
            n['row'] = i
            n['snip'] = txt[max(0, n['pos'] - 40):n['end'] + 25].replace('\n', ' ')
            res.append(n)
    return res


def match_one(n, rns):
    v, d = n['v'], n['d']
    half = 0.5 * 10 ** -d + 1e-9
    best = None
    def hit(kind, r):
        nonlocal best
        order = ['exact', 'scale', 'coarse', 'trunc', 'sign']
        if best is None or order.index(kind) < order.index(best[0]):
            best = (kind, r)
    for r in rns:
        rv, rd = r['v'], r['d']
        if abs(v - rv) <= half:
            hit('exact', r); continue
        if abs(v) < 1 and not n['pct'] and r['pct'] and abs(v * 100 - rv) <= half * 100:
            hit('scale', r); continue
        if n['pct'] and abs(v / 100 - rv) <= half / 100 and abs(rv) < 1.0001:
            hit('scale', r); continue
        if 1 <= rd < d and abs(round(v, rd) - rv) < 1e-9:
            hit('coarse', r); continue
        if v * rv > 0 and 0 < abs(rv) - abs(v) < 10 ** -d - 1e-9:
            hit('trunc', r); continue
        if v * rv < 0 and abs(abs(v) - abs(rv)) <= half:
            hit('sign', r); continue
    return best


def qtype(n):
    ws = set(n['before'][-2:] + n['after'][:2])
    q = {w for w in ws if w in UNITS}
    if n['pct']:
        q.add('%')
    if n['suf'] in ('x', '×'):
        q.add('x')
    return q


def content(n):
    return {w for w in n['before'] + n['after'] if len(w) >= 3 and w not in STOP and w not in UNITS
            and not re.fullmatch(r'[\d.,%x×−\-–]+', w)}


def conflict_cands(n, rns):
    q, c = qtype(n), content(n)
    if not q:
        return []
    out = []
    for r in rns:
        if abs(abs(r['v']) - abs(n['v'])) < 1e-12:
            continue
        if q & qtype(r) and c & content(r):
            out.append(r)
    return out


def classify(n, rns):
    m = match_one(n, rns)
    if m:
        return m[0], m[1]
    return None, None


def split_sentences(line):
    parts = re.split(r'(?<=[A-Za-z0-9)`\]*"])\.\s+(?=[A-Z`\[(*\d])', line)
    return [p for p in parts if p.strip()]


def f_ids(s):
    ids = set()
    for m in re.finditer(r'\bF(\d{3,4})(?:\s*[–-]\s*F?(\d{3,4}))?\b', s):
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        if b < a or b - a > 40:
            b = a
        ids.update('F%03d' % k for k in range(a, b + 1))
    return sorted(ids)


def t_ids(s):
    ids = set()
    for m in re.finditer(r'\bT(\d{3,4})[a-z0-9]*(?:\s*[–-]\s*T?(\d{3,4}))?', s):
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        if b < a or b - a > 40:
            b = a
        ids.update('T%03d' % k for k in range(a, b + 1))
    return sorted(ids)


# controls ---------------------------------------------------------------------------------------
def controls():
    rnd = random.Random(837)
    pool = [r for r in rows.values() if numbers(r['key_numbers'], False, False)]
    sample = rnd.sample(pool, 20)
    pos_ok = neg_ok = pos_n = neg_n = 0
    log = []
    for r in sample:
        ns = [n for n in numbers(r['key_numbers'], False, False) if n['tok'].strip('−-')]
        n = rnd.choice(ns)
        rns = row_numbers([r['id']])
        # positive: exact copy, and a one-digit-coarser rounding when it has decimals
        variants = [('copy', n['v'], n['d'], n['pct'])]
        if n['d'] >= 1:
            variants.append(('round', round(n['v'], n['d'] - 1), n['d'] - 1, n['pct']))
        for name, v, d, pct in variants:
            fake = dict(v=v, d=d, pct=pct, suf='%' if pct else '', before=[], after=[])
            cls, _ = classify(fake, rns)
            pos_n += 1; pos_ok += cls is not None
            log.append((r['id'], 'pos-' + name, n['tok'], v, cls))
        # negative: value moved by a factor and a digit shift so no row number should equal it
        nv = round(n['v'] * 1.37 + (7.31 if n['v'] >= 0 else -7.31), n['d'])
        fake = dict(v=nv, d=n['d'], pct=n['pct'], suf=n['suf'], before=[], after=[])
        cls, _ = classify(fake, rns)
        neg_n += 1; neg_ok += cls is None
        log.append((r['id'], 'neg', n['tok'], nv, cls))
    return pos_ok, pos_n, neg_ok, neg_n, log


pos_ok, pos_n, neg_ok, neg_n, clog = controls()
with open(out / 'controls.txt', 'w') as f:
    f.write(f'positive {pos_ok}/{pos_n}  negative(not matched) {neg_ok}/{neg_n}\n')
    for x in clog:
        f.write('\t'.join(map(str, x)) + '\n')
print('controls: pos', pos_ok, pos_n, 'neg', neg_ok, neg_n)
if pos_ok / pos_n < 0.95 or neg_ok / neg_n < 0.9:
    print('CONTROL FAILED'); (out / 'CONTROL_FAILED').write_text('control failed\n'); sys.exit(2)

# audit ------------------------------------------------------------------------------------------
lines = (repo / 'STRUCTURE.md').read_text().split('\n')
in_code = False
section = ''
item = ''
srows, nrows = [], []
sid = 0
for ln, line in enumerate(lines, 1):
    if line.startswith('```'):
        in_code = not in_code
        continue
    if in_code or not line.strip():
        continue
    if line.startswith('#'):
        section = line.lstrip('# ').strip(); item = ''
        continue
    mi = re.match(r'\s*(\d+)\.\s+\*\*', line)
    if mi and section == 'The structure':
        item = mi.group(1)
    units = [line] if line.startswith('|') else split_sentences(line)
    for s in units:
        sid += 1
        fs, ts = f_ids(s), t_ids(s)
        nums = numbers(s)
        srows.append(dict(sid=sid, line=ln, section=section, item=item, f_ids=' '.join(fs), t_ids=' '.join(ts),
                          n_numbers=len(nums), in_scope=int(bool(fs) and bool(nums))))
        if not nums:
            continue
        known_f = [i for i in fs if i in rows]
        rns = row_numbers(known_f)
        wide_ids = sorted(set(known_f) | {i for t in ts for i in by_task.get(t, [])})
        wns = row_numbers(wide_ids)
        for k, n in enumerate(nums):
            if fs:
                cls, r = classify(n, rns)
            else:
                cls, r = None, None
            wcls, wr = classify(n, wns) if (wide_ids) else (None, None)
            kind = 'match' if cls else ('absent' if fs else 'out_of_scope')
            cands = conflict_cands(n, rns) if (fs and not cls) else []
            if kind == 'absent' and cands:
                kind = 'conflict_candidate'
            trivial = int(n['d'] == 0 and not n['pct'] and not n['suf'] and abs(n['v']) <= 10)
            nrows.append(dict(
                num_id=len(nrows) + 1, line=ln, sid=sid, section=section, item=item, f_ids=' '.join(fs),
                missing_f=' '.join(i for i in fs if i not in rows), token=n['tok'] + n['suf'] if n['suf'] not in n['tok'] else n['tok'],
                value=n['v'], digits=n['d'], pct=int(n['pct']), trivial=trivial,
                cls=kind, how=(cls or ''), matched_row=(r['row'] if r else ''),
                matched_snip=(r['snip'] if r else ''),
                wide_cls=('match' if wcls else 'absent') if wide_ids and not cls else ('match' if cls else ''),
                wide_row=(wr['row'] if wr and not cls else ''),
                cand_rows=' '.join(sorted({c['row'] + ':' + c['tok'] for c in cands})[:6]),
                context=s[max(0, n['pos'] - 60):n['end'] + 40].replace('\n', ' ')))

# save
def dump(path, rs):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0].keys()))
        w.writeheader(); w.writerows(rs)
dump(out / 'sentences.csv', srows)
inscope = [r for r in nrows if r['f_ids']]
dump(out / 'numbers_all.csv', nrows)
dump(out / 'numbers.csv', inscope)
cnt = collections.Counter(r['cls'] for r in inscope)
summ = dict(n_lines=len(lines), sentences=len(srows), sentences_with_numbers=sum(1 for s in srows if s['n_numbers']),
            sentences_in_scope=sum(s['in_scope'] for s in srows),
            numbers_all=len(nrows), numbers_in_scope=len(inscope), classes=dict(cnt),
            how=dict(collections.Counter(r['how'] for r in inscope if r['how'])),
            controls=dict(pos=[pos_ok, pos_n], neg=[neg_ok, neg_n]))
(out / 'summary_raw.json').write_text(json.dumps(summ, indent=1))
print(json.dumps(summ, indent=1))
