"""Recount of the PC1 split of Voynich pages by common-word frequencies.

usage: t1418_recount.py ZL3b-n.txt OUTDIR
"""
import collections
import csv
import math
import pathlib
import re
import sys


def clean(text, braces):
    text = re.sub(r'<[-~]>', '.', text)
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    if braces == 'delete':
        text = re.sub(r'\{[^}]*\}', '', text)
    else:
        text = text.replace('{', '').replace('}', '')
    return text.replace("'", '')


def pages(path, braces):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        head = re.match(r'<(f\w+)>\s*(.*)', line)
        if head:
            lang = re.search(r'\$L=(\w)', head.group(2))
            out.append((head.group(1), lang.group(1) if lang else None, []))
            continue
        locus = re.match(r'<f\w+\.\w+,[^>]*>\s*(.*)', line)
        if locus:
            words = re.split(r'[.,\s]+', clean(locus.group(1), braces))
            out[-1][2].extend(w for w in words if re.fullmatch('[a-z]+', w))
    return [p for p in out if p[1] in ('A', 'B') and len(p[2]) >= 50]


def features(docs):
    total = collections.Counter(w for _, _, ws in docs for w in ws)
    vocab = sorted(total, key=lambda w: (-total[w], w))[:50]
    rows = []
    for _, _, ws in docs:
        c = collections.Counter(ws)
        rows.append([c[w] / len(ws) for w in vocab])
    cols = []
    for col in zip(*rows):
        mean = math.fsum(col) / len(col)
        sd = math.sqrt(math.fsum((x - mean) ** 2 for x in col) / len(col))
        cols.append([(x - mean) / sd for x in col])
    return vocab, [list(r) for r in zip(*cols)]


def pc1(z):
    n, k = len(z), len(z[0])
    cov = [[math.fsum(r[i] * r[j] for r in z) / n for j in range(k)] for i in range(k)]
    v = [1 / math.sqrt(k)] * k
    for step in range(100000):
        w = [math.fsum(a * b for a, b in zip(row, v)) for row in cov]
        norm = math.sqrt(math.fsum(x * x for x in w))
        w = [x / norm for x in w]
        moved = max(abs(a - b) for a, b in zip(v, w))
        v = w
        if moved < 1e-13:
            break
    return [math.fsum(a * b for a, b in zip(r, v)) for r in z], norm, step + 1


def em(x):
    n = len(x)
    s = sorted(x)
    halves = (s[:n // 2], s[n // 2:])
    mu = [math.fsum(h) / len(h) for h in halves]
    var = [math.fsum((a - m) ** 2 for a in h) / len(h) for h, m in zip(halves, mu)]
    pi = [0.5, 0.5]
    last = -math.inf
    for step in range(100000):
        resp, ll = [], 0.0
        for a in x:
            d = [pi[k] * math.exp(-(a - mu[k]) ** 2 / (2 * var[k])) / math.sqrt(2 * math.pi * var[k])
                 for k in (0, 1)]
            t = d[0] + d[1]
            ll += math.log(t)
            resp.append(d[1] / t)
        if abs(ll - last) < 1e-12:
            break
        last = ll
        for k in (0, 1):
            r = resp if k else [1 - p for p in resp]
            nk = math.fsum(r)
            pi[k] = nk / n
            mu[k] = math.fsum(p * a for p, a in zip(r, x)) / nk
            var[k] = math.fsum(p * (a - mu[k]) ** 2 for p, a in zip(r, x)) / nk
    d = math.sqrt(2) * abs(mu[0] - mu[1]) / math.sqrt(var[0] + var[1])
    return d, resp, mu, var, pi, ll, step


def run(path, braces):
    docs = pages(path, braces)
    vocab, z = features(docs)
    scores, eigen, _ = pc1(z)
    d, resp, mu, var, pi, ll, steps = em(scores)
    cluster = [int(p > 0.5) for p in resp]
    same = sum(c == (lab == 'B') for c, (_, lab, _) in zip(cluster, docs))
    agree = max(same, len(docs) - same)
    flip = agree != same
    summary = {
        'braces': braces, 'pages': len(docs),
        'pages_a': sum(p[1] == 'A' for p in docs), 'pages_b': sum(p[1] == 'B' for p in docs),
        'words': sum(len(p[2]) for p in docs), 'eigenvalue': eigen, 'ashman_d': d,
        'agree_pages': agree, 'agreement': agree / len(docs), 'mean_0': mu[0], 'mean_1': mu[1],
        'sd_0': math.sqrt(var[0]), 'sd_1': math.sqrt(var[1]), 'weight_1': pi[1],
        'loglik': ll, 'em_steps': steps,
    }
    rows = [(name, lab, len(ws), f'{s:.10f}', c, int((c ^ flip) != (lab == 'B')))
            for (name, lab, ws), s, c in zip(docs, scores, cluster)]
    return summary, vocab, rows


def write(path, header, rows):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def main():
    source, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    results = [run(source, b) for b in ('keep', 'delete')]
    write(out / 'summary.csv', results[0][0], [r[0].values() for r in results])
    for summary, vocab, rows in results:
        tag = summary['braces']
        write(out / f'pages_{tag}.csv', ('page', 'language', 'words', 'pc1', 'cluster', 'miss'), rows)
        write(out / f'vocab_{tag}.csv', ('rank', 'word'), enumerate(vocab, 1))
        print(summary)


if __name__ == '__main__':
    main()
