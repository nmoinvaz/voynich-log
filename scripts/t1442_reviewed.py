"""T1442: T125 and T126 under the reviewed code's conventions, each switchable to the plan's.

usage: t1442_reviewed.py DL RESEARCH OUT
"""
import html
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1442_recount as blind  # noqa: E402

GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
OWN_DRAWS = 200

REVIEWED = {
    'braces': 'delete', 'words': 'alpha', 'glyph': 'units', 'minlen': 4, 'excess': 'partner',
    'macer': 'edited', 'dante': 'spaces', 'hymns': 'ten', 'shortpages': 4,
}
TOGGLES = {
    'U01 braces kept (current loader)': {'braces': 'keep'},
    'U02 words with ? or @ kept': {'words': 'any'},
    'U03 one EVA character per glyph': {'glyph': 'char'},
    'U04 T125 keeps lines of 2 and 3 words': {'minlen': 2},
    'U05 shuffle words within page, not right glyphs within bin': {'excess': 'page'},
    'U06 Macer words from corpus.json': {'macer': 'corpus'},
    'U07 Dante by canto, without the character table': {'dante': 'canto'},
    'U08 hymn lines and pages by hymn': {'hymns': 'title'},
    'U09 T126 keeps Voynich pages under 4 lines': {'shortpages': 1},
}


def blocks(lines, size=30):
    return [lines[i:i + size] for i in range(0, len(lines), size)]


def voynich(dl, language, conv):
    pages = {}
    lang = {}
    for raw in (dl / 'ivtff/ZL3b-n.txt').read_text(encoding='utf-8').split('\n'):
        head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m or lang.get(m[1]) != language:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if conv['braces'] == 'keep' else '', t).replace(',', '.')
        found = []
        for w in t.split('.'):
            if conv['words'] == 'any':
                w = re.sub(r'@(\d+);', lambda g: chr(0xE000 + int(g[1])), w).replace("'", '')
                if not re.fullmatch(r'[a-z?\ue000-\uf8ff]+', w):
                    continue
                unit = GLYPH.pattern + '|.'
            else:
                if not re.fullmatch(r'[a-z]+', w):
                    continue
                unit = GLYPH.pattern
            found.append(tuple(re.findall(unit, w)) if conv['glyph'] == 'units' else tuple(w))
        if found:
            pages.setdefault(m[1], []).append(found)
    return list(pages.values())


def macer(research, conv):
    if conv['macer'] == 'corpus':
        return [[[tuple(w) for w in line] for line in page] for page in blind.macer(research)]
    path = research / 'research/2026-11-18-opcheor-paralleles/latin/vers.tsv'
    pages = {}
    with path.open(encoding='utf-8') as f:
        head = f.readline().rstrip('\n').split('\t')
        for raw in f:
            cells = raw.rstrip('\n').split('\t')
            text = cells[-1].lower().replace('j', 'i').replace('v', 'u')
            line = [tuple(w) for w in re.findall(r'[a-z]+', text)]
            if line:
                pages.setdefault(cells[head.index('titre')], []).append(line)
    return list(pages.values())


def apostrophe_words(s):
    return [tuple(w) for w in blind.words(s.replace('’', ' ').replace("'", ' '))]


def dante(dl, conv):
    if conv['dante'] == 'canto':
        return [[[tuple(w) for w in line] for line in page] for page in blind.dante(dl)]
    text = (dl / 'verse/dante.txt').read_text(encoding='utf-8')
    text = text[text.index('Nel mezzo del cammin'):text.index('*** END OF')]
    found = [apostrophe_words(s) for s in text.splitlines()
             if s.startswith('  ') and 'Canto' not in s]
    return blocks([w for w in found if w])


def hymns(dl, conv):
    if conv['hymns'] == 'title':
        return [[[tuple(w) for w in line] for line in page] for page in blind.hymns(dl)]
    text = (dl / 'verse/hymni.html').read_text(encoding='latin-1')
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
    found = [apostrophe_words(s) for s in text.splitlines()]
    return blocks([w for w in found if 2 <= len(w) <= 10])


