"""T1463: independent recount of T413f. Standard library only.

Usage: python3 -I -B t1463_recount.py <ivtff dir> <pliny xml> <out dir> [draws]
Rule and tolerances: results/t1463/plan.md. Does not import or read the reviewed script.
"""
import csv
import os
import random
import re
import sys
import xml.etree.ElementTree as ET
from multiprocessing import Pool

IVTFF, PLINY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DRAWS = int(sys.argv[4]) if len(sys.argv) > 4 else 50000
TARGET_DRAWS = 5000

HDR = re.compile(r'^<(f\d+[rv]\d*)>\s*<!(.*)>')
LINE = re.compile(r'^<(f\d+[rv]\d*)\.(\d+)[^,>]*,(.)(\w+)[^>]*>\s*(.*)$')
UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')


def clean(raw, keep_braces):
    s = raw
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
    if keep_braces:
        s = s.replace('{', '').replace('}', '')
    else:
        s = re.sub(r'\{[^}]*\}', '', s)
    s = s.replace("'", '')
    s = re.sub(r'@\d+;', '#', s)
    words = [w for w in re.split(r'[.,\-\s]+', s) if w]
    return [re.sub(r'[^a-z?#]', '', w) for w in words if re.sub(r'[^a-z?#]', '', w)]


def load(path, keep_braces, mode='loose'):
    pages = []
    cur = None
    para = None

    def close():
        nonlocal para
        if para is not None and cur is not None:
            cur['paras'].append(para)
        para = None

    with open(path, encoding='latin-1') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if line.startswith('#'):
                continue
            m = HDR.match(line)
            if m:
                close()
                lm = re.search(r'\$L=(\S+)', m.group(2))
                cur = {'fid': m.group(1), 'lang': lm.group(1) if lm else '?',
                       'side': re.match(r'f\d+([rv])', m.group(1)).group(1), 'paras': []}
                pages.append(cur)
                continue
            m = LINE.match(line)
            if not m or cur is None:
                continue
            ltype, rest = m.group(4), m.group(5)
            if not ltype.startswith('P'):
                if mode != 'loose':
                    close()
                continue
            if '<%>' in rest:
                close()
                para = []
            elif para is None and mode in ('loose', 'orphan'):
                para = []
            if para is not None:
                para.append(clean(rest, keep_braces))
                if '<$>' in rest:
                    close()
    close()
    return pages


def heads_of(page):
    return [p[0] for p in page['paras'] if len(p) >= 2]


def share(words, benched):
    pf = {'p', 'f', 'cph', 'cfh'} if benched else {'p', 'f'}
    n = k = 0
    for w in words:
        for u in UNIT.findall(w):
            n += 1
            if u in pf:
                k += 1
    return k / n if n else 0.0


def sgn(x):
    return (x > 0) - (x < 0)


def kstat(vals):
    s = 0
    m = len(vals)
    for i in range(m):
        a = vals[i]
        for j in range(i + 1, m):
            b = vals[j]
            if b > a:
                s += 1
            elif b < a:
                s -= 1
    return s


def place_tables(share_pages):
    cols = [[] for _ in range(5)]
    for sp in share_pages:
        for i, v in enumerate(sp):
            cols[min(i, 4)].append(v)
    return [(sum(c) / len(c) if c else None, len(c)) for c in cols]


def perm_test(share_pages, draws, seed):
    rng = random.Random(seed)
    later = [sp[1:] for sp in share_pages]
    obs = sum(kstat(v) for v in later)
    hits = 0
    tot = 0.0
    tot2 = 0.0
    work = [list(v) for v in later]
    for _ in range(draws):
        k = 0
        for v in work:
            rng.shuffle(v)
            k += kstat(v)
        tot += k
        tot2 += k * k
        if k <= obs:
            hits += 1
    mean = tot / draws
    sd = max(tot2 / draws - mean * mean, 0.0) ** 0.5
    return obs, mean, sd, hits, (hits + 1) / (draws + 1)


def qualify(pages, lang, minheads):
    return [p for p in pages if p['lang'] == lang and len(heads_of(p)) >= minheads]


def voynich_cell(args):
    name, path, lang, keep_braces, benched = args
    pages = qualify(load(path, keep_braces), lang, 3)
    sps = [[share(h, benched) for h in heads_of(p)] for p in pages]
    obs, mean, sd, hits, p = perm_test(sps, DRAWS, 'T1463|' + name)
    return name, len(pages), place_tables(sps), obs, mean, sd, hits, p


def pliny_words():
    tree = ET.parse(PLINY)
    words = []

    def walk(el, inbook):
        tag = el.tag.split('}')[-1]
        if tag in ('note', 'bibl', 'head'):
            return
        if tag == 'div' and el.get('subtype') == 'book':
            n = el.get('n')
            inbook = n is not None and n.isdigit() and 20 <= int(n) <= 27
        if inbook and el.text:
            words.extend(re.findall(r'[a-z]+', el.text.lower()))
        for c in el:
            walk(c, inbook)
            if inbook and c.tail:
                words.extend(re.findall(r'[a-z]+', c.tail.lower()))

    walk(tree.getroot(), False)
    return words


def lshare(words):
    n = sum(len(w) for w in words)
    return sum(w.count('p') + w.count('f') for w in words) / n if n else 0.0


