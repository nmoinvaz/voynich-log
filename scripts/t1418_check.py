"""Recount under the reviewed conventions, the effect of each unstated step, and the checks.

usage: t1418_check.py ZL3b-n.txt OUTDIR
"""
import collections
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1418_recount as blind  # noqa: E402

REVIEWED = dict(loci='paragraph', names='numbered', ties='first', tilde='join', pc='fixed',
                fit='fixed', quote='drop', unlabelled='drop', braces='keep')
NATURAL = dict(loci='all', names='all', ties='spelling', tilde='break', pc='converged',
               fit='converged', quote='strip', unlabelled='drop', braces='keep')


def pages(path, o):
    lang, words = {}, {}
    name = r'f\d+[rv]\d?' if o['names'] == 'numbered' else r'f\w+'
    kind = r'[@+*=~&]?P\w?' if o['loci'] == 'paragraph' else r'[^>]*'
    for line in open(path, encoding='utf-8'):
        head = re.match(rf'<({name})>\s.*\$L=([AB])', line)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(rf'<({name})\.\d+,{kind}>\s*(.*)', line.rstrip('\n'))
        if not locus:
            continue
        text = locus[2] if o['tilde'] == 'break' else locus[2].replace('<~>', '')
        if o['quote'] == 'drop':
            text = text.replace("'", '?')
        found = re.split(r'[.,\s]+', blind.clean(text, o['braces']))
        words.setdefault(locus[1], []).extend(w for w in found if re.fullmatch('[a-z]+', w))
    return [(p, lang.get(p, '-'), ws) for p, ws in words.items()
            if (p in lang or o['unlabelled'] == 'fit') and len(ws) >= 50]


def features(docs, ties):
    if ties == 'spelling':
        return blind.features(docs)
    total = collections.Counter(w for _, _, ws in docs for w in ws)
    vocab = [w for w, _ in total.most_common(50)]
    rows = [[collections.Counter(ws)[w] / len(ws) for w in vocab] for _, _, ws in docs]
    cols = []
    for col in zip(*rows):
        mean = math.fsum(col) / len(col)
        sd = math.sqrt(math.fsum((x - mean) ** 2 for x in col) / len(col)) or 1
        cols.append([(x - mean) / sd for x in col])
    return vocab, [list(r) for r in zip(*cols)]


def pc_fixed(z):
    k = len(z[0])
    cov = [[sum(r[a] * r[b] for r in z) / len(z) for b in range(k)] for a in range(k)]
    v = [1 + .01 * j for j in range(k)]
    for _ in range(300):
        w = [sum(cov[a][b] * v[b] for b in range(k)) for a in range(k)]
        norm = sum(x * x for x in w) ** .5
        v = [x / norm for x in w]
    return [sum(r[j] * v[j] for j in range(k)) for r in z]


