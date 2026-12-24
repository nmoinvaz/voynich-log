"""Independent recount of T434l from results/t1738/plan.md. Usage: t1738_recount.py pours|manuscript"""
import os, random, re, sys
from statistics import median

DL = os.path.expanduser('~/Source/voynich-log/dl')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDS = (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))
SEED, BOOT = 1738, 1000


def words(text):
    text = re.sub(r'<![^>]*>', '', text).replace('<%>', '').replace('<$>', '')
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = re.sub(r'@\d+;', '*', text).replace('{', '').replace('}', '')
    return [w for w in re.split(r'[.,\s]+', text) if w]


def load(name):
    paras, cur, lang = [], None, None
    for raw in open(os.path.join(DL, 'ivtff', name), encoding='utf-8', errors='replace'):
        raw = raw.rstrip('\n')
        head = re.match(r'<(f[^.>]+)>\s+<!(.*)>', raw)
        if head:
            m = re.search(r'\$L=(\w)', head.group(2))
            lang = m.group(1) if m else None
            continue
        m = re.match(r'<(f[^.>]+)\.[^,>]+,.(\w\w)[^>]*>\s+(.*)', raw)
        if not m:
            continue
        page, kind, text = m.groups()
        if '<%>' in text:
            cur = {'page': page, 'lang': lang, 'lines': []}
        if cur is not None and kind == 'P0' and words(text):
            cur['lines'].append(words(text))
        if '<$>' in text and cur is not None:
            paras.append(cur)
            cur = None
    return [p for p in paras if len(p['lines']) >= 2]


def width(line):
    return sum(map(len, line)) + len(line) - 1


