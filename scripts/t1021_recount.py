"""T1021: independent recount of T927's file-order census of opener pairs.

Standard library only. Nothing is imported from the reviewed scripts.
Usage: t1021_recount.py DATA_DIR OUT_DIR
DATA_DIR holds ZL3b-n.txt and IT2a-n.txt. OUT_DIR receives the result tables.
The pre-fixed reading and its sensitivity set are in results/t1021/plan.md. The "reviewed"
convention was adopted after the recount, from reading the reviewed scripts (see README).
"""
import csv
import os
import re
import sys

LOC = re.compile(r'^<(f[0-9A-Za-z]+)\.(\d+)(?:[,;]([^>]*))?>\s*(.*?)\s*$')
HDR = re.compile(r'^<(f[0-9A-Za-z]+)>\s*<!(.*)>')
TAG = re.compile(r'<[^>]*>')
BRACK_COLON = re.compile(r'\[([^:\]]*):([^\]]*)\]')
BRACK_ANY = re.compile(r'\[([^:\]]*)(:[^\]]*)?\]')
LOWER = re.compile(r'^[a-z]+$')
FOLIO = re.compile(r'^f\d+[rv]\d?$')

# Plan reading, fixed before any count.
PRIMARY = dict(lang=False, folio=False, start='pos', word='first', bracket='colon', tilde='sep',
               neq=False, end_closes=False, star_starts=False, split_dropped=False, alt=0, brace_drop=False)
# Reviewed convention, adopted after the recount.
REVIEWED = dict(PRIMARY, lang=True, folio=True, start='flag', word='any', bracket='any',
                tilde='tag')
LADDER = [
    ('plan reading', PRIMARY),
    ('+ paragraph start from <%> or @', dict(PRIMARY, start='flag')),
    ('+ only pages with $L=A or $L=B', dict(PRIMARY, start='flag', lang=True)),
    ('+ drop fRos (folio names only)', dict(PRIMARY, start='flag', lang=True, folio=True)),
    ('+ first lowercase word of the line', dict(PRIMARY, start='flag', lang=True, folio=True,
                                                word='any')),
    ('+ [x] without colon, <~> dropped (reviewed convention)', REVIEWED),
]
SENS = [
    ('S1 a != b only', dict(neq=True)),
    ('S2 split paragraph at dropped lines', dict(split_dropped=True)),
    ('S3 [a:b] takes b', dict(alt=1)),
    ('S5 brace content removed', dict(brace_drop=True)),
    ('S6 (exploratory) = ends the paragraph', dict(end_closes=True)),
    ('S7 (exploratory) = ends, * starts', dict(end_closes=True, star_starts=True)),
]
READINGS = ('ZL3b', 'IT2a')


def load(path):
    recs, lang = [], {}
    with open(path, encoding='utf-8') as fh:
        for ln, line in enumerate(fh, 1):
            line = line.rstrip('\n')
            if not line.startswith('<'):
                continue
            h = HDR.match(line)
            if h:
                m = re.search(r'\$L=(\w)', h.group(2))
                lang[h.group(1)] = m.group(1) if m else None
                continue
            m = LOC.match(line)
            if not m:
                continue
            code = m.group(3) or ''
            recs.append(dict(line=ln, page=m.group(1), n=int(m.group(2)),
                             pos=code[:1], typ=code[1:2], text=m.group(4),
                             loc='%s.%s,%s' % (m.group(1), m.group(2), code)))
    for r in recs:
        r['lang'] = lang.get(r['page'])
    return recs


def words(text, o):
    t = text.replace('<->', '.')
    if o['tilde'] == 'sep':
        t = t.replace('<~>', '.')
    t = (BRACK_ANY if o['bracket'] == 'any' else BRACK_COLON).sub(
        lambda m: m.group(2 if o['alt'] and m.group(2) else 1) if o['bracket'] != 'any'
        else (m.group(2)[1:] if o['alt'] and m.group(2) else m.group(1)), t)
    t = TAG.sub('', t)
    if o['brace_drop']:
        t = re.sub(r'\{[^}]*\}', '', t)
    else:
        t = t.replace('{', '').replace('}', '')
    return re.split(r'[.,]', t)


