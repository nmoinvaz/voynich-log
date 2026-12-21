import re, sys, math, collections
txt = []
for line in open(sys.argv[1], encoding='latin-1'):
    if line.startswith('#') or not line.startswith('<f'): continue
    body = line.split('>', 1)[1] if '>' in line else ''
    body = re.sub(r'\{[^}]*\}|<[^>]*>|\[[^\]]*\]|@\d+;', '', body)  # drop comments, tags, alternates, rare codes
    txt.append(body.strip())
s = ''.join(txt)
letters = [c for c in s if c.isalpha()]
cnt = collections.Counter(letters)
n = sum(cnt.values())
print('total glyphs', n, 'distinct', len(cnt))
cum = 0
for i, (c, k) in enumerate(cnt.most_common(), 1):
    cum += k
    if i in (8, 16, 20, 24) or i == len(cnt): print(f'top {i:2d} cover {100*cum/n:5.1f}%')
H1 = -sum(k/n*math.log2(k/n) for k in cnt.values())
pairs = collections.Counter(zip(letters, letters[1:]))
m = sum(pairs.values())
H2 = -sum(k/m*math.log2(k/m) for k in pairs.values()) - H1
print(f'H1 {H1:.2f} bits/glyph  conditional H2 {H2:.2f} bits/glyph  (max for 16 symbols: 4.00)')
# hex test: do glyph pairs at even offsets inside words behave like bytes?
words = [w for w in re.split(r'[.,\s=\-!]+', s) if w.isalpha()]
lens = collections.Counter(len(w) for w in words)
odd = sum(k for L, k in lens.items() if L % 2) / sum(lens.values())
print(f'words {len(words)}  odd-length share {100*odd:.1f}%')
