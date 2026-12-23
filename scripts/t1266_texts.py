"""T1266: line openings for the Voynich readings and T389's panel, rewritten from the reviewed
loaders. REPO is voynich-research, DL holds ivtff/ and bible/, SRC the fetched panel sources,
LOG this repository."""
import html
import json
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

EVA = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
HEADER = re.compile(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])')
PTEXT = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)')
BENCH = {'ckh': 'k', 'cth': 't', 'cph': 'p', 'cfh': 'f'}
FIXED = 'q ch sh o d y s t k p f'.split()
CODES = 'qCHodystkpf'  # one letter per named class, in rank order; X is everything else
OTHER = 'X'
PANEL = [(1, n) for n in ('Latin Bible', 'Italian Bible', 'German Bible', 'Hebrew Bible', 'Greek Bible',
                          'Pliny', 'Dioscorides', 'Apicius', 'Sworn Book', 'Chant', 'Timm (re-cut)',
                          'Naibbe', 'Mantua 1401', 'Tranchedino')]
PANEL += [(2, n) for n in ('Dante', 'Regimen', 'Hymns', 'Timm (own lines)', 'Gibberish')]


def read(path, encoding='utf-8'):
    return Path(path).read_text(encoding=encoding)


def voynich_lines(text, keep_gaps=False):
    """(language, page, words as glyph lists, paragraph start) for P loci with an a-z word."""
    lang, out = {}, []
    for raw in text.split('\n'):
        h = HEADER.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = PTEXT.match(raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        start = '<%>' in t or m[3] == '@'
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        words = [EVA.findall(w) for w in t.split('.') if re.fullmatch('[a-z]+', w)]
        # the panel's layout (keep_gaps) also drops pages with no language
        if words and (not keep_gaps or lang.get(m[1])):
            out.append((lang.get(m[1]), m[1], words, start))
    return out


def voynich_paragraphs(lines):
    """Openings by paragraph: all of language A, then all of B."""
    out = []
    for want in 'AB':
        page = None
        for lang, p, words, start in lines:
            if lang != want:
                continue
            if start or page != p:
                out.append([])
                page = p
            out[-1].append(words[0][0])
    return out


def render_gc(text, table):
    """GC2a in EVA through T442's table; markup and headers kept."""
    out = []
    for raw in text.split('\n'):
        m = LOCUS.match(raw)
        if not m:
            out.append(raw)
            continue
        pieces = []
        for p in re.split(r'(<[^>]*>|[.,])', m[5]):
            if not p or p.startswith('<') or p in '.,':
                pieces.append(p)
                continue
            p = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', p)
            p = re.sub(r'\{([^}]*)\}', r'\1', p)
            pieces.append(''.join(table.get(u, '?') for u in re.findall(r'@\d{3};|.', p) if not u.isspace()))
        out.append(raw[:m.start(5)] + ''.join(pieces))
    return '\n'.join(out)


def classify_fixed(paragraphs):
    code = dict(zip(FIXED, CODES))
    return [''.join(code.get(BENCH.get(g, g), OTHER) for g in p) for p in paragraphs]


def classify_ranked(paragraphs):
    paragraphs = [[BENCH.get(g, g) for g in p] for p in paragraphs]
    seen = Counter(g for p in paragraphs for g in p)
    named = sorted(seen, key=lambda g: (-seen[g], str(g)))[:len(CODES)]
    code = dict(zip(named, CODES))
    return [str(g) for g in named], [''.join(code.get(g, OTHER) for g in p) for p in paragraphs]


def voynich_readings(repo, dl, log):
    """name -> (class names, coded paragraphs)."""
    data = Path(repo) / 'voynich_20261028/data'
    table = json.loads(read(Path(log) / 'results/t442/t442b_tables.json'))['GC']
    texts = {'ZL3b': read(data / 'ZL3b-n.txt'), 'GC2a': render_gc(read(Path(dl) / 'ivtff/GC2a-n.txt'), table),
             'IT2a': read(data / 'IT2a-n.txt')}
    out, openings = {}, {}
    for name, text in texts.items():
        openings[name] = voynich_paragraphs(voynich_lines(text))
        out[f'Voynich {name}'] = (FIXED, classify_fixed(openings[name]))
    out['Voynich ZL3b, panel classes'] = classify_ranked(openings['ZL3b'])
    return out


# ---------- panel word streams ----------

def clean(text):
    t = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    special = {'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}
    t = ''.join(special.get(c, c) for c in t.lower())
    return ''.join(c for c in t if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')


def cleaned(words):
    return [tuple(w) for w in (clean(x) for x in words) if w]


def latin(text):
    return text.replace('j', 'i').replace('v', 'u')


def bible(dl, lang):
    words = []
    pattern = r'''<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>'''
    for seg in re.findall(pattern, read(Path(dl) / f'bible/{lang}.xml'), flags=re.S):
        words += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    return cleaned(words)


def pliny(src):
    s = read(Path(src) / 'pliny/phi0978.phi001.perseus-lat2.xml')
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    out = []
    for n, body in zip(parts[1::2], parts[2::2]):
        if 20 <= int(n) <= 27:
            t = re.sub(r'<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>', ' ', body, flags=re.S)
            out += re.findall(r'[a-z]+', latin(html.unescape(re.sub(r'<[^>]+>', ' ', t)).lower()))
    return out


def dioscorides(src):
    t = read(Path(src) / 'dioscorides/dioscorides.xml')
    t = html.unescape(re.sub(r'<[^>]*>', ' ', t.split('<text', 1)[1]))
    t = ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')
    return [tuple(w) for w in re.findall(r'[α-ως]+', t)]


def apicius(src):
    words = []
    for i in range(1, 6):
        t = (Path(src) / f'apicius/apicius{i}.shtml').read_bytes().decode('latin-1')
        t = html.unescape(re.sub(r'<[^>]*>', ' ', t)).casefold()
        words += re.findall(r'[a-z]+', latin(t))
    return [tuple(w) for w in words]


def sworn(src):
    t = (Path(src) / 'magic/juratus.htm').read_bytes().decode('latin-1')
    t = re.sub(r'\[[^\]]*\]|<[^>]*>', ' ', t.replace('-|', '').replace('-\n', ''))
    t = html.unescape(t).casefold().replace('þ e', 'the')
    return [tuple(w) for w in re.findall(r'[a-zþ]+', t)]


def chant_words(v):
    """Words of one Volpiano string, each the pitches of its notes; markers only end words."""
    v = re.sub(r'^1', '', v).replace('77', ' P ').replace('7', ' S ')
    v = re.sub(r'[345]', ' B ', v).replace('6', ' G ')
    v = re.sub(r'[iIwxyzWXYZ0128]', '', v)
    words, word = [], ''
    for tok in re.findall(r' [PSBG] |[9a-sA-S]+|-+', v):
        if tok.startswith(' ') or (tok[0] == '-' and len(tok) >= 3):
            if word:
                words.append(tuple(word.lower()))
            word = ''
        elif tok[0] != '-':
            word += tok
    if word:
        words.append(tuple(word.lower()))
    return words


def chant(log):
    pool = json.loads(read(Path(log) / 'results/mx_chants.json'))
    random.Random(1).shuffle(pool)
    out, n = [], 0
    for r in pool:
        k = len(re.findall(r'-{3,}', r['v']))
        if k < 8:
            continue
        out += chant_words(r['v'])
        n += k
        if n >= 40000:
            break
    return out


def timm_lines(repo):
    text = read(Path(repo) / 'voynich_phase6/data/timm_generated_text.txt')
    return [line.split() for line in text.split('\n') if not line.startswith('#') and line.split()]


def naibbe(repo):
    text = read(Path(repo) / 'voynich_20261028/controls/generated/naibbe_ciphertext.txt')
    return [tuple(EVA.findall(w)) for w in text.split()]


ENDS = 'orum arum ibus que tur mus nt us um is es em am ae ur er en'.split()
VOWELS = set('aeiou')


def period_cipher(plain, hom=1, nulls=0.0, nomen=0, syll=0, dbl=False):
    """T229's homophonic cipher with nulls, codebook and syllable signs."""
    rnd = random.Random(3)
    symbols, k = {}, 0
    for c in sorted({c for w in plain for c in w}):
        n = hom if c in VOWELS else 1
        symbols[c] = [f'L{k + i}' for i in range(n)]
        k += n
    null = [f'X{i}' for i in range(3)] if nulls else []
    signs = [f'N{i}' for i in range(20)]
    code = {w: p for (w, _), p in zip(Counter(plain).most_common(nomen), [(a, b) for a in signs for b in signs])}
    syllables = {}
    if syll:
        seen = Counter(w[i:i + 2] for w in plain for i in range(len(w) - 1)
                       if w[i] not in VOWELS and w[i + 1] in VOWELS)
        syllables = {s: f'Y{i}' for i, (s, _) in enumerate(seen.most_common(syll))}
    out = []
    for w in plain:
        if w in code:
            out.append(code[w])
            continue
        if dbl:
            short = w[:1]
            for c in w[1:]:
                if c != short[-1]:
                    short += c
            w = short
        enc, i = [], 0
        while i < len(w):
            if w[i:i + 2] in syllables:
                enc.append(syllables[w[i:i + 2]])
                i += 2
            else:
                enc.append(rnd.choice(symbols[w[i]]))
                i += 1
            if nulls and rnd.random() < nulls:
                enc.append(rnd.choice(null))
        out.append(tuple(enc))
    return out


def stream(name, repo, dl, src, log):
    if name.endswith('Bible'):
        return bible(dl, name.split()[0])
    if name == 'Pliny':
        return [tuple(w) for w in pliny(src)]
    if name == 'Mantua 1401':
        return period_cipher([latin(w) for w in pliny(src)], hom=3)
    if name == 'Tranchedino':
        return period_cipher([latin(w) for w in pliny(src)], hom=4, syll=40, nomen=100, nulls=.1, dbl=True)
    if name == 'Timm (re-cut)':
        return [tuple(EVA.findall(''.join(EVA.findall(w)))) for line in timm_lines(repo) for w in line]
    return {'Dioscorides': lambda: dioscorides(src), 'Apicius': lambda: apicius(src),
            'Sworn Book': lambda: sworn(src), 'Chant': lambda: chant(log),
            'Naibbe': lambda: naibbe(repo)}[name]()


# ---------- layouts: lines as (language, page, words, paragraph start) ----------

def pour(lines, words):
    """Fill the leading whole pages of the Voynich layout that the stream can cover."""
    keep, held, page, k = [], [], None, 0
    for line in lines:
        if line[1] != page:
            keep += held
            held, page = [], line[1]
        if k + len(line[2]) > len(words):
            held = []
            break
        held.append(line)
        k += len(line[2])
    it = iter(words)
    return [(lang, p, [next(it) for _ in w], start) for lang, p, w, start in keep + held]


def verse_words(line):
    return re.findall(r'[^\W\d_]+', line.lower().replace('’', ' ').replace("'", ' '))


def chunks(lines, per):
    return [[lines[i:i + per]] for i in range(0, len(lines), per)]


def own_lines(pages):
    """pages -> paragraphs -> lines of words; a page is the unit for lag-one pairs."""
    out = []
    for i, page in enumerate(pages):
        for para in page:
            for j, line in enumerate(l for l in para if l):
                out.append(('X', f'p{i}', line, j == 0))
    return out


def stage_two(name, repo, src):
    src = Path(src)
    if name == 'Dante':
        t = read(src / 'verse/dante.txt')
        t = t[t.index('Nel mezzo del cammin'):t.index('*** END OF')]
        verses = [verse_words(l) for l in t.splitlines()
                  if l.startswith('  ') and 'Canto' not in l and verse_words(l)]
        return own_lines(chunks([cleaned(v) for v in verses], 30))
    if name == 'Hymns':
        t = read(src / 'verse/hymni.html', 'latin-1')
        t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<br\s*/?>', '\n', t, flags=re.I)))
        verses = [verse_words(l) for l in t.splitlines() if 2 <= len(verse_words(l)) <= 10]
        return own_lines(chunks([cleaned(v) for v in verses], 30))
    if name == 'Regimen':
        lines = []
        for p in read(src / 'regimen/pages.txt').split():
            for block in re.findall(r'<p>(.*?)</p>', read(src / 'regimen' / p, 'latin-1'), flags=re.S | re.I):
                words = cleaned(html.unescape(re.sub(r'<[^>]+>', ' ', block)).split())
                if words:
                    lines.append(words)
        return own_lines(chunks(lines, 30))
    if name == 'Timm (own lines)':
        return own_lines(chunks([[tuple(EVA.findall(w)) for w in line] for line in timm_lines(repo)], 29))
    pages = []
    for f in sorted((src / 'gaskell/gib').glob('*.txt'), key=lambda f: f.name):
        page = []
        for line in f.read_text(encoding='utf-8', errors='replace').splitlines():
            if line.startswith('____'):
                if page:
                    pages.append(page)
                    page = []
                continue
            words = cleaned(line.lstrip('-').split())
            if not words:
                continue
            if line.startswith('-') or not page:
                page.append([])
            page[-1].append(words)
        if page:
            pages.append(page)
    return own_lines(pages)


def panel_lines(repo, dl, src, log):
    """(stage, name, lines) for the 19 panel texts."""
    layout = voynich_lines(read(Path(repo) / 'voynich_20261028/data/ZL3b-n.txt'), keep_gaps=True)
    yield 0, 'Voynich', layout
    for stage, name in PANEL:
        lines = pour(layout, stream(name, repo, dl, src, log)) if stage == 1 else stage_two(name, repo, src)
        yield stage, name, lines


def paragraphs_of(lines):
    out, page = [], None
    for _, p, words, start in lines:
        if start or not out or page != p:
            out.append([])
            page = p
        out[-1].append(words[0][0])
    return out


def same_opening(lines):
    """Lag-one same-opening observed/expected over lines of one page, per language."""
    out = {}
    for lang in sorted({l[0] for l in lines}):
        pages = {}
        for lg, page, words, _ in lines:
            if lg == lang:
                pages.setdefault(page, []).append(words[0][0])
        seen = expected = 0
        for firsts in pages.values():
            n = len(firsts)
            if n > 1:
                seen += sum(a == b for a, b in zip(firsts, firsts[1:]))
                expected += sum(c * (c - 1) for c in Counter(firsts).values()) / n
        out[lang] = seen / expected
    return out