def opener(r, o):
    ws = words(r['text'], o)
    if o['word'] == 'any':
        for w in ws:
            if LOWER.match(w):
                return w
        return None
    return ws[0] if ws and LOWER.match(ws[0]) else None


def klass(w):
    if w.startswith('ch'):
        return 'ch'
    if w.startswith('sh'):
        return 'sh'
    for g, c in (('cth', 't'), ('ckh', 'k'), ('cph', 'p'), ('cfh', 'f')):
        if w.startswith(g):
            return c
    return w[0] if w[0] in 'qodystkpf' else 'other'


def paragraphs(recs, o):
    """Lists of retained P record indices, one list per paragraph."""
    paras, cur, page, closed = [], [], None, False
    for i, r in enumerate(recs):
        if r['typ'] != 'P':
            continue
        if o['lang'] and r['lang'] not in ('A', 'B'):
            continue
        if o['folio'] and not FOLIO.match(r['page']):
            continue
        if o['start'] == 'flag':
            new = '<%>' in r['text'] or r['pos'] == '@' or (o['star_starts'] and r['pos'] == '*')
        else:
            new = r['pos'] in '@*'
        if r['page'] != page or new or closed:
            closed = False
            if cur:
                paras.append(cur)
            cur, page = [], r['page']
        w = opener(r, o)
        if w is None:
            if o['split_dropped'] and cur:
                paras.append(cur)
                cur = []
            continue
        r['cls'] = klass(w)
        cur.append(i)
        if o['end_closes'] and r['pos'] == '=':
            closed = True
    if cur:
        paras.append(cur)
    return paras


def edges(recs, o):
    out = []
    for pi, p in enumerate(paragraphs(recs, o)):
        n = len(p)
        for k in range(n - 1):
            a, b = p[k], p[k + 1]
            if o['neq'] and recs[a]['cls'] == recs[b]['cls']:
                continue
            i = k + 1
            bn = 'first' if i == 1 else 'second' if i == 2 else 'last' if i == n - 1 else 'middle'
            between = recs[a + 1:b]
            out.append(dict(a=a, b=b, bin=bn, para=pi, plen=n,
                            non_p=[r for r in between if r['typ'] != 'P'],
                            skip_p=[r for r in between if r['typ'] == 'P']))
    return out


def tally(es):
    bins = {b: [0, 0] for b in ('first', 'second', 'middle', 'last')}
    for e in es:
        bins[e['bin']][1] += 1
        bins[e['bin']][0] += bool(e['non_p'])
    return dict(edges=len(es), interrupted=sum(bool(e['non_p']) for e in es),
                intervening=sum(len(e['non_p']) for e in es),
                skip_edges=sum(bool(e['skip_p']) for e in es), bins=bins)


