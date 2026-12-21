# Hypothesis: letter index = rollovers * m + remainder; remainder = base sign, rollovers = count of accent strokes.
# Decision rule fixed before running. A parsing survives only if (1) every base sign with >=1% of tokens takes
# counts 1..qmax-1, (2) <=30 composite units cover 99%, (3) composite-stream H2 >= 3.1 bits (Latin 3.48).
import re, sys, math, collections
def H(c):
    n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def Hk(t, k):
    if k == 1: return H(collections.Counter(t))
    return H(collections.Counter(tuple(t[i:i+k]) for i in range(len(t)-k+1))) - H(collections.Counter(tuple(t[i:i+k-1]) for i in range(len(t)-k+2)))

def voynich_words(path):
    out = []
    for line in open(path, encoding='latin-1'):
        if not line.startswith('<f'): continue
        b = re.sub(r'\{[^}]*\}|<[^>]*>', '', line.split('>', 1)[1]); b = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', b)
        if re.search(r'[?*@]', b): continue
        out += [w for w in re.split(r'[^a-z]+', b) if w]
    return out
BENCH = r'cth|ckh|cph|cfh|ch|sh'
def parser(strokes):  # a run of one accent stroke attaches to the next base sign; a run with no base stands alone
    base = '[' + ''.join(c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in strokes) + ']'
    runs = '|'.join(f'{s}+' for s in strokes)
    return re.compile(f'(?:{runs})?(?:{BENCH}|{base})|{runs}')
def split(tok, strokes):  # composite -> (base sign, accent count)
    for s in strokes:
        m = re.match(f'({s}+)(.*)', tok)
        if m: return (m.group(2) or '(none)', len(m.group(1)), s)
    return (tok, 0, None)

def rectangle(words, rx, strokes, label, top=14):
    comp = [c for w in words for c in rx.findall(w)]
    by = collections.defaultdict(collections.Counter); tot = collections.Counter()
    for c in comp:
        b, q, _ = split(c, strokes); by[b][q] += 1; tot[b] += 1
    n = sum(tot.values()); qmax = max(q for b in by for q in by[b] if by[b][q] >= 20)
    print(f'\n{label}: share of each base sign carrying 0..{qmax} strokes (signs with >=1% of units)\n')
    print('| Base sign | Units | ' + ' | '.join(f'{q}' for q in range(qmax+1)) + ' |'); print('|---|---:|' + '---:|' * (qmax+1))
    holes = 0
    for b, k in tot.most_common():
        if k / n < 0.01: break
        cells = [by[b][q] / k for q in range(qmax+1)]
        holes += any(by[b][q] < 5 for q in range(1, qmax))
        print(f'| {b} | {k:,} | ' + ' | '.join(f'{100*x:.1f}%' if x else '·' for x in cells) + ' |')
    print(f'\nBase signs with a missing middle count (fewer than 5 cases at some count 1..{qmax-1}): {holes}')

def stream_stats(units, label, n=80000):
    u = units[:n]; c = collections.Counter(u); cov = 0; k99 = 0
    for _, v in c.most_common():
        cov += v; k99 += 1
        if cov >= 0.99 * len(u): break
    print(f'| {label} | {len(u):,} | {len(c)} | {k99} | {Hk(u,1):.2f} | {Hk(u,2):.2f} | {Hk(u,3):.2f} |')

V = voynich_words(sys.argv[1])
lat = re.findall(r'[a-z]+', open(sys.argv[2], encoding='utf-8').read().lower())
ALPHA = sorted(set(''.join(lat))); M = 6; REM = 'nrlmsd'
enc = lambda w: ''.join('i' * (ALPHA.index(ch) // M) + REM[ALPHA.index(ch) % M] for ch in w)
LE = [enc(w) for w in lat]
print(f'Control alphabet: {len(ALPHA)} letters ({"".join(ALPHA)}), m = {M}, so 0..{(len(ALPHA)-1)//M} strokes. Example: "{lat[0]} {lat[1]}" -> "{LE[0]} {LE[1]}"')

rectangle(LE, parser('i'), 'i', 'Control: Latin written in the scheme, read with i-runs as counts')
rectangle(V, parser('i'), 'i', 'Voynich, i-runs as counts')
rectangle(V, parser('e'), 'e', 'Voynich, e-runs as counts')

print('\nComposite streams (spaces removed)\n')
print('| Stream | Units | Types | Types for 99% | H1 | H2 | H3 |'); print('|---|---:|---:|---:|---:|---:|---:|')
stream_stats([ch for w in lat for ch in w], 'Latin letters')
stream_stats([ch for w in LE for ch in w], 'Control, raw strokes and signs')
stream_stats([c for w in LE for c in parser('i').findall(w)], 'Control, read back as composites')
stream_stats([ch for w in V for ch in w], 'Voynich, EVA letters')
stream_stats([c for w in V for c in parser('i').findall(w)], 'Voynich, i-runs as counts')
stream_stats([c for w in V for c in parser('e').findall(w)], 'Voynich, e-runs as counts')
stream_stats([c for w in V for c in parser('ie').findall(w)], 'Voynich, i-runs and e-runs as counts')
