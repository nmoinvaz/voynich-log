"""T1354 step 2: recount under the reviewed code's conventions (paragraph loci only, [a-z]+ words).
Written after counts_first.csv existed. Own code, standard library only."""
import math, random, re, sys
from collections import Counter

SRC, OUT = sys.argv[1], sys.argv[2]
lang, hdr, by = {}, {}, {}
for raw in open(SRC, encoding='utf-8'):
    h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
    if h:
        hdr[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
        L = re.search(r'\$L=([AB])', raw)
        if L: lang[h[1]] = L[1]
        continue
    m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
    if not m: continue
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
    t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
    w = [x for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
    if w and lang.get(m[1]) == 'B':
        by.setdefault(m[1], []).extend(w)

g2 = [p for p in by if hdr[p].get('H') == '2']
g3 = [p for p in by if hdr[p].get('H') == '3']

def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); d = 0.0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2

pc = {p: Counter(by[p]) for p in by}
def score(a, b):
    ca, cb = Counter(), Counter()
    for p in a: ca.update(pc[p])
    for p in b: cb.update(pc[p])
    return js(ca, cb)

real = score(g2, g3)
secs = lambda g: ' '.join(f'{k}:{v}' for k, v in sorted(Counter(hdr[x].get('I') for x in g).items()))
out = [f'pages_B_with_paragraph_words,{len(by)}', f'hand2_pages,{len(g2)}', f'hand3_pages,{len(g3)}',
       f'hand2_sections,{secs(g2)}', f'hand3_sections,{secs(g3)}',
       f'tokens,{sum(len(v) for v in by.values())}', f'JS,{real:.6f}']
for label, draws, seed in (('own200', 200, 1354), ('own20000', 20000, 13540), ('seed5_200', 200, 5)):
    pool = g2 + g3; rnd = random.Random(seed); null = []
    for _ in range(draws):
        rnd.shuffle(pool); null.append(score(pool[:len(g2)], pool[len(g2):]))
    mean = sum(null) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (draws - 1))
    p = (1 + sum(x >= real for x in null)) / (draws + 1)
    out.append(f'{label},draws={draws},null_mean={mean:.6f},null_sd={sd:.6f},p={p:.6f}')
open(OUT, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
