"""T1538 recount of T560: parse ZL3b, rebuild rings, non-ring label runs and arms."""
import re
from itertools import groupby

PAGE = re.compile(r'^<(f[^.,>]+)>\s*(<!(.*)>)?')
LOCUS = re.compile(r'^<(f[^.,>]+)\.([^,>]+),(.)([^;>]*)(?:;[^>]*)?>\s*(.*)$')
CLOCK = re.compile(r'^<!(\d\d):(\d\d)>')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
RULES = ('R1', 'R2', 'R3', 'R4', 'R5', 'R6')
SETS = ('ALL', 'noP', 'A', 'B', 'C', 'H', 'P', 'T', 'Z')


def read(path, skip_marks=''):
    pages, meta = [], {}
    with open(path, encoding='utf-8', errors='replace') as fh:
        for no, line in enumerate(fh, 1):
            line = line.rstrip('\r\n')
            if line.startswith('#'):
                continue
            m = LOCUS.match(line)
            if m:
                if m[3] in skip_marks:
                    continue
                pages[-1][1].append(dict(page=m[1], num=m[2], mark=m[3], type=m[4],
                                         text=m[5].strip(), line=no))
                continue
            m = PAGE.match(line)
            if m:
                meta[m[1]] = dict(re.findall(r'\$(\w)=(\w)', m[3] or ''))
                pages.append((m[1], []))
    return pages, meta


def clean(text, braces='keep'):
    """Words of a locus; braces='drop' deletes {...} with its letters."""
    s = text.replace('<->', ' ')
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', s)
    s = re.sub(r'\{[^}]*\}', '', s) if braces == 'drop' else s.replace('{', '').replace('}', '')
    return [w for w in re.split(r'[.,\s]+', s) if w]


def glen(words):
    """Glyph count, or None for an unreadable label."""
    s = ''.join(words)
    if not re.fullmatch(r'[a-z]+', s):
        return None
    return sum(len(GLYPH.findall(w)) for w in words)


def rings(pages, mode='all_clocked'):
    out = []
    for page, loci in pages:
        grps = []
        for l in loci:
            prev = grps[-1][-1] if grps else None
            split = prev is None or prev['type'] != l['type'] or (l['type'][0] == 'L' and l['mark'] == '@')
            if split or (mode == 'clock_breaks' and not (CLOCK.match(l['text']) and CLOCK.match(prev['text']))):
                grps.append([])
            grps[-1].append(l)
        for grp in grps:
            if grp[0]['type'][0] in 'LR' and len(grp) >= 4 and all(CLOCK.match(l['text']) for l in grp):
                out.append(grp)
    return out


def runs(pages, ring_lines, rule, ring_breaks=None):
    """Runs of any length of non-ring label loci, per page, under rule R1 to R6."""
    out = []
    for page, loci in pages:
        def is_label(l):
            return l['type'].startswith('L') and l['line'] not in ring_lines
        if rule == 'R1':
            for k, grp in groupby(loci, lambda l: l['type'] if is_label(l) else None):
                if k:
                    out.append(list(grp))
            continue
        labels = [l for l in loci if is_label(l)]
        if rule == 'R4':
            for t in dict.fromkeys(l['type'] for l in labels):
                out.append([l for l in labels if l['type'] == t])
            continue
        cur = []
        for l in labels:
            split = cur and ((rule in ('R2', 'R5') and l['type'] != cur[-1]['type'])
                             or (rule in ('R5', 'R6') and l['mark'] == '@'))
            if split:
                out.append(cur)
                cur = []
            cur.append(l)
        if cur:
            out.append(cur)
    return out


def load(path, braces='keep', ring_mode='all_clocked', skip_marks=''):
    pages, meta = read(path, skip_marks)
    for _, loci in pages:
        for l in loci:
            l['len'] = glen(clean(l['text'], braces))
    rg = rings(pages, ring_mode)
    ring_lines = {l['line'] for r in rg for l in r}
    return pages, meta, rg, ring_lines


def arms(pages, meta, ring_lines):
    """Arm name -> list of runs of 4+."""
    out = {}
    for rule in RULES:
        base = [r for r in runs(pages, ring_lines, rule) if len(r) >= 4]
        for s in SETS:
            def keep(r):
                sec = meta[r[0]['page']].get('I')
                return s == 'ALL' or (sec != 'P' if s == 'noP' else sec == s)
            out[f'{rule}-{s}'] = [r for r in base if keep(r)]
    return out


def arm_row(rs):
    return (len(rs), sum(map(len, rs)), sum(l['len'] is None for r in rs for l in r),
            len({r[0]['page'] for r in rs}), max(map(len, rs), default=0))
