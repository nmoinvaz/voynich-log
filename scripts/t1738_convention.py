"""T434l recount under the reviewed code's conventions (results/t1738/unstated.csv).

Usage: t1738_convention.py pours|manuscript|replay
pours and manuscript use this recount's own seed. replay (exploratory) uses the reviewed seed and
random-number order, and prints both.
"""
import collections, os, random, re, sys
from statistics import mean, median

SRC = os.path.expanduser('~/Source/voynich-research')
EDS = (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))


def load(name):
    lang, out = {}, []
    for raw in open(f'{SRC}/voynich_20261028/data/{name}', encoding='utf-8'):
        head = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if head:
            m = re.search(r'\$L=(\w+)', head[2])
            lang[head[1]] = m[1] if m else None
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)(P\w?)>\s*(.*)', raw)
        if not m:
            continue
        page, loc, kind, text = m.groups()
        text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', text)
        gap = '<->' in text
        start, end = '<%>' in text or loc == '@', '<$>' in text
        text = re.sub(r'<[^>]*>', '', text.replace('<->', '.'))
        text = re.sub(r'\{([^}]*)\}', r'\1', text).replace(',', '.')
        toks = [t for t in text.split('.') if t]
        words = [t for t in toks if re.fullmatch('[a-z]+', t)]
        if words:
            out.append(dict(page=page, lang=lang.get(page), kind=kind, words=words, ntok=len(toks),
                            clean=len(words) == len(toks), gap=gap, start=start, end=end))
    return out


def paragraphs(lines):
    out, cur, page = [], None, None
    for l in lines:
        if l['kind'] != 'P0':
            continue
        if l['page'] != page:
            page, cur = l['page'], None
        if l['start'] or cur is None:
            cur = []
            out.append(cur)
        cur.append(l)
        if l['end']:
            cur = None
    return [dict(page=p[0]['page'], lang=p[0]['lang'], lines=[l['words'] for l in p]) for p in out
            if len(p) >= 2 and p[0]['start'] and p[-1]['end'] and all(l['clean'] and not l['gap'] for l in p)]


def width(line):
    return sum(map(len, line)) + len(line) - 1


def timm_lines():
    return [[w for w in l.split() if w.isalpha()]
            for l in open(f'{SRC}/voynich_phase6/data/timm_generated_text.txt') if not l.startswith('#')]


def naibbe_words():
    return [w for l in open(f'{SRC}/voynich_20261028/controls/generated/naibbe_ciphertext.txt')
            if not l.startswith('#') for w in l.split() if w.isalpha()]


def pour(paras, stream, rng, mv, fit=False, pull=False):
    ms = mean(len(w) for w in stream[:20000])
    scale = (ms + 1) / (mv + 1)
    types = collections.defaultdict(list)
    for w, c in collections.Counter(stream).items():
        types[w[0]].append((w, c))
    out, j = [], 0
    for p in paras:
        rooms = [(width(l) + rng.uniform(0, mv + 1)) * scale for l in p['lines']]
        rest = median(rooms[:-1])
        room_at = lambda k: rooms[k] if k < len(rooms) - 1 else rest
        left = sum(map(len, p['lines']))
        lines = []
        while left:
            room, line, used = room_at(len(lines)), [], -1
            while left:
                w = stream[j % len(stream)]
                if not line or used + 1 + len(w) <= room:
                    line.append(w)
                    used += 1 + len(w)
                    j += 1
                    left -= 1
                    continue
                if fit:
                    pool = types[w[0]]
                    drawn = rng.choices([x for x, _ in pool], [c for _, c in pool], k=5)
                    ok = [x for x in drawn if len(x) <= room - used - 1]
                    if ok:
                        x = max(ok, key=len)
                        line.append(x)
                        used += 1 + len(x)
                        j += 1
                        left -= 1
                        continue
                break
            lines.append(line)
        if pull and len(lines) >= 2 and len(lines[-1]) == 1:
            if width(lines[-2]) + 1 + len(lines[-1][0]) <= room_at(len(lines) - 2) + ms + 1:
                last = lines.pop()
                lines[-1] += last
        out.append(dict(page=p['page'], lang=p['lang'], lines=lines))
    return out


def widow(paras, rng):
    pages = collections.defaultdict(list)
    for p in paras:
        pages[p['page']].append(len(p['lines'][-1]) == 1)
    names = sorted(pages)
    cells = {k: (sum(v), len(v)) for k, v in pages.items()}

    def share(pp):
        return sum(cells[p][0] for p in pp) / sum(cells[p][1] for p in pp)

    boots = sorted(share([names[rng.randrange(len(names))] for _ in names]) for _ in range(1000))
    mb = mean(boots)
    se = (sum((b - mb) ** 2 for b in boots) / 999) ** 0.5
    return share(names), boots[25], boots[974], se, sum(a for a, _ in cells.values()), len(paras)


