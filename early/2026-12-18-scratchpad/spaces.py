# Part 1: how much a space tells you beyond its neighbouring glyphs (train on even lines, score odd lines).
# Part 2: glyph-stream entropy with spaces removed, Voynich vs Latin vs base-60 tables in letter numerals.
import re, sys, math, collections, random
from fractions import Fraction as F

def voynich_lines(path):
    out = []
    for line in open(path, encoding='latin-1'):
        if not line.startswith('<f'): continue
        b = line.split('>', 1)[1]
        b = re.sub(r'\{[^}]*\}|<[^>]*>', '', b)
        b = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', b)
        if re.search(r'[?*@]', b): continue  # skip lines with unreadable or rare glyphs
        b = re.sub(r'[.,]+', ' ', b)  # firm and uncertain spaces both count as spaces
        b = re.sub(r'[^a-z ]', '', b).strip()
        if len(b) > 3: out.append(b)
    return out

def latin_lines(path, nchars):
    t = ' '.join(re.findall(r'[a-z]+', open(path, encoding='utf-8').read().lower()))[:nchars]
    ws = t.split(); return [' '.join(ws[i:i+8]) for i in range(0, len(ws), 8)]

def gaps(line):  # (left two glyphs, right glyph) -> was there a space
    g = line.replace(' ', ''); sp = set(); k = 0
    for c in line:
        if c == ' ': sp.add(k)
        else: k += 1
    return [((g[max(0,i-2):i], g[i]), i in sp) for i in range(1, len(g))]

def space_info(lines, label):
    tr = collections.defaultdict(lambda: [0.5, 0.5]); base = [0, 0]
    for i, l in enumerate(lines):
        if i % 2 == 0:
            for f, s in gaps(l): tr[f][s] += 1; base[s] += 1
    p = base[1] / sum(base)
    ll = ll0 = right = n = 0
    for i, l in enumerate(lines):
        if i % 2 == 1:
            for f, s in gaps(l):
                a, b = tr[f]; q = b / (a + b)
                ll -= math.log2(q if s else 1 - q); ll0 -= math.log2(p if s else 1 - p)
                right += (q > 0.5) == s; n += 1
    print(f'| {label} | {100*p:.1f}% | {ll0/n:.3f} | {ll/n:.3f} | {100*(1-ll/ll0):.0f}% | {100*right/n:.1f}% |')

def Hk(s, k):  # entropy of the next glyph given the k-1 before it
    def H(c):
        n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
    if k == 1: return H(collections.Counter(s))
    return H(collections.Counter(s[i:i+k] for i in range(len(s)-k+1))) - H(collections.Counter(s[i:i+k-1] for i in range(len(s)-k+2)))

def digits60(x, places):
    ip = int(x); fr = x - ip; d = [ip % 60]
    for _ in range(places): fr *= 60; d.append(int(fr)); fr -= int(fr)
    return d
UNIT = 'abcdefghi'; TENS = 'klmnpqrst'
def abjad(d): return 'o' if d == 0 else (TENS[d//10-1] if d >= 10 else '') + (UNIT[d%10-1] if d%10 else '')
def motion(step):
    x = F(0); day = 0
    while True:
        day += 1; x = (x + step) % 360
        yield [day % 60, day // 60 % 60, int(x) // 60, int(x) % 60] + digits60(x - int(x), 4)[1:]
def sine():
    for k in range(1, 5401):
        a = k / 60; v = F(round(60 * math.sin(math.radians(a)) * 60**3), 60**3)
        yield [int(a), k % 60] + digits60(v, 2)
def table_stream(rows, n):
    s = ''
    for r in rows:
        s += ''.join(abjad(d) for d in r)
        if len(s) >= n: return s[:n]
    return s

V = voynich_lines(sys.argv[1]); nV = sum(len(l.replace(' ', '')) for l in V)
L = latin_lines(sys.argv[2], int(nV * 1.2))
random.seed(1)
def shuffled_spaces(lines):  # same glyphs, same number of spaces per line, placed at random gaps
    out = []
    for l in lines:
        g = l.replace(' ', ''); k = l.count(' ')
        pos = set(random.sample(range(1, len(g)), min(k, len(g)-1)))
        out.append(''.join((' ' if i in pos else '') + c for i, c in enumerate(g)))
    return out
print('Part 1 · does a space add information beyond the glyphs beside it? (held-out odd lines)\n')
print('| Text | Gaps that are spaces | Bits per gap, no context | Bits per gap, given 2 glyphs left + 1 right | Uncertainty removed | Spaces guessed right |')
print('|---|---:|---:|---:|---:|---:|')
space_info(V, 'Voynich ZL'); space_info(L, 'Latin (Apuleius)'); space_info(shuffled_spaces(V), 'Voynich, spaces moved at random')

N = 150000
vs = ''.join(l.replace(' ', '') for l in V)[:N]; ls = ''.join(l.replace(' ', '') for l in L)[:N]
print(f'\nPart 2 · glyph stream with spaces removed, {N:,} glyphs each\n')
print('| Text | Distinct glyphs | H1 | H2 | H3 |'); print('|---|---:|---:|---:|---:|')
for label, s in (('Voynich ZL', vs), ('Latin (Apuleius)', ls),
                 ('Sun mean motion, letter numerals', table_stream(motion(F(59,60)+F(8,3600)+F(19,60**3)+F(37,60**4)), N)),
                 ('Moon mean motion, letter numerals', table_stream(motion(F(13)+F(10,60)+F(35,3600)+F(1,60**3)+F(15,60**4)), N)),
                 ('Sine table, letter numerals', table_stream(sine(), N))):
    print(f'| {label} ({len(s):,}) | {len(set(s))} | {Hk(s,1):.2f} | {Hk(s,2):.2f} | {Hk(s,3):.2f} |')
