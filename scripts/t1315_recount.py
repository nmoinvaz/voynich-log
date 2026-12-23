"""Recount of words split across line breaks: line-end + next line-start as one mid-line word."""
import os, re, random, statistics, collections

DL = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
DRAWS, SEED = 1000, 1315


def words(text):
    text = text.replace('<->', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', text)
    text = re.sub(r'@\d+;', '@', text).replace('{', '').replace('}', '')
    return [w for w in re.split(r'[.,\s]+', text) if w]


def pages(name):
    """page -> (section, [(words, starts_paragraph, ends_paragraph)])"""
    out = {}
    with open(f'{DL}/{name}.txt', encoding='latin-1') as f:
        for line in f:
            head = re.match(r'<(f\w+)>\s+<!(.*)>', line)
            if head:
                sec = re.search(r'\$L=(\w)', head[2])
                out[head[1]] = (sec[1] if sec else None, [])
                continue
            m = re.match(r'<(f\w+)\.\w+,.(\w)\w>\s+(.*)', line)
            if m and m[2] == 'P':
                out[m[1]][1].append((words(m[3]), '<%>' in m[3], '<$>' in m[3]))
    return out


def score(data, secs):
    mid = collections.Counter()
    breaks = []
    for page, (sec, lines) in data.items():
        if sec not in secs:
            continue
        for w, _, _ in lines:
            mid.update(w[1:-1])
        for a, b in zip(lines, lines[1:]):
            if a[2] or b[1] or not a[0] or not b[0]:
                continue
            x, y = a[0][-1], b[0][0]
            if '?' in x + y or '@' in x + y:
                continue
            breaks.append((page, x, y))
    vocab = {w for w, n in mid.items() if n >= 2}
    bypage = collections.defaultdict(list)
    for page, x, y in breaks:
        bypage[page].append(y)
    pools = []
    for page, ys in bypage.items():
        xs = [x for p, x, _ in breaks if p == page]
        for i, x in enumerate(xs):
            others = ys[:i] + ys[i + 1:] or [ys[i]]
            pools.append([x + y in vocab for y in others])
    n = len(breaks)
    joined = sum(x + y in vocab for _, x, y in breaks)
    rng = random.Random(SEED)
    draws = [sum(p[int(rng.random() * len(p))] for p in pools) / n for _ in range(DRAWS)]
    null, sd = statistics.fmean(draws), statistics.stdev(draws)
    return dict(breaks=n, count=joined, joined=joined / n, null=null, sd=sd,
                excess=joined / n - null, z=(joined / n - null) / sd,
                exact_null=sum(sum(p) / len(p) for p in pools) / n)


def rows():
    for tr, name in (('ZL', 'ZL3b-n'), ('IT', 'IT2a-n')):
        data = pages(name)
        for label, secs in (('A+B', 'AB'), ('A', 'A'), ('B', 'B')):
            yield f'{tr} {label}', score(data, set(secs))


if __name__ == '__main__':
    print('row breaks count joined null sd excess z exact_null')
    for label, r in rows():
        print(f"{label:7} {r['breaks']} {r['count']} {r['joined']:.4f} {r['null']:.4f} "
              f"{r['sd']:.5f} {r['excess']:+.4f} {r['z']:+.2f} {r['exact_null']:.5f}")