def row(tag, r):
    print(f'{tag}\tW={r[0]:.6f}\tlo={r[1]:.6f}\thi={r[2]:.6f}\tse_boot={r[3]:.6f}\thits={r[4]}\tn={r[5]}')


def squeeze(tag, paras):
    groups = {'short': [], 'long': []}
    for p in paras:
        w = [width(l) for l in p['lines']]
        if len(w) >= 4:
            groups['short' if len(p['lines'][-1]) <= 2 else 'long'].append(w[-2] / mean(w[:-2]))
    for k, v in groups.items():
        m = mean(v)
        se = (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5
        print(f'{tag}\tsqueeze_{k}\tratio={m:.6f}\tse={se:.6f}\tn={len(v)}')


def lasts(tag, paras):
    for k in (1, 2, 3):
        print(f'{tag}\tlast_{k}\tn={sum(len(p["lines"][-1]) == k for p in paras)}')


def context(name):
    lines = load(name)
    paras = paragraphs(lines)
    mv = mean(len(w) for l in lines for w in l['words'])
    own = [w for l in lines if l['clean'] and l['kind'] == 'P0' for w in l['words']]
    return lines, paras, mv, own


def pours(ed, name, seed, shared):
    lines, paras, mv, own = context(name)
    boot = random.Random(seed)
    stat = lambda ps: widow(ps, boot if shared else random.Random(seed))
    random.Random(seed).shuffle(own)
    res = []
    for src, key, stream in (('own', 'own words', own), ('naibbe', 'Naibbe', naibbe_words()),
                             ('timm', 'Timm', [w for l in timm_lines() for w in l])):
        for fit in (False, True):
            r = stat(pour(paras, stream, random.Random(seed + len(key)), mv, fit=fit))
            row(f'{ed}\t{src}_{"fit" if fit else "greedy"}', r)
            res.append(r)
    wc = stat(pour(paras, own, random.Random(seed + 9), mv, pull=True))
    row(f'{ed}\town_greedy_pulled', wc)
    greedy = pour(paras, own, random.Random(seed + 9), mv)
    squeeze(f'{ed}\town_greedy', greedy)
    lasts(f'{ed}\town_greedy', greedy)
    W0, low = mean(r[0] for r in res), min(r[1] for r in res)
    print(f'{ed}\tgate\twidow_hi={wc[2]:.6f}\tlowest_lo={low:.6f}\tpass={wc[2] < low}')
    print(f'{ed}\tbar\tW0={W0:.6f}\tWc={wc[0]:.6f}\tbar={(W0 + wc[0]) / 2:.6f}')
    return boot


def manuscript(ed, name, seed, boot):
    lines, paras, _, _ = context(name)
    stat = lambda ps: widow(ps, boot or random.Random(seed))
    r = stat(paras)
    row(f'{ed}\tvoynich', r)
    for lang in 'AB':
        row(f'{ed}\tvoynich_{lang}', stat([p for p in paras if p['lang'] == lang]))
    squeeze(f'{ed}\tvoynich', paras)
    lasts(f'{ed}\tvoynich', paras)
    ends = [l for l in lines if l['end']]
    print(f'{ed}\tany_locus\tlone={sum(l["ntok"] == 1 for l in ends)}\tn={len(ends)}')
    for tag, short in (('short', True), ('long', False)):
        for lang in ('all', 'A', 'B'):
            above, two = [], []
            for p in paras:
                w = [width(l) for l in p['lines']]
                if len(w) < 5 or (len(p['lines'][-1]) <= 3) != short or (lang != 'all' and p['lang'] != lang):
                    continue
                base = mean(w[:-3])
                two.append(w[-3] / base)
                above.append(w[-2] / base)
            print(f'{ed}\taddendum_{tag}_{lang}\ttwo_above={mean(two):.6f}\tabove={mean(above):.6f}\tn={len(two)}')


def timm_own():
    tl = timm_lines()
    full = [bool(l) and len(' '.join(l)) >= 53 for l in tl]
    last = [tl[i] for i in range(1, len(tl)) if tl[i] and not full[i] and full[i - 1]]
    print(f'timm\town_last_lines\tn={len(last)}\tlone={sum(len(l) == 1 for l in last)}')


if __name__ == '__main__':
    mode = sys.argv[1]
    for ed, name in EDS:
        if mode == 'pours':
            pours(ed, name, 1738, False)
        elif mode == 'manuscript':
            manuscript(ed, name, 1738, None)
        else:
            manuscript(ed, name, 4352, pours(ed, name, 4352, True))
    if mode != 'pours':
        timm_own()