def write(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def main():
    data, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    recs = {f: load(os.path.join(data, f + '-n.txt')) for f in READINGS}
    cal = []
    for name, o in LADDER:
        for f in READINGS:
            s = tally(edges(recs[f], o))
            cal.append((name, f, s['edges'], s['interrupted'], s['intervening'], s['skip_edges'],
                        '%.3f%%' % (100.0 * s['interrupted'] / s['edges'])))
    for name, o in SENS:
        for f in READINGS:
            s = tally(edges(recs[f], dict(REVIEWED, **o)))
            cal.append(('reviewed + ' + name, f, s['edges'], s['interrupted'],
                        s['intervening'], s['skip_edges'],
                        '%.3f%%' % (100.0 * s['interrupted'] / s['edges'])))
    write(os.path.join(out, 'calibration.csv'),
          'step reading edges interrupted intervening edges_skipping_P share'.split(), cal)

    summary, pages, affected, rec_rows, bins = [], {}, {}, [], []
    kinds = {}
    ex = {}
    for f in READINGS:
        es = edges(recs[f], REVIEWED)
        ex[f] = es
        s = tally(es)
        summary.append((f, s['edges'], s['interrupted'], s['intervening'], s['skip_edges'],
                        '%.3f%%' % (100.0 * s['interrupted'] / s['edges'])))
        for b, (x, n) in s['bins'].items():
            bins.append((f, b, x, n))
        for e in es:
            r = recs[f]
            ra, rb = r[e['a']], r[e['b']]
            page = ra['page']
            pages.setdefault((f, page), [0, 0])
            pages[f, page][1] += 1
            if e['non_p']:
                pages[f, page][0] += 1
                affected[f, ra['loc'], rb['loc']] = (
                    f, page, e['bin'], ra['loc'], ra['line'], rb['loc'], rb['line'],
                    len(e['non_p']), len(e['skip_p']))
                for x in e['non_p']:
                    kinds[f, x['typ']] = kinds.get((f, x['typ']), 0) + 1
                    rec_rows.append((f, page, ra['line'], rb['line'], x['line'], x['loc'], x['typ']))
    write(os.path.join(out, 'summary.csv'),
          'reading edges interrupted intervening_records edges_skipping_P share'.split(), summary)
    write(os.path.join(out, 'bins.csv'), 'reading bin interrupted edges'.split(), bins)
    write(os.path.join(out, 'pages.csv'), 'reading page interrupted edges'.split(),
          [(f, p, x, n) for (f, p), (x, n) in sorted(pages.items()) if x])
    write(os.path.join(out, 'affected.csv'),
          'reading page bin upper upper_line lower lower_line intervening skipped_P'.split(),
          [(v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8])
           for k, v in sorted(affected.items(), key=lambda kv: (kv[0][0], kv[1][4]))])
    write(os.path.join(out, 'records.csv'),
          'reading page upper_line lower_line record_line record type'.split(), rec_rows)

    ZL, IT = recs['ZL3b'], recs['IT2a']
    checks = []

    def chk(cid, claim, claimed, got, cases=''):
        checks.append((cid, claim, claimed, got, 'pass' if str(claimed) == str(got) else 'FAIL',
                       cases))

    sz, si = tally(ex['ZL3b']), tally(ex['IT2a'])
    chk('C01', 'ZL3b edges', 3311, sz['edges'])
    chk('C02', 'IT2a edges', 3277, si['edges'])
    chk('C03', 'ZL3b interrupted edges', 38, sz['interrupted'])
    chk('C04', 'IT2a interrupted edges', 37, si['interrupted'])
    chk('C05', 'ZL3b intervening records', 39, sz['intervening'])
    chk('C06', 'IT2a intervening records', 38, si['intervening'])
    chk('C07', 'ZL3b edges skipping a P record', 1, sz['skip_edges'])
    chk('C08', 'IT2a edges skipping a P record', 0, si['skip_edges'])
    chk('C09', 'ZL3b share', '1.148%', '%.3f%%' % (100.0 * sz['interrupted'] / sz['edges']))
    chk('C10', 'IT2a share', '1.129%', '%.3f%%' % (100.0 * si['interrupted'] / si['edges']))
    chk('C11', 'both shares exceed 1%', 'True',
        str(100 * sz['interrupted'] > sz['edges'] and 100 * si['interrupted'] > si['edges']))
    allp = {(f, t) for (f, t) in kinds}
    chk('C12', 'every intervening record is a label (types seen)', 'L',
        ''.join(sorted({t for _, t in allp})))
    want_pages = {'ZL3b': {'f11v': 1, 'f49v': 23, 'f75v': 5, 'f76r': 9},
                  'IT2a': {'f49v': 23, 'f75v': 5, 'f76r': 9}}
    for f in READINGS:
        got = {p: x for (ff, p), (x, n) in pages.items() if ff == f and x}
        for p in sorted(set(want_pages[f]) | set(got)):
            cases = ''
            if want_pages[f].get(p, 0) != got.get(p, 0):
                cases = ';'.join('%s:%d' % (f + '-n.txt', v[4]) for k, v in sorted(affected.items())
                                 if k[0] == f and v[1] == p)
            chk('C13', '%s interrupted edges on %s' % (f, p), want_pages[f].get(p, 0),
                got.get(p, 0), cases)
    want_bins = {'ZL3b': {'first': (4, 711), 'second': (4, 649), 'middle': (26, 1459),
                          'last': (4, 492)},
                 'IT2a': {'first': (4, 717), 'second': (4, 648), 'middle': (25, 1420),
                          'last': (4, 492)}}
    for f, s in (('ZL3b', sz), ('IT2a', si)):
        for b, (x, n) in want_bins[f].items():
            got = tuple(s['bins'][b])
            chk('C14', '%s bin %s interrupted/edges' % (f, b), '%d/%d' % (x, n),
                '%d/%d' % got)
    # Overlap: every interrupted IT edge is interrupted in ZL with the same endpoint locators.
    zk = {(v[3], v[5]) for k, v in affected.items() if k[0] == 'ZL3b'}
    ik = {(v[3], v[5]) for k, v in affected.items() if k[0] == 'IT2a'}
    chk('C15', 'IT2a interrupted edges with identical locators also in ZL3b', len(ik),
        len(ik & zk))
    chk('C16', 'ZL3b-only interrupted edges', 1, len(zk - ik),
        ';'.join('ZL3b-n.txt:%d' % v[4] for k, v in affected.items()
                 if k[0] == 'ZL3b' and (v[3], v[5]) not in ik))
    # f75v edge spanning two labels counts once.
    f75 = [v for k, v in affected.items() if k[0] == 'ZL3b' and v[3].startswith('f75v.7,')
           and v[5].startswith('f75v.10,')]
    chk('C17', 'ZL3b f75v edge 7->10 exists, spans two labels, counts once', '1/2',
        '%d/%d' % (len(f75), f75[0][7] if f75 else 0))
    f75i = [v for k, v in affected.items() if k[0] == 'IT2a' and v[3].startswith('f75v.7,')
            and v[5].startswith('f75v.10,')]
    chk('C18', 'IT2a f75v edge 7->10 spans two labels, counts once', '1/2',
        '%d/%d' % (len(f75i), f75i[0][7] if f75i else 0))
    # f84v.50 omitted from the ZL stream, P record, between f84v.49 and f84v.51.
    k84 = [v for k, v in affected.items()]
    e84 = [e for e in ex['ZL3b'] if ZL[e['a']]['loc'].startswith('f84v.49,')]
    ok84 = (len(e84) == 1 and ZL[e84[0]['b']]['loc'].startswith('f84v.51,')
            and [r['loc'].split(',')[0] for r in e84[0]['skip_p']] == ['f84v.50']
            and not e84[0]['non_p'])
    chk('C19', 'ZL3b edge f84v.49 -> f84v.51 skips only P record f84v.50, no non-P', 'True',
        str(ok84), '' if ok84 else 'ZL3b-n.txt:%d' % ZL[e84[0]['a']]['line'] if e84 else '')
    sk = [(ZL[e['a']]['loc'], ZL[e['b']]['loc']) for e in ex['ZL3b'] if e['skip_p']]
    chk('C20', 'ZL3b: the only skipped-P edge is f84v.49 -> f84v.51', 'True',
        str(len(sk) == 1 and sk[0][0].startswith('f84v.49,')))
    # Intervening records are never R, C or other; no edge both interrupted and skipping.
    chk('C21', 'no edge both interrupted and skipping P', 0,
        sum(1 for f in READINGS for e in ex[f] if e['non_p'] and e['skip_p']))
    # Every mapped edge endpoint unique (locator pairs).
    for f in READINGS:
        keys = [(recs[f][e['a']]['loc'], recs[f][e['b']]['loc']) for e in ex[f]]
        chk('C22', '%s endpoint locator pairs unique' % f, len(keys), len(set(keys)))
    write(os.path.join(out, 'checks.csv'),
          'id claim claimed recount status cases'.split(), checks)
    nf = sum(1 for c in checks if c[4] == 'FAIL')
    print('checks', len(checks), 'fail', nf)
    for c in checks:
        print(*c, sep=' | ')


if __name__ == '__main__':
    main()
