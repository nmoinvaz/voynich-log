"""Blind recount of the chant repeat screen: exact shuffle expectation, sd from 200 shuffles."""
import csv, json, os, random, re, sys
from collections import Counter
from operator import eq

DL = os.path.expanduser('~/Source/voynich-log/dl')
PAGE, CAP, LAGS, DRAWS = 300, 600_000, range(1, 11), 200

PITCH = {c: c for c in '89abcdefghjklmnopqrs'}
PITCH.update(zip('()ABCDEFGHJKLMNOPQRS', '98abcdefghjklmnopqrs'))


def chants():
    csv.field_size_limit(10 ** 8)
    with open(f'{DL}/cantus/csv/chant.csv', newline='', encoding='utf-8') as f:
        rows = [(r['source_id'], r['folio'], float(r['sequence'] or 0), i, r['volpiano'])
                for i, r in enumerate(csv.DictReader(f)) if r['volpiano']]
    rows.sort(key=lambda r: r[:4])
    return [r[4] for r in rows]


def code_chants(texts):
    out = {k: [] for k in ('word', 'word_m', 'neume', 'neume_m')}
    for v in texts:
        words = [[[''.join(PITCH[c] for c in n if c in PITCH) for n in s.split('-')]
                  for s in w.split('--')] for w in re.split('-{3,}', v)]
        prev = None
        for w in words:
            plain, merged = [], []
            for s in w:
                for n in s:
                    kept = []
                    for c in n:
                        if c != prev:
                            kept.append(c)
                        prev = c
                    kept = ''.join(kept)
                    if n:
                        out['neume'].append(n)
                        plain.append(n)
                    if kept:
                        out['neume_m'].append(kept)
                        merged.append(kept)
            if plain:
                out['word'].append(''.join(plain))
            if merged:
                out['word_m'].append(''.join(merged))
        if all(len(x) >= CAP for x in out.values()):
            break
    return {k: v[:CAP] for k, v in out.items()}


def voynich(keep_braces):
    out, lang = {'A': [], 'B': []}, None
    with open(f'{DL}/ivtff/ZL3b-n.txt', encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.rstrip('\n')
            head = re.match(r'<(f[^.>,]+)>', line)
            if head:
                m = re.search(r'\$L=(\w)', line)
                lang = m.group(1) if m else None
                continue
            m = re.match(r'<f[^>]*,[@+*=&~/!](\w)\w>\s*(.*)', line)
            if not m or m.group(1) != 'P' or lang not in out:
                continue
            t = re.sub(r'<!.*?>', '', m.group(2)).replace('<->', '.')
            t = re.sub(r'<.*?>', '', t)
            t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
            t = t.replace('{', '').replace('}', '') if keep_braces else re.sub(r'\{[^}]*\}', '', t)
            out[lang] += [w for w in re.split(r'[.,\s]+', t) if w and '?' not in w]
    return out


def expected(ids):
    num, den = [0.0] * 11, [0] * 11
    for a in range(0, len(ids), PAGE):
        p = ids[a:a + PAGE]
        n = len(p)
        if n < 2:
            continue
        q = sum(c * (c - 1) for c in Counter(p).values()) / (n * (n - 1))
        for k in LAGS:
            if n > k:
                num[k] += (n - k) * q
                den[k] += n - k
    return num


def observed(ids):
    out = [0] * 11
    for k in LAGS:
        total = sum(map(eq, ids, ids[k:]))
        for b in range(PAGE, len(ids), PAGE):
            total -= sum(map(eq, ids[b - k:b], ids[b:b + k]))
        out[k] = total
    return out


def three(obs, exp):
    r = [obs[k] / exp[k] for k in LAGS]
    return [r[0], r[1], sum(r[2:]) / 8]


def measure(units, seed):
    table = {}
    ids = [table.setdefault(u, len(table)) for u in units]
    exp = expected(ids)
    ratios = three(observed(ids), exp)
    rng, draws = random.Random(seed), []
    for _ in range(DRAWS):
        s = []
        for a in range(0, len(ids), PAGE):
            p = ids[a:a + PAGE]
            rng.shuffle(p)
            s += p
        # sd of the ratio when the denominator is one shuffle
        den = observed(s)
        draws.append(three(observed(ids), den) if all(den[1:]) else None)
    good = [d for d in draws if d]
    sd = []
    for j in range(3):
        m = sum(d[j] for d in good) / len(good)
        sd.append((sum((d[j] - m) ** 2 for d in good) / (len(good) - 1)) ** .5)
    return {'units': len(units), 'types': len(table), 'ratios': ratios, 'sd': sd,
            'draws_used': len(good)}


def main(outpath):
    texts = {}
    for keep, tag in ((True, ''), (False, '_nobrace')):
        for lang, words in voynich(keep).items():
            texts[f'voy_{lang}{tag}'] = words
    texts.update(code_chants(chants()))
    res = {name: measure(u, 1573) for name, u in texts.items()}
    for tag in ('', '_nobrace'):
        res['bar' + tag] = [0.85 * min(res['voy_A' + tag]['ratios'][j], res['voy_B' + tag]['ratios'][j])
                            for j in range(3)]
    with open(outpath, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    for k, v in sorted(res.items()):
        print(k, v if isinstance(v, list) else (v['units'], [round(x, 3) for x in v['ratios']],
              [round(x, 4) for x in v['sd']], v['draws_used']))


main(sys.argv[1])