def fit_fixed(x):
    """500 EM steps from the quartiles with unit spreads."""
    s = sorted(x)
    mu = [s[len(s) // 4], s[3 * len(s) // 4]]
    sd, pi = [1.0, 1.0], [.5, .5]
    for _ in range(500):
        first = []
        for a in x:
            d = [pi[i] / sd[i] * math.exp(-.5 * ((a - mu[i]) / sd[i]) ** 2) for i in (0, 1)]
            first.append(d[0] / (sum(d) or 1e-300))
        for i, r in ((0, first), (1, [1 - q for q in first])):
            n = sum(r) or 1e-9
            mu[i] = sum(q * a for q, a in zip(r, x)) / n
            sd[i] = max((sum(q * (a - mu[i]) ** 2 for q, a in zip(r, x)) / n) ** .5, 1e-3)
            pi[i] = n / len(x)
    d = 2 ** .5 * abs(mu[0] - mu[1]) / (sd[0] ** 2 + sd[1] ** 2) ** .5
    return d, [q > .5 for q in first]


def run(path, o):
    docs = pages(path, o)
    vocab, z = features(docs, o['ties'])
    scores = pc_fixed(z) if o['pc'] == 'fixed' else blind.pc1(z)[0]
    if o['fit'] == 'fixed':
        d, cluster = fit_fixed(scores)
    else:
        d, resp = blind.em(scores)[:2]
        cluster = [p > .5 for p in resp]
    labelled = [c == (lab == docs[0][1]) for c, (_, lab, _) in zip(cluster, docs) if lab != '-']
    same = sum(labelled)
    agree = max(same, len(labelled) - same)
    flip = agree != same
    rows = [(p, lab, len(ws), f'{s:.10f}', int(c), int((c ^ flip) != (lab == docs[0][1])))
            for (p, lab, ws), s, c in zip(docs, scores, cluster)]
    return len(docs), d, agree, agree / len(labelled), vocab, rows


def main():
    source, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    cases = [('reviewed', REVIEWED), ('natural', NATURAL),
             ('reviewed_braces_deleted', dict(REVIEWED, braces='delete'))]
    for step in ('loci', 'names', 'ties', 'tilde', 'quote', 'pc', 'fit'):
        cases.append((f'reviewed_but_natural_{step}', dict(REVIEWED, **{step: NATURAL[step]})))
    done = {name: run(source, o) for name, o in cases}
    cases.append(('reviewed_but_unlabelled_pages_fitted', dict(REVIEWED, unlabelled='fit')))
    done[cases[-1][0]] = run(source, cases[-1][1])
    blind.write(out / 'variants.csv', ('case', 'pages', 'ashman_d', 'agree_pages', 'agreement'),
                [(k, n, repr(d), a, repr(q)) for k, (n, d, a, q, _, _) in done.items()])
    n, d, agree, share, vocab, rows = done['reviewed']
    blind.write(out / 'pages.csv', ('page', 'language', 'words', 'pc1', 'cluster', 'miss'), rows)
    blind.write(out / 'vocab.csv', ('rank', 'word'), enumerate(vocab, 1))

    report = 'results/t093_094_145_146_148.md'
    ledger = 'findings.csv:154'
    checks = []

    def check(name, target, got, tolerance, deciding, ok, where):
        checks.append((name, target, got, tolerance, deciding,
                       'not run' if ok is None else 'yes' if ok else 'no', where))

    check('report table: Voynich pages', 190, n, 'exact', 'yes', n == 190, f'{report}:7')
    check('report table: Ashman D', '3.14', f'{d:.2f}', 'last printed digit', 'yes',
          f'{d:.2f}' == '3.14', f'{report}:7')
    check('report table: agreement', '98%', f'{share:.0%}', 'last printed digit', 'yes',
          f'{share:.0%}' == '98%', f'{report}:7')
    check('report tuple: agreement', '0.9842105263157894', repr(share), '1e-12', 'yes',
          abs(share - 0.9842105263157894) <= 1e-12, f'{report}:11')
    check('report tuple: Ashman D', '3.1362629805571256', repr(d), '1e-12 (flag only)', 'no',
          abs(d - 3.1362629805571256) <= 1e-12, f'{report}:11')
    check('report tuple: pages', 190, n, 'exact', 'yes', n == 190, f'{report}:11')
    check('F153: pages', 190, n, 'exact', 'yes', n == 190, ledger)
    check('F153: Ashman D', '3.14', f'{d:.2f}', 'last printed digit', 'yes',
          f'{d:.2f}' == '3.14', ledger)
    check('F153: agreement', '98%', f'{share:.0%}', 'last printed digit', 'yes',
          f'{share:.0%}' == '98%', ledger)
    check('bimodal call D > 2', 'yes', 'yes' if d > 2 else 'no', 'same call', 'yes', d > 2, ledger)
    check('F153: verdict', 'supported', 'supported' if d > 2 else 'refuted', 'same call', 'yes',
          d > 2, ledger)
    for name, target, where in (
            ('Latin+Italian pages', 200, f'{report}:5'), ('Latin+Italian D', '12.72', f'{report}:5'),
            ('Latin+Italian agreement', '100%', f'{report}:5'),
            ('Latin halves pages', 200, f'{report}:6'), ('Latin halves D', '1.86', f'{report}:6'),
            ('Latin halves agreement', '73%', f'{report}:6'),
            ('controls pass', 'yes', f'{report}:9'), ('F153: Latin+Italian D', '12.7', ledger),
            ('F153: Latin+Italian agreement', '100%', ledger), ('F153: Latin halves D', '1.86', ledger)):
        check(name, target, '', 'out of scope', 'no', None, where)
    blind.write(out / 'checks.csv',
                ('name', 'T093', 'recount', 'tolerance', 'deciding', 'pass', 'where'), checks)
    for row in checks:
        if row[5] != 'not run':
            print(row)
    for k, (n, d, a, q, _, _) in done.items():
        print(k, n, repr(d), a, repr(q))


if __name__ == '__main__':
    main()
