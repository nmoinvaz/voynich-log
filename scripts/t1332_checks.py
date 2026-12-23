"""T1332: compare recount JSON with the printed values of results/t708/t708.md.

usage: python3 -I -B t1332_checks.py REPORT OUT_CSV CONV JSON_ZL JSON_IT
"""
import csv
import os
import json
import math
import re
import sys

REPORT, OUT, CONV, JZ, JI = sys.argv[1:6]
CL = ['q', 'ch', 'sh', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f', 'other']
SEVEN = ['y>o', 'y>d', 'o>q', 'd>q', 's>q', 'q>ch', 'q>sh']
NT = int(os.environ.get("T1332_NT", "1908"))
OWN_DRAWS = 10000


def num(x):
    x = x.strip()
    return None if x in ('-', '') else float(x)


def digits(s):
    s = s.strip()
    return len(s.split('.')[1]) if '.' in s else 0


def half(s):
    return 0.5 * 10 ** (-digits(s))


# ---------------------------------------------------------------- target parser
T = {'ZL3b': {}, 'IT2a': {}}
lines = open(REPORT).read().split('\n')
sec = None
tab = None
for i, ln in enumerate(lines, 1):
    if ln.startswith('## ZL3b'):
        sec, tab = 'ZL3b', None
    elif ln.startswith('## IT2a'):
        sec, tab = 'IT2a', None
    elif ln.startswith('## Notes'):
        sec = None
    if ln.startswith('### '):
        tab = ln[4:].strip()
    if ln.startswith('| Statistic'):
        tab = 'stat'
    if ln.startswith('| Seven-pair total'):
        tab = 'total'
    if ln.startswith('| Pair | Observed'):
        tab = 'seven'
    if ln.startswith('| Pair | Opener obs'):
        tab = 'every'
    if ln.startswith('| Class | Opener obs'):
        tab = 'same'
    if sec is None or not ln.startswith('|') or ln.startswith('|---'):
        continue
    c = [x.strip() for x in ln.strip().strip('|').split('|')]
    if c[0] in ('Statistic', 'Seven-pair total', 'Pair', 'Class'):
        continue
    d = T[sec]
    if tab == 'stat':
        d[('rho', c[0])] = dict(line=i, pairs=c[1], rho=c[2], lo=c[3], hi=c[4])
    elif tab == 'total':
        d[('total', c[0])] = dict(line=i, obs=c[1], exp=c[2], oe=c[3], p=c[4])
    elif tab == 'seven':
        d[('seven', c[0])] = dict(line=i, obs=c[1], exp=c[2], oe=c[3])
    elif tab == 'every':
        d[('every', c[0])] = dict(line=i, oo=c[1], oe=c[2], ol=c[3], mo=c[4], me=c[5], ml=c[6])
    elif tab == 'same':
        d[('same', c[0])] = dict(line=i, oo=c[1], oe=c[2], ol=c[3], mo=c[4], me=c[5], ml=c[6])

head = {}
for i, ln in enumerate(lines, 1):
    m = re.search(r'(\d+) mid-line pairs in (\d+) strata on (\d+) pages', ln)
    if m:
        head['pairs'], head['strata'], head['pages'], head['line_pairs'] = m.group(1), m.group(2), m.group(3), i
    m = re.search(r'opener (\d+), mid-line (\d+), shared (\d+), same-glyph pairs eligible in both (\d+)', ln)
    if m:
        head['elig'] = m.groups()
        head['line_elig'] = i
    m = re.search(r'Opening MI (\S+) nats; real mid-line MI (\S+)\.', ln)
    if m:
        head['mi'] = m.groups()
        head['line_mi'] = i

rows = []


def add(reading, row, kind, deciding, target, own, tol, line, note=''):
    ok = None
    if own is None:
        ok = False
    elif kind == 'exact':
        ok = (float(target) == float(own))
    else:
        ok = abs(float(own) - float(target)) <= tol
    rows.append(dict(reading=reading, row=row, kind=kind, deciding=deciding, target=target,
                     own=('' if own is None else ('%.6g' % own)), tol=('%.5f' % tol if tol else ''),
                     pass_='yes' if ok else 'NO', where='results/t708/t708.md:%d' % line, note=note))


def pk(a, b):
    return '%s>%s' % (a, b)


ZT = json.load(open(JZ))['tables']['AB']


def run(reading, key, J):
    R = json.load(open(J))
    t = T[key]
    ab = R['tables']['AB']
    sd = R['mc']['sd_cell']
    e_se = lambda p, e: (sd.get(p, 0.0) / math.sqrt(NT)) / e if e else 0.0   # relative SE of target E

    def mid_e(p):
        return ab['me'].get(p, 0.0)

    # ---- headline counts (ZL only; the report prints them once)
    if key == 'ZL3b' and head:
        add(reading, 'mid-line vertical pairs', 'exact', 'Y', head['pairs'], R['n_pairs'], 0, head['line_pairs'])
        add(reading, 'strata', 'exact', 'Y', head['strata'], R['n_cells'], 0, head['line_pairs'])
        add(reading, 'pages', 'exact', 'Y', head['pages'], R['pages_with_para'], 0, head['line_pairs'])
        for nm, tv, ov in zip(('eligible opener', 'eligible mid-line', 'eligible shared', 'eligible same-glyph both'),
                              head['elig'], (R['elig']['opener'], R['elig']['mid_diff'], R['elig']['shared'],
                                             R['elig']['same_shared'])):
            add(reading, nm, 'exact', 'Y', tv, ov, 0, head['line_elig'])
        add(reading, 'opening MI', 'det', 'Y', head['mi'][0], R['mi']['AB']['open'], half(head['mi'][0]), head['line_mi'])
        add(reading, 'mid-line MI', 'det', 'Y', head['mi'][1], R['mi']['AB']['mid'], half(head['mi'][1]), head['line_mi'])
    # ---- rho rows
    names = {'Same-glyph pairs left out (primary)': 'primary', 'Same-glyph pairs kept': 'kept',
             'Currier A': 'A', 'Currier B': 'B'}
    for lab, nm in names.items():
        r = t.get(('rho', lab))
        if not r:
            continue
        o = R['rho'][nm]
        b = R['boot'][nm]
        nz = R['rho_noise'][nm]
        add(reading, 'rho pairs ' + lab, 'exact', 'Y', r['pairs'], o['n'], 0, r['line'])
        tol = 4 * nz + half(r['rho'])
        add(reading, 'rho ' + lab, 'draw', 'Y', r['rho'], o['rho'], tol, r['line'])
        for side, se in (('lo', b['se_lo']), ('hi', b['se_hi'])):
            tol = 4 * math.sqrt(2 * se ** 2 + nz ** 2) + half(r[side])
            add(reading, 'bound %s %s' % (side, lab), 'draw', 'Y', r[side], b[side], tol, r['line'])
    # ---- seven-pair totals
    for lab, s in (('A and B', 'AB'), ('A', 'A'), ('B', 'B')):
        r = t.get(('total', lab))
        if not r:
            continue
        o = R['seven'][s]
        add(reading, 'seven total observed ' + lab, 'exact', 'Y', r['obs'], o['obs'], 0, r['line'])
        se = o['mc_sd'] / math.sqrt(NT)
        add(reading, 'seven total expected ' + lab, 'draw', 'Y', r['exp'], o['exact'], 4 * se + half(r['exp']), r['line'])
        oe = o['obs'] / o['exact']
        add(reading, 'seven total O/E ' + lab, 'draw', 'Y', r['oe'], oe, 4 * oe * se / o['exact'] + half(r['oe']), r['line'])
        pv = o['p']
        se_o = math.sqrt(pv * (1 - pv) / OWN_DRAWS)
        se_t = se_o * math.sqrt(OWN_DRAWS / NT)
        add(reading, 'seven total p ' + lab, 'draw', 'Y', r['p'], pv, 4 * math.sqrt(se_o ** 2 + se_t ** 2) + half(r['p']), r['line'])
    # ---- per pair tables
    def cells(d, kind_key, deciding_default):
        for (k0, lab), r in d.items():
            if k0 not in ('seven', 'every', 'same'):
                continue
            if k0 == 'same':
                p = lab if '>' in lab else None
            else:
                p = lab
            if p is None:
                continue
            ln = r['line']
            if k0 == 'seven':
                add(reading, 'seven ' + p + ' obs', 'exact', 'Y', r['obs'], ab['mo'].get(p, 0), 0, ln)
                e = mid_e(p)
                se = sd.get(p, 0.0) / math.sqrt(NT)
                add(reading, 'seven ' + p + ' exp', 'draw', 'N', r['exp'], e, 4 * se + half(r['exp']), ln)
                oe = ab['mo'].get(p, 0) / e if e else 0.0
                add(reading, 'seven ' + p + ' O/E', 'draw', 'N', r['oe'], oe, 4 * oe * (se / e if e else 0) + half(r['oe']), ln)
                continue
            for tag, ok_, ek_, lk_, ob, ex in (('opener', 'oo', 'oe', 'ol', 'oo', 'oe'), ('mid', 'mo', 'me', 'ml', 'mo', 'me')):
                tobs, texp, tlog = r[ok_], r[ek_], r[lk_]
                o_own = ab[ob].get(p, 0)
                e_own = ab[ex].get(p, 0.0)
                is_same = (k0 == 'same')
                if num(tobs) is None:
                    # printed '-' : the pair is ineligible in this table; check my eligibility agrees
                    ze_ = ZT['oe' if tag == 'opener' else 'me'].get(p, 0.0)
                    add(reading, '%s %s %s eligible' % (k0, p, tag), 'exact', 'N', 0, 1 if ze_ >= 5 else 0, 0, ln,
                        note='printed -')
                    continue
                add(reading, '%s %s %s obs' % (k0, p, tag), 'exact', 'Y', tobs, o_own, 0, ln)
                if tag == 'opener':
                    add(reading, '%s %s %s exp' % (k0, p, tag), 'det', 'Y', texp, e_own, half(texp), ln)
                    if num(tlog) is not None and o_own and e_own:
                        add(reading, '%s %s %s logOE' % (k0, p, tag), 'det', 'N', tlog, math.log(o_own / e_own), half(tlog) + 0.5 * 10 ** -digits(tlog) * 0, ln)
                else:
                    se = sd.get(p, 0.0) / math.sqrt(NT)
                    dec = 'Y' if is_same else 'N'
                    add(reading, '%s %s %s exp' % (k0, p, tag), 'draw', dec, texp, e_own, 4 * se + half(texp), ln)
                    if num(tlog) is not None and o_own and e_own:
                        add(reading, '%s %s %s logOE' % (k0, p, tag), 'draw', 'N', tlog, math.log(o_own / e_own),
                            4 * (se / e_own) + half(tlog), ln)

    cells(t, None, None)


run('ZL3b', 'ZL3b', JZ)
run('IT2a', 'IT2a', JI)

with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['reading', 'row', 'kind', 'deciding', 'target', 'own', 'tol', 'pass_', 'where', 'note'])
    w.writeheader()
    for r in rows:
        w.writerow(r)

n = len(rows)
fails = [r for r in rows if r['pass_'] == 'NO']
dfails = [r for r in fails if r['deciding'] == 'Y']
print('conv', CONV, 'checks', n, 'fail', len(fails), 'deciding fail', len(dfails))
