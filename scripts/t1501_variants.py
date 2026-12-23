"""Change one unstated step at a time from the reviewed convention. Usage: t1501_variants.py DL REPO"""
import gzip, html, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL, REPO = map(Path, sys.argv[1:3])


def strip_marks(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def dioscorides(accents=False, least=20, heads=True, notes=True):
    s = (DL / 'dioscorides/dioscorides.xml').read_text(encoding='utf-8').split('<body', 1)[1]
    if not heads:
        s = re.sub(r'<head\b.*?</head>', ' ', s, flags=re.S)
    if not notes:
        s = re.sub(r'<note\b[^>]*?(/>|>.*?</note>)', ' ', s, flags=re.S)
    pages = []
    for chapter in re.split(r'<div type="textpart" subtype="chapter"', s)[1:]:
        t = html.unescape(re.sub(r'<[^>]*>', ' ', chapter.split('>', 1)[1])).lower()
        w = re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', t)) if accents else \
            re.findall(r'[α-ως]+', strip_marks(t))
        if len(w) >= least:
            pages.append([w[k:k + 10] for k in range(0, len(w), 10)])
    return pages


def macer(wiki=False, fold=True):
    def words(line):
        line = line.casefold()
        if fold:
            line = line.replace('j', 'i').replace('v', 'u')
        return re.findall(r'[a-z]+', line)

    notices = {}
    if wiki:
        path = REPO / 'research/2026-11-18-noms-dans-les-notices/historique/source.wiki.gz'
        parts = re.split(r'(?m)^==\s*[IVXLCDM]+\..*==\s*$', gzip.decompress(path.read_bytes()).decode())[1:]
        for i, block in enumerate(parts):
            body = re.sub(r'\{\{Versus\|\d+\}\}', ' ', re.search(r'<poem>(.*?)</poem>', block, re.S)[1])
            notices[i] = [w for w in (words(strip_marks(v)) for v in body.splitlines()) if w]
    else:
        path = REPO / 'research/2026-11-18-opcheor-paralleles/latin/vers.tsv'
        for row in path.read_text(encoding='utf-8').splitlines()[1:]:
            f = row.split('\t')
            notices.setdefault(f[0], []).append(words(f[-1]))
    return list(notices.values())


def voynich(odd=False):
    pages = {}
    for raw in (DL / 'ivtff/ZL3b-n.txt').read_text(encoding='utf-8').splitlines():
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        t = re.sub(r'<[^>]*>|\{[^}]*\}', '', t)
        words = [w.strip() for w in t.replace(',', '.').split('.')]
        words = [w for w in words if (w and '?' not in w if odd else re.fullmatch(r'[a-z]+', w))]
        if words:
            pages.setdefault(m[1], []).append(words)
    return pages


def score(name, pages):
    pages = [p for p in pages if len(p) >= 2]
    seen = Counter(w for p in pages for w in {w for line in p for w in line})
    first = [w for p in pages for w in p[0]]
    later = [w for p in pages for line in p[1:] for w in line]
    a = sum(seen[w] == 1 for w in first) / len(first)
    b = sum(seen[w] == 1 for w in later) / len(later)
    print(f'{name},{len(pages)},{100 * a:.2f},{100 * b:.2f},{a / b:.4f}')


print('variant,pages,first_share,later_share,ratio')
score('dioscorides_reviewed', dioscorides())
score('dioscorides_accents_kept', dioscorides(accents=True))
score('dioscorides_two_lines_enough', dioscorides(least=11))
score('dioscorides_heads_removed', dioscorides(heads=False))
score('dioscorides_notes_removed', dioscorides(notes=False))
score('dioscorides_notes_removed_accents_kept', dioscorides(notes=False, accents=True))
score('macer_reviewed', macer())
score('macer_wikisource_text', macer(wiki=True))
score('macer_no_jv_folding', macer(fold=False))
for odd in (False, True):
    v = voynich(odd)
    tag = 'odd_words_kept' if odd else 'reviewed'
    num = lambda p: int(re.match(r'f(\d+)', p)[1])
    score(f'herbal_{tag}', [x for p, x in v.items() if num(p) <= 57])
    score(f'nonherbal_{tag}', [x for p, x in v.items() if num(p) > 57])
    score(f'all_{tag}', v.values())