def pour(paras, stream, fit=False, pull=False):
    need = sum(len(l) for p in paras for l in p["lines"]) + 20
    stream = list(stream) * (need // len(stream) + 1)  # short streams start over
    mean = sum(map(len, stream)) / len(stream)
    out, pos = [], 0
    for p in paras:
        real = [width(l) for l in p['lines']]
        rest = median(real[:-1])
        left = sum(map(len, p['lines']))
        lines = []
        while left:
            k = len(lines)
            room = real[k] if k < len(real) - 1 else rest
            line, used = [], 0
            while left:
                if fit and line and room - used < 2 * mean:
                    best = None
                    for j in range(pos, min(pos + 20, len(stream))):
                        n = used + 1 + len(stream[j])
                        if n <= room and (best is None or len(stream[j]) > len(stream[best])):
                            best = j
                    if best is not None:
                        stream[pos], stream[best] = stream[best], stream[pos]
                        line.append(stream[pos])
                        pos += 1
                        left -= 1
                    break
                w = stream[pos]
                n = used + len(w) + (1 if line else 0)
                if line and n > room:
                    break
                line.append(w)
                used = n
                pos += 1
                left -= 1
            lines.append(line)
        if pull and len(lines) > 1 and len(lines[-1]) == 1:
            lines[-2] += lines.pop()
        out.append({'page': p['page'], 'lang': p['lang'], 'lines': lines})
    return out


def widow(paras):
    """W, its page bootstrap CI and SE, lone count, paragraph count."""
    pages = {}
    for p in paras:
        c = pages.setdefault(p['page'], [0, 0])
        c[0] += len(p['lines'][-1]) == 1
        c[1] += 1
    cells = list(pages.values())
    rng = random.Random(SEED)
    boots = []
    for _ in range(BOOT):
        s = rng.choices(cells, k=len(cells))
        boots.append(sum(a for a, _ in s) / sum(b for _, b in s))
    boots.sort()
    hits, n = sum(a for a, _ in cells), len(paras)
    mb = sum(boots) / BOOT
    se = (sum((b - mb) ** 2 for b in boots) / (BOOT - 1)) ** 0.5
    return hits / n, boots[int(0.025 * BOOT)], boots[int(0.975 * BOOT) - 1], se, hits, n


def squeeze(paras):
    groups = {'short': [], 'long': []}
    for p in paras:
        w = [width(l) for l in p['lines']]
        if len(w) >= 4:
            groups['short' if len(p['lines'][-1]) <= 2 else 'long'].append(w[-2] / (sum(w[:-2]) / len(w[:-2])))
    return groups


def fmt(tag, paras):
    W, lo, hi, se, hits, n = widow(paras)
    return f'{tag}\tW={W:.6f}\tlo={lo:.6f}\thi={hi:.6f}\tse_boot={se:.6f}\thits={hits}\tn={n}', (W, lo, hi)


def show_squeeze(tag, paras):
    for k, v in squeeze(paras).items():
        m = sum(v) / len(v)
        se = (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5
        print(f'{tag}\tsqueeze_{k}\tratio={m:.6f}\tse={se:.6f}\tn={len(v)}')


def pours(ed, paras):
    own = [w for p in paras for l in p['lines'] for w in l]
    random.Random(SEED).shuffle(own)
    naibbe = words(open(os.path.join(ROOT, 'results/naibbe/sr_0.02.txt')).read())
    timm = words(open(os.path.join(DL, 'timm_gen/repo/executable/generate/generated_text.txt')).read())
    res = {}
    for src, stream in (('own', own), ('naibbe', naibbe), ('timm', timm)):
        for fit in (False, True):
            tag = f'{ed}\t{src}_{"fit" if fit else "greedy"}'
            line, res[tag] = fmt(tag, pour(paras, stream, fit))
            print(line)
    pulled = pour(paras, own, pull=True)
    line, wid = fmt(f'{ed}\town_greedy_pulled', pulled)
    print(line)
    show_squeeze(f'{ed}\town_greedy', pour(paras, own))
    W0 = sum(v[0] for v in res.values()) / 6
    Wc = wid[0]
    low = min(v[1] for v in res.values())
    print(f'{ed}\tgate\twidow_hi={wid[2]:.6f}\tlowest_lo={low:.6f}\tpass={wid[2] < low}')
    print(f'{ed}\tbar\tW0={W0:.6f}\tWc={Wc:.6f}\tbar={(W0 + Wc) / 2:.6f}')


def timm_own():
    lines = [words(l) for l in open(os.path.join(DL, 'timm_gen/repo/executable/generate/generated_text.txt'))]
    lines = [l for l in lines if l]
    last = [b for a, b in zip(lines, lines[1:]) if width(b) < 53 <= width(a)]
    print(f'timm\town_last_lines\tn={len(last)}\tlone={sum(len(l) == 1 for l in last)}')


def manuscript(ed, name, paras):
    print(fmt(f'{ed}\tvoynich', paras)[0])
    for lang in 'AB':
        print(fmt(f'{ed}\tvoynich_{lang}', [p for p in paras if p['lang'] == lang])[0])
    show_squeeze(f'{ed}\tvoynich', paras)
    for k in (1, 2, 3):
        print(f'{ed}\tlast_{k}\tn={sum(len(p["lines"][-1]) == k for p in paras)}')
    ends = lone = 0
    for raw in open(os.path.join(DL, 'ivtff', name), encoding='utf-8', errors='replace'):
        m = re.match(r'<f[^>]*,[^>]*>\s+(.*)', raw)
        if m and '<$>' in m.group(1):
            ends += 1
            lone += len(words(m.group(1))) == 1
    print(f'{ed}\tany_locus\tlone={lone}\tn={ends}')
    for tag, group in (('short', (1, 2, 3)), ('long', None)):
        for lang in ('all', 'A', 'B'):
            a, b = [], []
            for p in paras:
                w = [width(l) for l in p['lines']]
                n = len(p['lines'][-1])
                if len(w) < 5 or (lang != 'all' and p['lang'] != lang) or (n <= 3) != (group is not None):
                    continue
                base = sum(w[:-3]) / len(w[:-3])
                a.append(w[-3] / base)
                b.append(w[-2] / base)
            if a:
                print(f'{ed}\taddendum_{tag}_{lang}\ttwo_above={sum(a)/len(a):.6f}\tabove={sum(b)/len(b):.6f}\tn={len(a)}')


if __name__ == '__main__':
    for ed, name in EDS:
        paras = load(name)
        if sys.argv[1] == 'pours':
            pours(ed, paras)
        else:
            manuscript(ed, name, paras)
    if sys.argv[1] == 'manuscript':
        timm_own()
