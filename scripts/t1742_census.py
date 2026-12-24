"""T1742: independent recount of T153's odd-spelling census.

usage: python3 -B t1742_census.py IVTFF_DIR OUT_DIR [--variant NAME ...]

Reads ZL3b-n.txt and IT2a-n.txt only. Standard library only. Deterministic.
"""
import csv
import difflib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

LOCUS = re.compile(r'<(f[0-9a-z]+)\.(\d+)([a-z]*),([@+*=&])(\w+)>\s+(.*)$')
PAGE = re.compile(r'<(f[0-9a-z]+)>\s+<!(.*)>')
UNITS = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')


def read_file(path):
    lines = []
    lang = {}
    page = None
    for ln in open(path, encoding='latin-1'):
        ln = ln.rstrip('\n')
        m = PAGE.match(ln)
        if m:
            page = m.group(1)
            lm = re.search(r'\$L=(\w)', m.group(2))
            lang[page] = lm.group(1) if lm else None
            continue
        if ln.startswith('#') or not ln.strip():
            continue
        m = LOCUS.match(ln)
        if m:
            f, n, sub, mark, kind, text = m.groups()
            lines.append((f, f + '.' + n + sub, kind, text))
    return lines, lang


def strip_markup(t):
    t = re.sub(r'<![^>]*>', '', t)
    return t.replace('<%>', '').replace('<$>', '').replace('<->', '').replace('<~>', '')


def tokens_zl(text, lig='del'):
    """Return list of dicts {raw, word, alt, lig, rare, space}."""
    t = strip_markup(text)
    pieces = []
    cur = ''
    pre = []  # separator before each piece
    sep = ''
    for ch in t:
        if ch in '.,':
            if cur:
                pieces.append((sep, cur))
                cur = ''
                sep = ch
            else:
                sep = sep + ch if sep else ch
        else:
            cur += ch
    if cur:
        pieces.append((sep, cur))
    out = []
    for i, (sp, raw) in enumerate(pieces):
        nxt = pieces[i + 1][0] if i + 1 < len(pieces) else ''
        w = re.sub(r'\[([^:\]]*):([^\]]*)\]', r'\1', raw)
        has_lig = '{' in raw
        if lig == 'del':
            w = re.sub(r'\{[^}]*\}', '', w)
        else:
            w = re.sub(r'[{}]', '', w)
        has_rare = bool(re.search(r'@\d+;', raw))
        w = re.sub(r'@\d+;', '?', w)
        out.append(dict(raw=raw, word=w, alt='[' in raw, lig=has_lig, rare=has_rare,
                        space=(',' in sp) or (',' in nxt)))
    return out


def tokens_it(text):
    t = strip_markup(text)
    t = re.sub(r'@\d+;', '?', t)
    return [w for w in re.split(r'[.,]+', t) if w]


def norm(w):
    return w.replace("'", '')


def glyphs(w):
    out = []
    i = 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(w[i])
            i += 1
    return out


def align(zl, it):
    """Per ZL word: True when IT differs. Second value: split differs."""
    a = [norm(w) for w in zl]
    b = [norm(w) for w in it]
    split = len(a) != len(b)
    if not split:
        return [x != y for x, y in zip(a, b)], False
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    hit = [False] * len(a)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            hit[blk.a + k] = True
    return [not h for h in hit], True


class Bigram:
    def __init__(self, words, k=0.5):
        self.c = Counter()
        self.t = Counter()
        self.k = k
        syms = set(['$'])
        for w in words:
            g = ['^'] + glyphs(w) + ['$']
            for x, y in zip(g, g[1:]):
                self.c[(x, y)] += 1
                self.t[x] += 1
            syms.update(g[1:])
        self.V = len(syms)

    def bits_per_glyph(self, w):
        g = ['^'] + glyphs(w) + ['$']
        b = 0.0
        for x, y in zip(g, g[1:]):
            b -= math.log2((self.c[(x, y)] + self.k) / (self.t[x] + self.k * self.V))
        return b / max(1, len(g) - 2)


