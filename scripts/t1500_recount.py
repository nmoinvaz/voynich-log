"""T1500: page-turn overlap, exact types and one-edit variant types (blind pass).
Usage: t1500_recount.py ZL.txt Latin.xml timm.txt OUT.json"""
import json, random, re, statistics, sys
import xml.etree.ElementTree as ET

DRAWS, SEED, MINW = 200, 1500, 20


def voynich(path):
    pages, meta, open_para = [], {}, False
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        if line.startswith('#'):
            continue
        head = re.match(r'<(f[^.>]+)>\s*(.*)', line)
        if head:
            meta = dict(re.findall(r'\$(\w)=(\w+)', head.group(2)))
            pages.append({'lang': meta.get('L'), 'key': (meta.get('I'), meta.get('H')), 'paras': []})
            open_para = False
            continue
        loc = re.match(r'<[^,>]+,[@+*=&~/!]P\w?[^>]*>\s*(.*)', line)
        if not loc:
            continue
        text = loc.group(1)
        end = '<$>' in text
        text = re.sub(r'<[^>]*>', ' ', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        text = text.replace('{', '').replace('}', '')
        words = [w for w in re.split(r'[.,\s]+', text) if re.fullmatch(r'[A-Za-z]+', w)]
        if not open_para:
            pages[-1]['paras'].append([])
            open_para = True
        pages[-1]['paras'][-1] += words
        if end:
            open_para = False
    return pages


def latin(path):
    pages = []
    for book in ET.parse(path).iter('div'):
        if book.get('type') != 'book':
            continue
        for ch in book.iter('div'):
            if ch.get('type') != 'chapter':
                continue
            paras = [re.findall(r'[^\W\d_]+', ''.join(s.itertext()).lower()) for s in ch.iter('seg')]
            pages.append({'key': book.get('id'), 'paras': paras})
    return pages


def timm(path):
    lines = [l.split() for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')]
    pages = []
    for i in range(0, len(lines), 29):
        paras = []
        for j, l in enumerate(lines[i:i + 29]):
            if j == 0 or l[0][0] in 'pf':
                paras.append([])
            paras[-1] += l
        pages.append({'key': 0, 'paras': paras})
    return pages


def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def count(pages, lang=None):
    ok = lambda i: lang is None or pages[i]['lang'] == lang
    sets = [(frozenset(p['paras'][0]), frozenset(p['paras'][-1])) if p['paras'] else None for p in pages]
    long_first = [bool(p['paras']) and len(p['paras'][0]) >= MINW for p in pages]
    long_last = [bool(p['paras']) and len(p['paras'][-1]) >= MINW for p in pages]
    turns = [i for i in range(len(pages) - 1)
             if ok(i) and ok(i + 1) and long_last[i] and long_first[i + 1]]
    cache = {}

    def pair(i, j):
        if (i, j) not in cache:
            a, b = sets[i][1], sets[j][0]
            cache[i, j] = (len(a & b), sum(1 for t in b - a if any(one_edit(t, u) for u in a)))
        return cache[i, j]

    strata = {}
    for j, p in enumerate(pages):
        if ok(j) and long_first[j]:
            strata.setdefault(p['key'], []).append(j)
    pools = [[j for j in strata[pages[i + 1]['key']] if abs(j - i) > 1] for i in turns]
    used = [(i, pool) for i, pool in zip(turns, pools) if pool]
    rng = random.Random(SEED)
    obs = [sum(pair(i, i + 1)[k] for i in turns) for k in (0, 1)]
    null = [[], []]
    for _ in range(DRAWS):
        s = [0, 0]
        for i, pool in used:
            e, v = pair(i, rng.choice(pool))
            s[0] += e
            s[1] += v
        null[0].append(s[0])
        null[1].append(s[1])
    out = {'turns': len(turns), 'turns_without_null': len(turns) - len(used)}
    for k, name in enumerate(('exact', 'variant')):
        m, sd = statistics.mean(null[k]), statistics.stdev(null[k])
        out[name] = {'obs': obs[k], 'null': m, 'sd': sd, 'excess': obs[k] / m - 1, 'z': (obs[k] - m) / sd}
    e, v = out['exact'], out['variant']
    if v['z'] >= 3 and v['excess'] >= e['excess']:
        out['reading'] = 'copying'
    elif e['z'] >= 3 and v['excess'] < e['excess'] / 2:
        out['reading'] = 'topical'
    else:
        out['reading'] = 'unclear'
    return out


def main():
    ivtff, bible, gen, dest = sys.argv[1:]
    v = voynich(ivtff)
    res = {'latin': count(latin(bible)), 'timm': count(timm(gen)),
           'voynich_a': count(v, 'A'), 'voynich_b': count(v, 'B')}
    with open(dest, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(res, sort_keys=True))


if __name__ == '__main__':
    main()