def pour(pages, lat, pfvocab, rates, seed):
    rng = random.Random(seed)
    out = []
    for p in pages:
        sp = []
        for i, h in enumerate(heads_of(p)):
            st = rng.randrange(len(lat) - 40)
            ws = lat[st:st + len(h)]
            if rates is not None and i >= 1:
                r = rates[min(i, 4) - 1]
                ws = [rng.choice(pfvocab) if rng.random() < r else w for w in ws]
            sp.append(lshare(ws))
        out.append(sp)
    return out


def calibrate(pages, lat, pfvocab, targets):
    rates = []
    for k, t in enumerate(targets):
        best = None
        for r100 in range(0, 100):
            r = r100 / 100
            rr = [0.0] * 4
            rr[k] = r
            sps = pour(pages, lat, pfvocab, rr, 'cal|%d' % k)
            col = [sp[k + 1] if k < 3 else None for sp in sps if len(sp) > k + 1]
            if k == 3:
                col = [v for sp in sps for v in sp[4:]]
            if not col:
                break
            d = abs(sum(col) / len(col) - t)
            if best is None or d < best[0]:
                best = (d, r)
        rates.append(best[1] if best else 0.0)
    return rates


def latin_cell(args):
    name, path, lang, kind = args
    pages = qualify(load(path, False), lang, 3)
    lat = pliny_words()
    pfvocab = [w for w in set(lat) if 'p' in w or 'f' in w]
    pfvocab.sort()
    rates = None
    if kind == 'plant':
        targets = [.067, .054, .048, .048] if lang == 'A' else [.069, .056, .052, .043]
        rates = calibrate(pages, lat, pfvocab, targets)
    sps = pour(pages, lat, pfvocab, rates, 'pour|' + name)
    obs, mean, sd, hits, p = perm_test(sps, DRAWS, 'T1463|' + name)
    return name, len(pages), place_tables(sps), obs, mean, sd, hits, p, rates


def side_table(path, lang, keep_braces, benched):
    pages = qualify(load(path, keep_braces), lang, 2)
    res = {}
    for side in 'rv':
        v = [share(heads_of(p)[0], benched) for p in pages if p['side'] == side]
        res[side] = (len(v), sum(v) / len(v))
    return res


def fmt(x, d=3):
    return '-' if x is None else ('%.*f' % (d, x))


def main():
    os.makedirs(OUT, exist_ok=True)
    zl = os.path.join(IVTFF, 'ZL3b-n.txt')
    it = os.path.join(IVTFF, 'IT2a-n.txt')
    texts = [('ZL', zl), ('IT2a', it)]
    jobs = []
    for tn, tp in texts:
        for lang in 'AB':
            for keep in (False, True):
                jobs.append(('V', ('%s|%s|%s' % (tn, lang, 'keep' if keep else 'del'), tp, lang, keep, True)))
    for lang in 'AB':
        for kind in ('latin', 'plant'):
            jobs.append(('L', ('%s|%s' % (kind, lang), zl, lang, kind)))
    with Pool(4) as pool:
        res = pool.map(run_job, jobs, chunksize=1)

    rows = []
    for (kind, a), r in zip(jobs, res):
        name, npages, tabs, obs, mean, sd, hits, p = r[:8]
        cells = ' / '.join('%s (%d)' % (fmt(m), n) for m, n in tabs)
        rows.append([name, npages, obs, '%.3f' % mean, '%.2f' % sd, hits, DRAWS, '%.5f' % p, cells,
                     '' if kind == 'V' or r[8] is None else ' '.join('%.2f' % x for x in r[8])])
    with open(os.path.join(OUT, 'counts.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['cell', 'pages', 'K', 'null_mean', 'null_sd', 'hits_le_K', 'draws', 'p_fade',
                    'share_by_place_0_1_2_3_4plus(n)', 'plant_rates'])
        w.writerows(rows)

    # variants without draws: heads kinds, benched on/off, braces
    with open(os.path.join(OUT, 'variants.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['text', 'layout', 'paragraph_mode', 'braces', 'benched_counted', 'pages_3plus', 'pages_2plus',
                    'K_obs', 'share_by_place(n)'])
        for tn, tp in texts:
            for lang in 'AB':
              for mode in ('loose', 'orphan', 'strict'):
                for keep in (False, True):
                    for ben in (True, False):
                        allp = load(tp, keep, mode)
                        pages = qualify(allp, lang, 3)
                        sps = [[share(h, ben) for h in heads_of(p)] for p in pages]
                        k = sum(kstat(sp[1:]) for sp in sps)
                        cells = ' / '.join('%s (%d)' % (fmt(m), n) for m, n in place_tables(sps))
                        w.writerow([tn, lang, mode, 'kept' if keep else 'deleted', ben, len(pages), len(qualify(allp, lang, 2)), k, cells])
    with open(os.path.join(OUT, 'sides.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['text', 'layout', 'braces', 'side', 'pages_2plus_heads', 'page_head_pf_share'])
        for tn, tp in texts:
            for lang in 'AB':
                for keep in (False, True):
                    t = side_table(tp, lang, keep, True)
                    for side in 'rv':
                        w.writerow([tn, lang, 'kept' if keep else 'deleted',
                                    'recto' if side == 'r' else 'verso', t[side][0], '%.3f' % t[side][1]])


def run_job(job):
    kind, a = job
    return voynich_cell(a) if kind == 'V' else latin_cell(a)


if __name__ == '__main__':
    main()
