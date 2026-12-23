"""T1354: independent recount of T182 (B hands 2 and 3). Standard library only."""
import math, random, re, sys
from collections import Counter

SRC, OUT = sys.argv[1], sys.argv[2]

def parse(path):
    pages = {}
    cur = None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        m = re.match(r'<(f[^.>]+)>\s+<! (.*)>$', line)
        if m:
            d = dict(x.lstrip('$').split('=', 1) for x in m.group(2).split() if '=' in x)
            cur = pages[m.group(1)] = {'hdr': d, 'lines': [], 'line0': n}
            continue
        m = re.match(r'<(f[^.>]+)\.([^,>]+),([^>]*)>\s+(.*)$', line)
        if m and cur is not None and m.group(1) in pages:
            pages[m.group(1)]['lines'].append((n, m.group(3), m.group(4)))
    return pages

def tokens(text, alt='a', seps=r'[.,]'):
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):([^\]]*)\]', (lambda m: m.group(1) if alt == 'a' else m.group(2)), text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    return [t for t in re.split(seps, text) if t]

def page_counts(p, para_only=False, **kw):
    c = Counter()
    for n, loc, text in p['lines']:
        if para_only and not loc.endswith('P0') and not re.search(r'P\d', loc):
            continue
        c.update(tokens(text, **kw))
    return c

def js(a, b, na, nb, base):
    s = 0.0
    for w in set(a) | set(b):
        p = a.get(w, 0) / na
        q = b.get(w, 0) / nb
        m = (p + q) / 2
        if p: s += p * math.log(p / m) / 2
        if q: s += q * math.log(q / m) / 2
    return s / math.log(base) if base else s

def run(pc, h2, h3, draws, seed, base):
    def pool(keys):
        c = Counter()
        for k in keys: c.update(pc[k])
        return c, sum(c.values())
    a, na = pool(h2); b, nb = pool(h3)
    obs = js(a, b, na, nb, base)
    rng = random.Random(seed)
    allk = list(h2) + list(h3)
    nulls = []
    for _ in range(draws):
        rng.shuffle(allk)
        a, na = pool(allk[:len(h2)]); b, nb = pool(allk[len(h2):])
        nulls.append(js(a, b, na, nb, base))
    mean = sum(nulls) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in nulls) / (draws - 1))
    ge = sum(1 for x in nulls if x >= obs)
    return obs, mean, sd, (1 + ge) / (1 + draws), na + nb

pages = parse(SRC)
Bp = {k: v for k, v in pages.items() if v['hdr'].get('L') == 'B'}
h2 = sorted(k for k, v in Bp.items() if v['hdr'].get('H') == '2')
h3 = sorted(k for k, v in Bp.items() if v['hdr'].get('H') == '3')
sec2 = Counter(Bp[k]['hdr'].get('I') for k in h2)
sec3 = Counter(Bp[k]['hdr'].get('I') for k in h3)

out = []
out.append(f'pages_B,{len(Bp)}')
out.append(f'hand2_pages,{len(h2)}')
out.append(f'hand3_pages,{len(h3)}')
out.append('hand2_sections,' + ' '.join(f'{k}:{sec2[k]}' for k in sorted(sec2)))
out.append('hand3_sections,' + ' '.join(f'{k}:{sec3[k]}' for k in sorted(sec3)))
variants = [
    ('primary', dict(), 2),
    ('nats', dict(), math.e),
    ('para_only', dict(para_only=True), 2),
    ('split_dot_only', dict(seps=r'[.]'), 2),
    ('alt_b', dict(alt='b'), 2),
]
for name, kw, base in variants:
    pc = {k: page_counts(Bp[k], **kw) for k in h2 + h3}
    for draws, seed in ((200, 1354), (20000, 13540)):
        if name != 'primary' and draws == 20000: continue
        obs, mean, sd, p, ntok = run(pc, h2, h3, draws, seed, base)
        out.append(f'{name},draws={draws},tokens={ntok},JS={obs:.6f},null_mean={mean:.6f},null_sd={sd:.6f},p={p:.6f}')
open(OUT, 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
