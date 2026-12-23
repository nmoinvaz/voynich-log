"""T1442: recount of T125 (coupling by line position) and T126 (repeated line openings).

usage: t1442_recount.py DL RESEARCH OUT [name=value ...]
"""
import html
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

SEED = 1442
TEXTS = ['Voynich A', 'Voynich B', 'Macer verse', 'Dante verse']
ROMAN = re.compile(r'\S+ • Canto [IVXLC]+')


def words(s):
    return re.findall(r'[^\W\d_]+', s.lower())


def macer(research):
    base = research / 'research/2026-11-18-opcheor-paralleles/latin'
    corpus = json.loads((base / 'corpus.json').read_text(encoding='utf-8'))
    pages = {}
    with (base / 'vers.tsv').open(encoding='utf-8') as f:
        head = f.readline().rstrip('\n').split('\t')
        for raw in f:
            r = dict(zip(head, raw.rstrip('\n').split('\t')))
            line = corpus[r['titre']][int(r['premier_mot_notice']) - 1:int(r['dernier_mot_notice'])]
            pages.setdefault(r['titre'], []).append(line)
    return list(pages.values())


def dante(dl):
    text = (dl / 'verse/dante.txt').read_text(encoding='utf-8')
    text = text.split('*** START OF', 1)[1].split('\n', 1)[1].split('*** END OF', 1)[0]
    pages = []
    for raw in text.split('\n'):
        s = raw.strip()
        if pages and s.startswith('- - -'):
            break
        if ROMAN.fullmatch(s):
            pages.append([])
        elif pages and s and s != s.upper():
            pages[-1].append(words(s))
    return [p for p in pages if p]


def hymns(dl):
    text = (dl / 'verse/hymni.html').read_text(encoding='latin-1')
    pages = []
    for part in re.split(r'(?i)<a\s+name=(?!3D)', text)[1:]:
        part = re.split(r'(?i)<hr>', part)[0]
        part = re.split(r'(?i)</font>', part, maxsplit=1)[1]
        part = re.sub(r'(?is)<i>.*?</i>', '', part)
        lines = []
        for raw in re.split(r'(?i)<br\s*/?>|\n', part):
            w = words(html.unescape(re.sub(r'<[^>]*>', ' ', raw)))
            if w:
                lines.append(w)
        pages.append(lines)
    return pages


def clean(s, keep_braces):
    s = re.sub(r'<!.*?>', '', s)
    s = s.replace('<->', '.').replace('<~>', '.')
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', s)
    s = re.sub(r'\{([^}]*)\}', r'\1' if keep_braces else '', s)
    s = re.sub(r'@(\d+);', lambda m: chr(0xE000 + int(m.group(1))), s)
    s = s.replace("'", '')
    out = []
    for w in re.split(r'[.,]', s):
        w = ''.join(c for c in w if 'a' <= c <= 'z' or c == '?' or c >= '\ue000')
        if w:
            out.append(w)
    return out


def voynich(dl, language, keep_braces):
    pages = {}
    lang = None
    for raw in (dl / 'ivtff/ZL3b-n.txt').read_text(encoding='latin-1').split('\n'):
        head = re.match(r'<(f\w+)>\s*(.*)', raw)
        if head:
            m = re.search(r'\$L=(\w)', head.group(2))
            lang = m.group(1) if m else None
            continue
        m = re.match(r'<(f\w+)\.\w+,.P\w>\s*(.*)', raw)
        if m and lang == language:
            w = clean(m.group(2), keep_braces)
            if w:
                pages.setdefault(m.group(1), []).append(w)
    return list(pages.values())


def mutual_information(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter()
    right = Counter()
    for (a, b), c in joint.items():
        left[a] += c
        right[b] += c
    return math.fsum(c * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items()) / n


def bins_of(pages):
    """gap bin of every adjacent word pair, in reading order"""
    out = []
    for page in pages:
        for line in page:
            n = len(line)
            out.extend((5 * (2 * i + 1)) // (2 * (n - 1)) for i in range(n - 1))
    return out


def gap_pairs(pages):
    out = []
    for page in pages:
        for line in page:
            out.extend((a[-1], b[0]) for a, b in zip(line, line[1:]))
    return out


def shuffled_words(pages, rng):
    out = []
    for page in pages:
        flat = [w for line in page for w in line]
        rng.shuffle(flat)
        at = 0
        new = []
        for line in page:
            new.append(flat[at:at + len(line)])
            at += len(line)
        out.append(new)
    return out


def split_mi(pairs, bins):
    groups = [[] for _ in range(5)]
    for p, b in zip(pairs, bins):
        groups[b].append(p)
    return [mutual_information(g) for g in groups] + [mutual_information(pairs)]


def sd(values):
    mean = math.fsum(values) / len(values)
    return math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))


def coupling(pages, draws, rng):
    bins = bins_of(pages)
    real = split_mi(gap_pairs(pages), bins)
    shuf = [split_mi(gap_pairs(shuffled_words(pages, rng)), bins) for _ in range(draws)]
    mean = [math.fsum(d[i] for d in shuf) / draws for i in range(6)]
    excess = [real[i] - mean[i] for i in range(6)]
    out = []
    for b in range(5):
        kept = excess[b] / excess[5]
        se = sd([d[b] - kept * d[5] for d in shuf]) / (excess[5] * math.sqrt(draws))
        out.append({'bin': b + 1, 'n': bins.count(b), 'kept': kept, 'se': se, 'excess': excess[b]})
    return {'bins': out, 'excess_all': excess[5], 'gaps': len(bins),
            'lines': sum(map(len, pages)), 'pages': len(pages),
            'words': sum(len(line) for page in pages for line in page)}


def openings(pages, draws, rng):
    firsts = [[line[0] for line in page] for page in pages]

    def matches(seqs):
        return sum(a == b for s in seqs for a, b in zip(s, s[1:]))

    pairs = sum(len(s) - 1 for s in firsts if s)
    real = matches(firsts)
    shares = []
    for _ in range(draws):
        seqs = [list(s) for s in firsts]
        for s in seqs:
            rng.shuffle(s)
        shares.append(matches(seqs) / pairs)
    mean = math.fsum(shares) / draws
    hits = sum(s >= real / pairs for s in shares)
    return {'pairs': pairs, 'same': real, 'real': real / pairs, 'shuffled': mean,
            'ratio': real / pairs / mean, 'hits': hits, 'p': (1 + hits) / (draws + 1),
            'se_shuffled': sd(shares) / math.sqrt(draws), 'pages': len(pages)}


def main():
    dl, research, out = (Path(a) for a in sys.argv[1:4])
    opts = dict(a.split('=') for a in sys.argv[4:])
    draws = int(opts.get('draws', 200))
    keep = opts.get('braces', 'keep') == 'keep'
    texts = {'Voynich A': voynich(dl, 'A', keep), 'Voynich B': voynich(dl, 'B', keep),
             'Macer verse': macer(research), 'Dante verse': dante(dl),
             'Latin hymns': hymns(dl)}
    result = {'draws': draws, 'braces': keep, 't125': {}, 't126': {}}
    for name in TEXTS:
        result['t125'][name] = coupling(texts[name], draws, random.Random(f'{SEED} t125 {name}'))
    for name in ['Latin hymns', 'Dante verse', 'Voynich A', 'Voynich B']:
        result['t126'][name] = openings(texts[name], draws, random.Random(f'{SEED} t126 {name}'))
    out.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
