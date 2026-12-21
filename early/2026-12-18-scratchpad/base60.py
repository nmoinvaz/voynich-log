# Compare Voynich word statistics with sexagesimal tables written in medieval styles and with Latin prose.
# Decision rule fixed before running: Voynich is "table-like" only if its top-10 share and H2 sit inside
# the range of the table controls and outside the Latin control.
import re, sys, math, collections
from fractions import Fraction as F

def H(c):
    n = sum(c.values()); return -sum(k/n*math.log2(k/n) for k in c.values())

def stats(words, label):
    cnt = collections.Counter(words); n = len(words)
    glyphs = [g for w in words for g in w]
    h1 = H(collections.Counter(glyphs))
    pairs = collections.Counter(p for w in words for p in zip(w, w[1:]))
    h2 = H(pairs) - h1 if pairs else 0.0
    top10 = sum(k for _, k in cnt.most_common(10)) / n
    top60 = sum(k for _, k in cnt.most_common(60)) / n
    hap = sum(1 for k in cnt.values() if k == 1) / len(cnt)
    rep = sum(1 for a, b in zip(words, words[1:]) if a == b) / n
    L = sum(map(len, words)) / n
    print(f'| {label} | {n:,} | {len(cnt):,} | {100*hap:.0f}% | {100*top10:.1f}% | {100*top60:.1f}% | {L:.1f} | {len(set(glyphs))} | {h1:.2f} | {h2:.2f} | {100*rep:.2f}% |')

def voynich(path):
    out = []
    for line in open(path, encoding='latin-1'):
        if not line.startswith('<f'): continue
        b = line.split('>', 1)[1]
        b = re.sub(r'\{[^}]*\}|<[^>]*>', '', b)
        b = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', b)  # keep first reading of alternates
        for w in re.split(r'[.,\s=\-!]+', b):
            if w and re.fullmatch(r'[a-z]+', w): out.append(w)
    return out

def latin(path, n):
    return re.findall(r'[a-z]+', open(path, encoding='utf-8').read().lower())[:n]

def digits60(x, places):  # sexagesimal digits of a Fraction: integer part then fractional places
    ip = int(x); fr = x - ip; d = [ip % 60]
    for _ in range(places): fr *= 60; d.append(int(fr)); fr -= int(fr)
    return d

# Alfonsine-style mean motion of the sun, 0;59,8,19,37 degrees a day, kept in 60-degree signs
step = F(59,60) + F(8,3600) + F(19,60**3) + F(37,60**4)
def mean_motion_rows():
    x = F(0); day = 0
    while True:
        day += 1; x = (x + step) % 360
        yield [day % 60, day // 60 % 60] + [int(x) // 60, int(x) % 60] + digits60(x - int(x), 4)[1:]
# Ptolemy-style table with radius 60: angle in degrees and minutes, then value in parts, minutes, seconds
def sine_rows():
    k = 0
    while k < 5400:  # one pass, 0;1 to 90;0 degrees
        k += 1; a = k / 60
        v = F(round(60 * math.sin(math.radians(a)) * 60**3), 60**3)
        yield [int(a), round((a % 1) * 60) % 60] + digits60(v, 2)

UNIT = 'abcdefghi'; TENS = 'klmnpqrst'  # tens letters 10..90, as in Greek and Arabic numerals
def abjad(d):  # Greek or Arabic letter numerals: tens letter then units letter, zero as its own sign
    return 'o' if d == 0 else (TENS[d//10 - 1] if d >= 10 else '') + (UNIT[d % 10 - 1] if d % 10 else '')
def sym60(d): return chr(0x4e00 + d)  # one distinct sign per digit 0..59
def tally(d): return 'z' if d == 0 else 'u' * (d // 10) + 'i' * (d % 10)  # Babylonian-style chevrons and wedges

def build(rows, fmt, whole, n):
    out = []
    for r in rows:
        if whole: out += [''.join(fmt(d) for d in r[:2]), ''.join(fmt(d) for d in r[2:])]
        else: out += [fmt(d) for d in r]
        if len(out) >= n: return out[:n]
    return out

V = voynich(sys.argv[1]); N = len(V)
print(f'Equal sample: {N:,} words each\n')
print('| Text | Words | Word types | Types seen once | Top 10 words | Top 60 words | Glyphs per word | Distinct glyphs | H1 | H2 | Same word twice |')
print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
stats(V, 'Voynich ZL')
stats(latin(sys.argv[2], N), 'Latin prose (Apuleius)')
step_moon = F(13) + F(10,60) + F(35,3600) + F(1,60**3) + F(15,60**4)
def moon_rows():
    x = F(0); day = 0
    while True:
        day += 1; x = (x + step_moon) % 360
        yield [day % 60, day // 60 % 60] + [int(x) // 60, int(x) % 60] + digits60(x - int(x), 4)[1:]
for name, gen in (('sun mean motion', mean_motion_rows), ('moon mean motion', moon_rows), ('sine table', sine_rows)):
    for fname, fmt in (('one sign per digit', sym60), ('letter numerals', abjad), ('wedge tallies', tally)):
        for whole in (False, True):
            stats(build(gen(), fmt, whole, N), f'{name}, {fname}, {"whole number" if whole else "digit"} = word')
