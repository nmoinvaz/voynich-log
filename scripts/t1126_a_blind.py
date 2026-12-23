"""T1126 stage 1: blind recount of T442 part f from the published text only.

Reads no T439/T442 script. Standard library only. Usage: t1126_a_blind.py DLDIR OUTDIR
Counts B paragraphs per transcription under several readings of the unstated steps
(uncertain reading, width unit) and the share of last lines with fill in [.4, .7).
"""
import re
import sys
import os


def load(path):
    pages = {}
    order = []
    cur = None
    for raw in open(path, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if raw.startswith('#') or not raw.strip():
            continue
        m = re.match(r'<(f\d+[rv]\d*)>\s+<!(.*)>', raw)
        if m:
            cur = m.group(1)
            vars_ = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
            pages[cur] = {'vars': vars_, 'lines': []}
            order.append(cur)
            continue
        m = re.match(r'<(f\d+[rv]\d*)\.(\d+)[^>]*>\s*(.*)$', raw)
        if m and m.group(1) in pages:
            pages[m.group(1)]['lines'].append((int(m.group(2)), m.group(3)))
    return pages, order


def paragraphs(pages, order):
    out = []
    for p in order:
        cur = None
        for num, text in pages[p]['lines']:
            start = '<%>' in text
            end = '<$>' in text
            if start:
                cur = []
            if cur is None:
                continue
            cur.append((num, text))
            if end:
                out.append((p, cur))
                cur = None
    return out


def clean(text, zl):
    t = text.replace('<%>', '').replace('<$>', '')
    t = re.sub(r'<[^>]*>', '', t)
    if zl:
        t = re.sub(r'\{[^}]*\}', '', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    return t


def words(t, split_comma):
    seps = '.,' if split_comma else '.'
    return [w for w in re.split('[' + re.escape(seps) + ']', t) if w]


def width(ws, unit):
    if unit == 'chars+sp':
        return sum(len(w) for w in ws) + max(len(ws) - 1, 0)
    if unit == 'chars':
        return sum(len(w) for w in ws)
    raise ValueError(unit)


def uncertain(text, kind):
    if kind == 'q':
        return '?' in text
    if kind == 'q_or_comma':
        return '?' in text or ',' in text
    if kind == 'q_or_brack':
        return '?' in text or '[' in text
    raise ValueError(kind)


def main():
    dl, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    rows = []
    for name, zl in (('GC2a-n', False), ('ZL3b-n', True), ('IT2a-n', False)):
        pages, order = load(os.path.join(dl, 'ivtff', name + '.txt'))
        paras = paragraphs(pages, order)
        nB = sum(1 for p, ls in paras if pages[p]['vars'].get('L') == 'B')
        rows.append('%s paragraphs %d, B %d' % (name, len(paras), nB))
        for kind in ('q', 'q_or_comma', 'q_or_brack'):
            for unit in ('chars+sp', 'chars'):
                for split_comma in (True, False):
                    sel_h = []
                    sel_c = 0
                    for p, ls in paras:
                        if pages[p]['vars'].get('L') != 'B' or len(ls) < 3:
                            continue
                        unc = any(uncertain(t, kind) for _, t in ls)
                        if not unc:
                            sel_c += 1
                            continue
                        ws = [words(clean(t, zl), split_comma) for _, t in ls]
                        w = [width(x, unit) for x in ws]
                        mean_o = sum(w[:-1]) / (len(w) - 1)
                        if mean_o == 0:
                            continue
                        sel_h.append((p, ls[0][0], ls[-1][0], w[-1] / mean_o))
                    n = len(sel_h)
                    k = sum(1 for x in sel_h if .4 <= x[3] < .7)
                    pages_n = len(set(x[0] for x in sel_h))
                    rows.append('%s unc=%s unit=%s comma_split=%s: B 3+ lines certain %d, uncertain %d on %d pages, '
                                'share[.4,.7) %.3f' % (name, kind, unit, split_comma, sel_c, n, pages_n,
                                                       k / n if n else float('nan')))
    open(os.path.join(out, 'stage1_blind.txt'), 'w').write('\n'.join(rows) + '\n')


main()
