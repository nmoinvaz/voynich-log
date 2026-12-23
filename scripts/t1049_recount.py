"""T1049: independent recount of page-level $L and $H tag agreement across ZL editions, IT2a and CD2a.

Standard library only. Reads page header lines, nothing else.
Usage: t1049_recount.py ROOT BIBLE SCRIPTS DL OUT   (only DL and OUT are used)
"""
import csv
import hashlib
import os
import re
import sys

HDR = re.compile(r'^<([^>.,\s]+)>\s+<!(.*)$')
TAG = re.compile(r'\$([A-Za-z])=([^\s>]+)')
L_OK = set('AB')
H_OK = set('12345')

SOURCES = [  # name, path under DL, sha256
    ('ZL3b', 'ivtff/ZL3b-n.txt', 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    ('ZL1b', 't1049_zl/ZL_ivtff_1b.txt', 'dc431a67d0ee745c3776b3b5aa94a611cfd23b5be8eb3946acc5e0613a73dbb3'),
    ('ZL1c', 't1049_zl/ZL_ivtff_1c.txt', 'ade34f94ecb3279abe84a7e931963d4d8d88a92faeb1518ef9ae409504264f2e'),
    ('ZL1r', 't1049_zl/ZL_ivtff_1r.txt', '1632f3269b8b79e813bd9904daf6589cf860b22fb88a9addb47e1dedde523467'),
    ('ZL2b', 't1049_zl/ZL_ivtff_2b.txt', 'c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5'),
    ('ZL3a', 't1049_zl/ZL3a-n.txt', '56419297682d338ff1a0a17f5ae251e3ee3e2c5bf05a62db04c5385ef30b36a2'),
    ('IT2a', 'ivtff/IT2a-n.txt', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
    ('CD2a', 'ivtff/CD2a-n.txt', 'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5'),
]


def parse_lines(lines):
    """-> list of (panel, tags, lineno) for page headers."""
    out = []
    for n, line in enumerate(lines, 1):
        m = HDR.match(line.rstrip('\r\n'))
        if m:
            out.append((m.group(1), dict(TAG.findall(m.group(2))), n))
    return out


def read_headers(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as f:
        return parse_lines(f.read().split('\n'))


def index(headers, last=False):
    d = {}
    for pid, tags, n in headers:
        if last or pid not in d:
            d[pid] = (tags, n)
    return d


def duplicates(headers):
    seen, dup = set(), []
    for pid, _, n in headers:
        if pid in seen:
            dup.append((pid, n))
        seen.add(pid)
    return dup


def compare(ref, src, tag, ok):
    """ref, src: index dicts. Over ref panels assigned for tag.
    -> same, diff list [(pid, refval, srcval, srcline)], unavailable list [(pid, srcval, srcline)]"""
    same, diff, unav = 0, [], []
    for pid, (rt, rn) in ref.items():
        rv = rt.get(tag)
        if rv not in ok:
            continue
        if pid not in src:
            unav.append((pid, None, 0))
            continue
        st, sn = src[pid]
        sv = st.get(tag)
        if sv not in ok:
            unav.append((pid, sv, sn))
        elif sv == rv:
            same += 1
        else:
            diff.append((pid, rv, sv, sn))
    return same, diff, unav


def assigned(idx, tag, ok):
    return [pid for pid, (t, n) in idx.items() if t.get(tag) in ok]


def fmt_cases(name, cases):
    return ';'.join('%s:%d' % (name, c[-1]) + '(%s)' % c[0] for c in cases)


# ---------------------------------------------------------------- controls
def controls(out_lines):
    ok_all = True

    def note(msg, ok):
        nonlocal ok_all
        ok_all &= ok
        out_lines.append('%s  %s' % ('PASS' if ok else 'FAIL', msg))

    ref_txt = [
        '<fa>   <! $L=A $H=1>',      # same/same
        '<fb>   <! $L=B $H=2>',      # L diff, H same
        '<fc>   <! $L=A $H=3>',      # present in src, src L=X unassigned
        '<fd>   <! $H=4>',           # no L in ref -> not counted for L
        '<fe>   <! $L=B $H=@>',      # H unassigned in ref
        '<ff>   <! $L=A $H=5>',      # missing in src
        '<fg>   <! $L=B $H=1>',      # H diff
        '# <fz> <! $L=A $H=1>',
        '<fa.1,@H> <! $L=B $H=2>',   # locus-shaped line must be ignored
    ]
    src_txt = [
        '<fa>   <! $L=A $H=1>',
        '<fb>   <! $L=A $H=2>',
        '<fc>   <! $L=X $H=0>',
        '<fd>   <! $L=A $H=4>',
        '<fe>   <! $L=B $H=1>',
        '<fg>   <! $L=B $H=2>',
        '<fg>   <! $L=A $H=1>',      # duplicate of fg
        '<fh>   <! $L=A $H=1>',      # only in src
    ]
    r, s = parse_lines(ref_txt), parse_lines(src_txt)
    ri, si = index(r), index(s)
    sL, dL, uL = compare(ri, si, 'L', L_OK)
    sH, dH, uH = compare(ri, si, 'H', H_OK)
    note('synthetic L: same=%d diff=%s unavailable=%s (planned 3, [fb], [fc, ff])'
         % (sL, [d[0] for d in dL], [u[0] for u in uL]),
         sL == 3 and [d[0] for d in dL] == ['fb'] and [u[0] for u in uL] == ['fc', 'ff'])
    note('synthetic H: same=%d diff=%s unavailable=%s (planned 3, [fg], [fc, ff])'
         % (sH, [d[0] for d in dH], [u[0] for u in uH]),
         sH == 3 and [d[0] for d in dH] == ['fg'] and [u[0] for u in uH] == ['fc', 'ff'])
    note('synthetic duplicates: %s (planned fg at line 7)' % (duplicates(s),), duplicates(s) == [('fg', 7)])
    note('synthetic headers parsed: ref %d (planned 7), src %d (planned 8)' % (len(r), len(s)),
         len(r) == 7 and len(s) == 8)
    # self comparison and fault injection on the real reference
    return ok_all


def controls_real(srcs, out_lines):
    ok_all = True
    ref_h = srcs['ZL3b']
    ref = index(ref_h)
    nL, nH = len(assigned(ref, 'L', L_OK)), len(assigned(ref, 'H', H_OK))
    s, d, u = compare(ref, ref, 'L', L_OK)
    s2, d2, u2 = compare(ref, ref, 'H', H_OK)
    ok = (s, len(d), len(u), s2, len(d2), len(u2)) == (nL, 0, 0, nH, 0, 0)
    ok_all &= ok
    out_lines.append('%s  self comparison ZL3b: L same=%d of %d, H same=%d of %d, no diff, none unavailable'
                     % ('PASS' if ok else 'FAIL', s, nL, s2, nH))
    # fault: flip first assigned L and last assigned H in a copy of 2b
    mod = [(p, dict(t), n) for p, t, n in srcs['ZL2b']]
    li = next(i for i, (p, t, n) in enumerate(mod) if t.get('L') in L_OK and p in ref and ref[p][0].get('L') in L_OK)
    hi = max(i for i, (p, t, n) in enumerate(mod) if t.get('H') in H_OK and p in ref and ref[p][0].get('H') in H_OK)
    mod[li][1]['L'] = 'B' if mod[li][1]['L'] == 'A' else 'A'
    mod[hi][1]['H'] = '1' if mod[hi][1]['H'] != '1' else '2'
    mi = index(mod)
    sL, dL, uL = compare(ref, mi, 'L', L_OK)
    sH, dH, uH = compare(ref, mi, 'H', H_OK)
    ok = (len(dL) == 1 and dL[0][0] == mod[li][0] and dL[0][3] == mod[li][2]
          and len(dH) == 1 and dH[0][0] == mod[hi][0] and dH[0][3] == mod[hi][2])
    ok_all &= ok
    out_lines.append('%s  fault injection in 2b: L flip at %s line %d found as %s; H flip at %s line %d found as %s'
                     % ('PASS' if ok else 'FAIL', mod[li][0], mod[li][2], [(x[0], x[3]) for x in dL],
                        mod[hi][0], mod[hi][2], [(x[0], x[3]) for x in dH]))
    return ok_all


# ---------------------------------------------------------------- main
def main():
    dl = sys.argv[4]
    out = sys.argv[5]
    os.makedirs(out, exist_ok=True)
    ctl = []
    ok1 = controls(ctl)

    srcs, hashes, status = {}, {}, {}
    for name, rel, want in SOURCES:
        p = os.path.join(dl, rel)
        if not os.path.exists(p):
            status[name] = 'missing file'
            continue
        with open(p, 'rb') as f:
            h = hashlib.sha256(f.read()).hexdigest()
        hashes[name] = h
        status[name] = 'ok' if h == want else 'hash mismatch'
        srcs[name] = read_headers(p)
    for name, rel, want in SOURCES:
        ctl.append('%s  source %s %s sha256 %s' % ('PASS' if status[name] == 'ok' else 'FAIL', rel,
                                                      status[name], hashes.get(name, '-')))
    ok2 = all(v == 'ok' for v in status.values())
    ok3 = controls_real(srcs, ctl) if ok2 else False
    with open(os.path.join(out, 'controls.txt'), 'w') as f:
        f.write('\n'.join(ctl) + '\n')
    if not (ok1 and ok2 and ok3):
        print('\n'.join(ctl))
        print('CONTROL FAILED: not scoring')
        return 1

    path = {n: r for n, r, _ in SOURCES}
    ref = index(srcs['ZL3b'])
    idx = {n: index(h) for n, h in srcs.items()}
    refname = path['ZL3b']
    rows = []  # checks

    def chk(cid, claim, source, expected, observed, cases=''):
        rows.append([cid, claim, source, expected, observed, 'pass' if expected == observed else 'FAIL',
                     '' if expected == observed else cases])

    nL = len(assigned(ref, 'L', L_OK))
    nH = len(assigned(ref, 'H', H_OK))
    chk('C6', 'ZL3b panels without A/B', 'ZL3b', 30, len(ref) - nL,
        ';'.join('%s:%d(%s)' % (refname, n, p) for p, (t, n) in ref.items() if t.get('L') not in L_OK))
    chk('R1', 'ZL3b header count', 'ZL3b', 227, len(ref))
    chk('R2', 'ZL3b panels with assigned L', 'ZL3b', 197, nL)
    chk('R3', 'ZL3b panels with assigned H (1 to 5)', 'ZL3b', 226, nH)
    chk('C8', 'ZL3b H unassigned panels', 'ZL3b', 'f115r=@',
        ';'.join('%s=%s' % (p, t.get('H')) for p, (t, n) in ref.items() if t.get('H') not in H_OK),
        '')

    expect = {  # source -> (L same, L diff, H same, H diff, H unavailable)
        'ZL2b': (197, 0, 226, 0, 0),
        'ZL3a': (197, 0, 226, 0, 0),
        'IT2a': (196, 0, 224, 0, 2),
    }
    detail = []
    for name in ['ZL1b', 'ZL1c', 'ZL1r', 'ZL2b', 'ZL3a', 'IT2a', 'CD2a']:
        sL, dL, uL = compare(ref, idx[name], 'L', L_OK)
        sH, dH, uH = compare(ref, idx[name], 'H', H_OK)
        sp = path[name]
        dup = duplicates(srcs[name])
        chk('D-' + name, 'duplicate panel headers', name, 0, len(dup), ';'.join('%s:%d(%s)' % (sp, n, p) for p, n in dup))
        chk('N-' + name, 'header count', name, {'IT2a': 225, 'CD2a': 131}.get(name, 227), len(srcs[name]))
        detail.append((name, nL, sL, len(dL), len(uL), nH, sH, len(dH), len(uH)))
        if name in expect:
            eL, edL, eH, edH, euH = expect[name]
            chk('C1-' + name, 'L same / switched', name, '%d/%d' % (eL, edL), '%d/%d' % (sL, len(dL)),
                fmt_cases(sp, dL) + '|unavail:' + fmt_cases(sp, uL))
            chk('C2-' + name, 'H same / switched / unavailable', name, '%d/%d/%d' % (eH, edH, euH),
                '%d/%d/%d' % (sH, len(dH), len(uH)), fmt_cases(sp, dH) + '|unavail:' + fmt_cases(sp, uH))
        elif name == 'CD2a':
            chk('C3', 'CD2a L same / switched', name, '131/0', '%d/%d' % (sL, len(dL)), fmt_cases(sp, dL))
            chk('C5', 'CD2a assigned L tags lacking', name, 66, nL - sL - len(dL), fmt_cases(sp, uL))
        else:
            chk('C4-' + name, 'raw H same / switched / unavailable', name, '126/26/74',
                '%d/%d/%d' % (sH, len(dH), len(uH)), fmt_cases(sp, dH) + '|unavail:' + fmt_cases(sp, uH))
    chk('C7', 'IT2a ZL3b panels with no header', 'IT2a', 'f116v;fRos',
        ';'.join(sorted(p for p in ref if p not in idx['IT2a'])))
    chk('X1', 'ZL3b H assigned panels IT2a lacks', 'IT2a', 'f116v;fRos',
        ';'.join(sorted(p for p, v, n in compare(ref, idx['IT2a'], 'H', H_OK)[2])))
    # CD2a extra check: tags carried by CD2a on panels where ZL3b has none
    extra = [p for p, (t, n) in idx['CD2a'].items() if t.get('L') in L_OK and ref.get(p, ({},))[0].get('L') not in L_OK]
    chk('X2', 'CD2a assigned L on panels ZL3b lacks A/B or lacks header', 'CD2a', 0, len(extra),
        ';'.join('%s:%d(%s)' % (path['CD2a'], idx['CD2a'][p][1], p) for p in extra))
    # 1x early editions: panels where early H differs, to check each edition's 26
    sw = {}
    for name in ['ZL1b', 'ZL1c', 'ZL1r']:
        sw[name] = sorted(d[0] for d in compare(ref, idx[name], 'H', H_OK)[1])
    chk('X3', 'same 26 panels switch in 1b, 1c and 1r', '1b/1c/1r', 'identical',
        'identical' if sw['ZL1b'] == sw['ZL1c'] == sw['ZL1r'] else 'differ')
    # H unavailable by cause in early editions
    for name in ['ZL1b', 'ZL1c', 'ZL1r']:
        causes = {}
        for p, v, n in compare(ref, idx[name], 'H', H_OK)[2]:
            k = v if v is not None else 'no_H_tag_or_no_header'; causes[k] = causes.get(k, 0) + 1
        detail.append((name + ' unavailable H causes', str(sorted(causes.items(), key=str))))

    # exploratory, added after reading the reviewed code: its header pattern, retyped here
    alt = re.compile(r'<(f\w+)>\s+<!(.*)>')
    alt_tag = re.compile(r'\$(\w)=([^\s>]+)')
    for name in srcs:
        with open(os.path.join(dl, path[name]), encoding='utf-8', errors='replace') as f:
            a = {}
            for ln in f.read().splitlines():
                m = alt.match(ln)
                if m:
                    a.setdefault(m.group(1), dict(alt_tag.findall(m.group(2))))
        mine = {p: t for p, (t, n) in idx[name].items()}
        chk('X4-' + name + ' (exploratory)', 'reviewed header pattern gives same panels and tags', name, 'identical',
            'identical' if a == mine else 'differ')

    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['check', 'claim', 'source', 'expected', 'observed', 'result', 'failing_cases_file_line'])
        w.writerows(rows)
    with open(os.path.join(out, 'counts.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['source', 'ref_L_assigned', 'L_same', 'L_switched', 'L_unavailable',
                    'ref_H_assigned', 'H_same', 'H_switched', 'H_unavailable'])
        for d in detail:
            if len(d) == 9:
                w.writerow(d)
    with open(os.path.join(out, 'panels.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        names = ['ZL3b', 'ZL1b', 'ZL1c', 'ZL1r', 'ZL2b', 'ZL3a', 'IT2a', 'CD2a']
        w.writerow(['panel'] + sum([[n + '_L', n + '_H', n + '_line'] for n in names], []))
        pids = []
        seen = set()
        for n in names:
            for p, _, _ in srcs[n]:
                if p not in seen:
                    seen.add(p)
                    pids.append(p)
        for p in pids:
            r = [p]
            for n in names:
                if p in idx[n]:
                    t, ln = idx[n][p]
                    r += [t.get('L', ''), t.get('H', ''), ln]
                else:
                    r += ['', '', '']
            w.writerow(r)
    fails = [r for r in rows if r[5] != 'pass']
    print('\n'.join(ctl))
    for d in detail:
        print(d)
    for r in rows:
        print(r[0], r[3], r[4], r[5])
    print('FAILS', len(fails))
    return 0


if __name__ == '__main__':
    sys.exit(main())