def texts(dl, research, conv):
    return {'Voynich A': voynich(dl, 'A', conv), 'Voynich B': voynich(dl, 'B', conv),
            'Macer verse': macer(research, conv), 'Dante verse': dante(dl, conv),
            'Latin hymns': hymns(dl, conv)}


def split_bins(pages, minlen):
    kept = [[line for line in page if len(line) >= minlen] for page in pages]
    return kept, blind.bins_of(kept)


def partner_mi(pairs, rng):
    left = [a for a, _ in pairs]
    right = [b for _, b in pairs]
    rng.shuffle(right)
    return blind.mutual_information(list(zip(left, right)))


def coupling(pages, conv, draws, rngs):
    """rngs(draw) gives the generator for one draw of one group"""
    kept_pages, bins = split_bins(pages, conv['minlen'])
    pairs = blind.gap_pairs(kept_pages)
    groups = [[p for p, b in zip(pairs, bins) if b == k] for k in range(5)] + [pairs]
    real = [blind.mutual_information(g) for g in groups]
    if conv['excess'] == 'partner':
        shuf = [[partner_mi(g, rngs(d, i)) for i, g in enumerate(groups)] for d in range(draws)]
    else:
        rng = rngs(0, 0)
        shuf = [blind.split_mi(blind.gap_pairs(blind.shuffled_words(kept_pages, rng)), bins)
                for _ in range(draws)]
    excess = [real[i] - math.fsum(d[i] for d in shuf) / draws for i in range(6)]
    out = []
    for k in range(5):
        kept = excess[k] / excess[5]
        spread = blind.sd([d[k] - kept * d[5] for d in shuf])
        out.append({'bin': k + 1, 'n': len(groups[k]), 'kept': kept,
                    'se': spread / (excess[5] * math.sqrt(draws))})
    return {'bins': out, 'lines': sum(map(len, kept_pages)), 'gaps': len(pairs)}


def opening_pages(name, pages, conv):
    if name.startswith('Voynich'):
        return [p for p in pages if len(p) >= conv['shortpages']]
    return pages


def run(dl, research, conv, draws=OWN_DRAWS):
    data = texts(dl, research, conv)
    out = {'t125': {}, 't126': {}}
    for name in blind.TEXTS:
        streams = [random.Random(f'1442 t125 {name} {i}') for i in range(6)]
        out['t125'][name] = coupling(data[name], conv, draws, lambda d, i: streams[i])
    for name in ['Latin hymns', 'Dante verse', 'Voynich A', 'Voynich B']:
        rng = random.Random(f'1442 t126 {name}')
        out['t126'][name] = blind.openings(opening_pages(name, data[name], conv), draws, rng)
    return out


def replay(dl, research, conv):
    """the logged seeds: 5 draws seeded 0-4 for T125, 200 line-order draws seeded 5 for T126"""
    data = texts(dl, research, conv)
    out = {'t125': {}, 't126': {}}
    for name in blind.TEXTS:
        out['t125'][name] = coupling(data[name], conv, 5, lambda d, i: random.Random(d))
    for name in ['Latin hymns', 'Dante verse', 'Voynich A', 'Voynich B']:
        pages = opening_pages(name, data[name], conv)
        firsts = [[line[0] for line in page] for page in pages]
        total = sum(len(s) - 1 for s in firsts if s)
        rng = random.Random(5)

        def rate(seqs):
            return sum(a == b for s in seqs for a, b in zip(s, s[1:])) / total

        real = rate(firsts)
        shares = [rate([rng.sample(s, len(s)) for s in firsts]) for _ in range(200)]
        mean = sum(shares) / 200
        out['t126'][name] = {'real': real, 'shuffled': mean, 'ratio': real / mean, 'pairs': total,
                             'p': (1 + sum(s >= real for s in shares)) / 201, 'pages': len(pages)}
    return out


def main():
    dl, research, out = (Path(a) for a in sys.argv[1:4])
    result = {'reviewed': run(dl, research, REVIEWED),
              'committed_loader': run(dl, research, dict(REVIEWED, braces='keep')),
              'replay': replay(dl, research, REVIEWED),
              'replay_committed_loader': replay(dl, research, dict(REVIEWED, braces='keep'))}
    result['toggles'] = {name: run(dl, research, dict(REVIEWED, **change))
                         for name, change in TOGGLES.items()}
    out.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