def build(ivtff, lig='del', kinds_prefix='P'):
    zl, zl_lang = read_file(os.path.join(ivtff, 'ZL3b-n.txt'))
    it, _ = read_file(os.path.join(ivtff, 'IT2a-n.txt'))
    itmap = {}
    for f, loc, kind, text in it:
        itmap[loc] = tokens_it(text)
    words = []
    nlines = 0
    skipped = 0
    for f, loc, kind, text in zl:
        if not kind.startswith(kinds_prefix):
            continue
        nlines += 1
        toks = [t for t in tokens_zl(text, lig) if t['word']]
        if loc not in itmap:
            skipped += 1
            itw = []
        else:
            itw = itmap[loc]
        diff, split = align([t['word'] for t in toks], itw)
        for i, t in enumerate(toks):
            t.update(page=f, locus=loc, idx=len(words), it_diff=diff[i], split=split,
                     lang=zl_lang.get(f))
            words.append(t)
    return words, nlines, skipped


def score(words, variant):
    lang_of = lambda w: w['lang'] if w['lang'] in ('A', 'B') else 'B'
    if variant == 'AB':
        tabs = {L: Bigram([w['word'] for w in words if lang_of(w) == L]) for L in 'AB'}
        for w in words:
            w['bpg'] = tabs[lang_of(w)].bits_per_glyph(w['word'])
    elif variant == 'pooled':
        tab = Bigram([w['word'] for w in words])
        for w in words:
            w['bpg'] = tab.bits_per_glyph(w['word'])
    elif variant == 'Ball':
        tab = Bigram([w['word'] for w in words if lang_of(w) == 'B'])
        for w in words:
            w['bpg'] = tab.bits_per_glyph(w['word'])
    else:
        raise SystemExit('variant?')
    mean = sum(w['bpg'] for w in words) / len(words)
    for w in words:
        w['score'] = w['bpg'] - mean


def census(words, frac=0.05):
    n = len(words)
    k = math.ceil(frac * n)
    order = sorted(words, key=lambda w: (-w['score'], w['word'], w['idx']))
    odd = set(w['idx'] for w in order[:k])
    thr = order[k - 1]['score']
    flags = ('alt', 'lig', 'rare', 'space', 'it_diff', 'split')
    res = {'n': n, 'n_odd': k, 'thr': thr}
    for fl in flags + ('any',):
        a = b = 0
        for w in words:
            v = any(w[x] for x in flags if x != 'split' or True) if fl == 'any' else w[fl]
            if w['idx'] in odd:
                a += v
            else:
                b += v
        res[fl] = (a, k, b, n - k)
    return res


def pct(h, n):
    return 100.0 * h / n


def fmt(h, n):
    return '%.1f' % pct(h, n)


NAMES = [('alt', 'alternative reading'), ('lig', 'ligature or odd glyph dropped'),
         ('rare', 'rare glyph code'), ('space', 'uncertain space next to it'),
         ('it_diff', 'IT reads it differently'), ('split', 'IT splits the line differently'),
         ('any', 'any flag')]


def table(res):
    rows = ['| Flag | Odd words | Other words |', '|---|---:|---:|']
    for key, name in NAMES:
        a, na, b, nb = res[key]
        rows.append('| %s | %s%% (%d/%d) | %s%% (%d/%d) |' % (name, fmt(a, na), a, na, fmt(b, nb), b, nb))
    return '\n'.join(rows)


def main():
    argv = sys.argv[1:]
    ivtff, out = argv[0], argv[1]
    variants = argv[argv.index('--variant') + 1:] if '--variant' in argv else ['AB']
    lig = 'keep' if '--keep' in argv else 'del'
    os.makedirs(out, exist_ok=True)
    words, nlines, skipped = build(ivtff, lig)
    summary = {'lines': nlines, 'skipped_lines': skipped, 'words': len(words), 'lig': lig}
    text = ['lines %d skipped %d words %d lig=%s' % (nlines, skipped, len(words), lig)]
    for v in variants:
        score(words, v)
        r = census(words)
        summary[v] = {k: (list(x) if isinstance(x, tuple) else x) for k, x in r.items()}
        text.append('\n## scorer %s: odd = top 5%% (%d words), threshold %+.2f\n' % (v, r['n_odd'], r['thr']))
        text.append(table(r))
    open(os.path.join(out, 'census_%s.md' % ('_'.join(variants) + '_' + lig)), 'w').write('\n'.join(text) + '\n')
    json.dump(summary, open(os.path.join(out, 'census_%s.json' % ('_'.join(variants) + '_' + lig)), 'w'),
              indent=1, sort_keys=True)
    print('\n'.join(text))


if __name__ == '__main__':
    main()
