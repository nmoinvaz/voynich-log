# Does a noisy real cipher separate from its own order-3 surrogate? Same search as noise.py.
import sys, re, random, collections
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
sys.path.insert(0, W)
import noise, common
T = common.texts(); SIGN = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
for c in (10, 30):
    src = T[f'noise{c}']['lines']; chains = collections.defaultdict(collections.Counter)
    for ws in src:
        s = '^^^' + '.'.join(''.join(w) for w in ws) + '$'
        for i in range(3, len(s)): chains[s[i-3:i]][s[i]] += 1
    rng = random.Random(c); sur = []
    while len(sur) < len(src):
        ctx, s = '^^^', ''
        while True:
            cc = chains[ctx]; ch = rng.choices(list(cc), weights=list(cc.values()))[0]
            if ch == '$' or len(s) > 300: break
            s += ch; ctx = ctx[1:] + ch
        ws = [SIGN.findall(w) for w in s.split('.') if w]
        if ws: sur.append(ws)
    k = int(len(sur) * 0.8); T[f'sur{c}'] = dict(lines=sur, split=['train'] * k + ['test'] * (len(sur) - k))
    b, _ = noise.run(f'sur{c}'); print(f'noise {c}%: noisy cipher {"4.72" if c == 10 else "6.50"} vs its surrogate {b:.2f}', flush=True)
