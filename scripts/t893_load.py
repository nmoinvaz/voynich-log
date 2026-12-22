"""T893 own IVTFF loader for the paragraph-foot recount (stdlib only)."""
import re, hashlib
from collections import OrderedDict

HDR = re.compile(r'^<(f[^>.,]*)>\s*(<!\s*(.*?)>)?\s*$')
LINE = re.compile(r'^<(f[^>,]*?)\.(\d+)[^>,]*,([^>]*)>\s*(.*)$')
LINE2 = re.compile(r'^<(f[^>,]*?)\.([^>,]*),([^>]*)>\s*(.*)$')

def load(path):
    """pages: OrderedDict page -> dict(vars=..., lines=[(key, loc, text)])"""
    pages = OrderedDict()
    cur = None
    for raw in open(path, encoding='utf-8', errors='replace'):
        raw = raw.rstrip('\n')
        if not raw.startswith('<f'):
            continue
        m = HDR.match(raw)
        if m:
            cur = m.group(1)
            v = dict(re.findall(r'\$(\w)=(\S+)', m.group(3) or ''))
            pages[cur] = dict(vars=v, lines=[])
            continue
        m = LINE2.match(raw)
        if m and cur is not None:
            pg, ln, loc, txt = m.groups()
            pages[pg]['lines'].append((pg + '.' + ln, loc, txt))
    return pages

def plines(page):
    return [(k, t) for k, loc, t in page['lines'] if loc[1:2] == 'P']
