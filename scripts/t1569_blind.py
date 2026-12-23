"""T1569 blind first pass: near-variant excess and bunching ratio, parse steps as in plan.md.
Usage: t1569_blind.py OUT_CSV
"""
import collections, csv, os, random, re, statistics, sys, xml.etree.ElementTree as ET

DL = os.path.expanduser('~/Source/voynich-log/dl')
TIMM = os.path.expanduser('~/Source/voynich-research/voynich_phase6/data/timm_generated_text.txt')
DRAWS, SEED = 200, 1
NOTE = re.compile('[89a-hj-sA-HJ-S]')
csv.field_size_limit(10**9)


def chant():
    def units(v, sep):
        return [u for u in (''.join(NOTE.findall(x)) for x in re.split(sep, v)) if u]
    pool = []
    for r in csv.DictReader(open(DL + '/cantus/csv/chant.csv', encoding='utf-8')):
        v = r['volpiano']
        if not v.startswith('1') or '6------6' in v:
            continue
        t = (r['full_text_manuscript'] or r['full_text']).split('|')[0]
        words = [x for x in re.sub(r'[{\[].*?[}\]]|[#~]', ' ', t).split() if re.search('[a-zA-Z]', x)]
        if len(words) == len(units(v, '-{3,}')):
            pool.append(v)
    pick = random.Random(0).sample(pool, 1659)
    return {name: [units(v, sep) for v in pick]
            for name, sep in (('word', '-{3,}'), ('syllable', '-{2,}'), ('neume', '-+'))}


def voynich():
    pages = {'A': collections.OrderedDict(), 'B': collections.OrderedDict()}
    lang = {}
    for line in open(DL + '/ivtff/ZL3b-n.txt', encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            x = re.search(r'\$L=(\w)', m[2])
            lang[m[1]] = x[1] if x else None
            continue
        m = re.match(r'<(f\w+)\.\w+,.(P)\w?>\s+(.*)', line)
        if not m or lang.get(m[1]) not in pages:
            continue
        s = re.sub(r'<[^>]*>', '', m[3])
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s).replace('{', '').replace('}', '')
        words = [re.sub('[^a-z]', '', w.lower()) for w in re.split(r'[.,\s]+', s) if '?' not in w]
        pages[lang[m[1]]].setdefault(m[1], []).extend(w for w in words if w)
    return {k: list(v.values()) for k, v in pages.items()}


def fixed(words, size=200):
    return [words[i:i + size] for i in range(0, len(words), size)]


def timm():
    return fixed([w for l in open(TIMM, encoding='utf-8') if not l.startswith('#') for w in l.split()])


def bible(name):
    out = []
    for seg in ET.parse(f'{DL}/bible/{name}.xml').iter('seg'):
        out += re.findall(r'[^\W\d_]+', (seg.text or '').lower())
        if len(out) >= 30000:
            return fixed(out[:30000])
    raise ValueError(name)


def neighbours(types):
    buckets = collections.defaultdict(list)
    for t in types:
        for key in {t} | {t[:i] + t[i + 1:] for i in range(len(t))}:
            buckets[key].append(t)

    def one(a, b):
        if len(a) == len(b):
            return sum(x != y for x, y in zip(a, b)) == 1
        if len(a) > len(b):
            a, b = b, a
        return len(b) - len(a) == 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))
    nb = collections.defaultdict(set)
    for group in buckets.values():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if one(a, b):
                    nb[a].add(b)
                    nb[b].add(a)
    return nb


def near(pages, nb):
    hit = 0
    for p in pages:
        for i in range(1, len(p)):
            s = nb.get(p[i])
            if s and not s.isdisjoint(p[max(0, i - 10):i]):
                hit += 1
    return hit


def burst(pages, mid):
    hit = 0
    for p in pages:
        for i in range(0, len(p), 8):
            block = [w for w in p[i:i + 8] if w in mid]
            hit += len(block) - len(set(block))
    return hit


def measure(pages):
    flat = [w for p in pages for w in p]
    counts = collections.Counter(flat)
    nb = neighbours(sorted(counts))
    mid = {w for w, c in counts.items() if 5 <= c <= 99}
    n, m = len(flat), sum(counts[w] for w in mid)
    rng = random.Random(SEED)
    sn, sb = [], []
    for _ in range(DRAWS):
        sh = [rng.sample(p, len(p)) for p in pages]
        sn.append(near(sh, nb) / n * 100)
        sb.append(burst(sh, mid) / m * 100)
    rn, rb = near(pages, nb) / n * 100, burst(pages, mid) / m * 100
    bm = statistics.mean(sb)
    return {'units': n, 'near_real': rn, 'near_shuffle': statistics.mean(sn),
            'excess': rn - statistics.mean(sn), 'excess_sd': statistics.stdev(sn),
            'burst_real': rb, 'burst_shuffle': bm, 'ratio': rb / bm,
            'ratio_sd': statistics.stdev(sb) * rb / bm / bm}


def main():
    v, c = voynich(), chant()
    texts = [('Voynich A', v['A']), ('Voynich B', v['B']), ('Timm generator', timm())]
    texts += [(x, bible(x)) for x in ('Latin', 'Italian', 'German', 'Finnish', 'Vietnamese')]
    texts += [('Chant, ' + k, p) for k, p in c.items()]
    with open(sys.argv[1], 'w', newline='') as f:
        w = None
        for name, pages in texts:
            row = {'text': name, **{k: (x if k == 'units' else round(x, 5))
                                    for k, x in measure(pages).items()}}
            if w is None:
                w = csv.DictWriter(f, list(row), lineterminator='\n')
                w.writeheader()
            w.writerow(row)
            print(row, flush=True)


if __name__ == '__main__':
    main()
