"""Independent recount of T193 and T194 from ZL3b.

usage: python3.14 -I -B scripts/t1397_recount.py <ZL3b-n.txt> <outdir>
"""
import collections
import csv
import itertools
import random
import re
import sys

SEED = 1397
DRAWS = 100_000
GRID_DRAWS = 20_000
ORDER = ['a', 'o', 'i', 'd', 'y', 'l', 'e']


def load(path, braces='keep', comma='split', gap='split', loci='P', nonaz='drop'):
    out = []
    page = lang = None
    para = 0
    inside = False
    with open(path, encoding='utf-8') as f:
        for number, raw in enumerate(f, 1):
            raw = raw.rstrip('\n')
            if raw.startswith('#'):
                continue
            head = re.match(r'<(f[^.>]+)>\s*<!(.*)>', raw)
            if head:
                page = head.group(1)
                m = re.search(r'\$L=(\w)', head.group(2))
                lang = m.group(1) if m else None
                inside = False
                continue
            m = re.match(r'<f[^,>]+,(.)(\w)\w>\s+(.*)', raw)
            if not m:
                continue
            kind, text = m.group(2), m.group(3)
            if loci == 'P' and kind != 'P':
                continue
            starts, ends = '<%>' in text, '<$>' in text
            if starts or not inside:
                para += 1
                inside = True
            text = re.sub(r'<!.*?>', '', text).replace('<%>', '').replace('<$>', '')
            text = re.sub(r'<[-~]>', '.' if gap == 'split' else '', text)
            text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
            text = re.sub(r'\{([^}]*)\}', r'\1' if braces == 'keep' else '', text)
            if comma == 'join':
                text = text.replace(',', '')
            words = [w for w in re.split(r'[.,]', text.strip()) if w]
            if nonaz == 'drop':
                words = [w for w in words if re.fullmatch('[a-z]+', w)]
            out.append(dict(number=number, page=page, lang=lang, para=(page, para),
                            final=ends, words=words))
            if ends:
                inside = False
    return out


def split(word, ending):
    if ending == 'iin-or-last':
        cut = 3 if word.endswith('iin') else 1
    elif ending == 'last':
        cut = 1
    else:
        for suffix in ('iiin', 'iin', 'in'):
            if word.endswith(suffix):
                cut = len(suffix)
                break
        else:
            cut = 1
    return word[:-cut], word[-cut:]


def t193(lines, ending='iin-or-last', forms='same-stem', pool='token', pairs='all'):
    mid = [w for line in lines for w in line['words'][:-1]]
    by_stem = collections.defaultdict(collections.Counter)
    for w in mid:
        stem, end = split(w, ending)
        by_stem[stem][end] += 1
    cache = {}

    def counts(stem):
        """mid-line (iin, all) for a stem under the chosen meaning of its forms"""
        if stem not in cache:
            if forms == 'same-stem':
                c = by_stem.get(stem, {})
                cache[stem] = (c.get('iin', 0), sum(c.values()))
            else:
                hits = [w for w in mid if w.startswith(stem) and (forms != 'longer' or w != stem)]
                cache[stem] = (sum(w == stem + 'iin' for w in hits), len(hits))
        return cache[stem]

    groups = {True: collections.defaultdict(list), False: collections.defaultdict(list)}
    for line in lines:
        if not line['words']:
            continue
        last = line['words'][-1]
        is_m = last.endswith('m')
        stem = last[:-1] if is_m else split(last, ending)[0]
        if stem:
            groups[is_m][stem[-1]].append(stem)

    def share(stems):
        if pool == 'type':
            stems = sorted(set(stems))
        got = [counts(s) for s in stems]
        if pool == 'mean':
            rates = [a / b for a, b in got if b]
            return sum(rates) / len(rates) if rates else None
        total = sum(b for _, b in got)
        return sum(a for a, _ in got) / total if total else None

    rows = []
    for g in sorted(groups[True], key=lambda g: (-len(groups[True][g]), g)):
        n = len(groups[True][g])
        other = groups[False].get(g, [])
        if pairs == 'disjoint':
            other = [s for s in other if s not in set(groups[True][g])]
        a, b = share(groups[True][g]), share(other) if other else None
        rows.append((g, n, a, b))
    used = [(n, a - b) for _, n, a, b in rows if a is not None and b is not None]
    weighted = sum(n * d for n, d in used) / sum(n for n, _ in used)
    return rows, weighted


def glyphs(word, unit):
    if unit == 'letter':
        return len(word)
    return len(re.findall(r'c[tkpf]h|ch|sh|.', word))


def t194(lines, others='all', unit='letter'):
    paragraphs = collections.defaultdict(list)
    for line in lines:
        paragraphs[line['para']].append(line)
    cases = {'A': [], 'B': []}
    for members in paragraphs.values():
        body = [ln for ln in members if not ln['final'] and ln['words']]
        length = [sum(glyphs(w, unit) for w in ln['words'][:-1]) for ln in body]
        is_m = [ln['words'][-1].endswith('m') for ln in body]
        for i, line in enumerate(body):
            if not is_m[i] or len(line['words']) < 2 or line['lang'] not in cases:
                continue
            rest = [length[j] for j in range(len(body))
                    if j != i and (others == 'all' or not is_m[j])]
            if rest:
                cases[line['lang']].append((length[i], sum(rest) / len(rest), line['number']))
    return cases


def sign_flip(diffs, side, draws, seed=SEED):
    rng = random.Random(seed)
    total = sum(diffs)
    n = len(diffs)
    halves = []
    for start in range(0, n, 8):
        chunk = diffs[start:start + 8]
        halves.append([sum(d for k, d in enumerate(chunk) if mask >> k & 1) for mask in range(256)])
    hits = 0
    for _ in range(draws):
        bits = rng.getrandbits(8 * len(halves)).to_bytes(len(halves), 'little')
        flipped = 2 * sum(t[b] for t, b in zip(halves, bits)) - total
        if side == 'two':
            hits += abs(flipped) >= abs(total) - 1e-9
        elif side == 'greater' or total >= 0:
            hits += flipped >= total - 1e-9
        else:
            hits += flipped <= total + 1e-9
    return (hits + 1) / (draws + 1), hits


def summary(case, change):
    x = sum(c[0] for c in case) / len(case)
    m = sum(c[1] for c in case) / len(case)
    if change == 'ratio-of-means':
        rel = x / m - 1
    else:
        kept = [a / b - 1 for a, b, _ in case if b]
        rel = sum(kept) / len(kept)
    return len(case), x, m, rel


def pct(v):
    return '' if v is None else f'{100 * v:.4f}'


def main(path, outdir):
    lines = load(path)
    print('lines', len(lines), 'final', sum(ln['final'] for ln in lines),
          'paragraphs', len({ln['para'] for ln in lines}), flush=True)

    rows, weighted = t193(lines)
    with open(f'{outdir}/t193_counts.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['stem_ends_in', 'm_stems', 'share_m_pct', 'share_other_pct', 'difference_pct'])
        for g, n, a, b in rows:
            w.writerow([g, n, pct(a), pct(b), pct(None if a is None or b is None else a - b)])
        w.writerow(['weighted', sum(r[1] for r in rows), '', '', pct(weighted)])

    with open(f'{outdir}/t194_counts.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['language', 'lines', 'before', 'others', 'change_pct', 'p', 'hits', 'draws',
                    'lines_nonaz_kept', 'change_pct_nonaz_kept', 'p_nonaz_kept'])
        kept = t194(load(path, nonaz='keep'))
        for lang, case in t194(lines).items():
            n, x, m, rel = summary(case, 'ratio-of-means')
            p, hits = sign_flip([a - b for a, b, _ in case], 'two', DRAWS)
            k = summary(kept[lang], 'ratio-of-means')
            pk, _ = sign_flip([a - b for a, b, _ in kept[lang]], 'two', DRAWS)
            w.writerow([lang, n, f'{x:.4f}', f'{m:.4f}', pct(rel), f'{p:.5f}', hits, DRAWS,
                        k[0], pct(k[3]), f'{pk:.5f}'])

    grid(path, outdir)


def grid(path, outdir):
    loads = {}

    def loaded(**kw):
        key = tuple(sorted(kw.items()))
        if key not in loads:
            loads[key] = load(path, **kw)
        return loads[key]

    base = dict(braces='keep', comma='split', gap='split', loci='P')
    one_off = [{}, {'braces': 'drop'}, {'comma': 'join'}, {'gap': 'join'}, {'loci': 'all'}]
    target_t193 = {'a': (496, '33.6', '36.1'), 'o': (92, '0.6', '0.6'), 'i': (29, '2.5', '0.6')}
    with open(f'{outdir}/readings_t193.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['loader', 'ending', 'forms', 'pool', 'other_stems', 'n_a', 'm_a', 'other_a',
                    'weighted', 'table_top3_cells_matching'])
        for change in one_off:
            lines = loaded(**{**base, **change})
            for ending, forms, pool, pairs in itertools.product(
                    ('iin-or-last', 'iiin-iin-in', 'last'), ('same-stem', 'prefix', 'longer'),
                    ('token', 'mean', 'type'), ('all', 'disjoint')):
                if ending == 'last' and forms == 'same-stem':
                    continue
                rows, weighted = t193(lines, ending, forms, pool, pairs)
                by = {r[0]: r for r in rows}
                cells = 0
                for g, (n, a, b) in target_t193.items():
                    if g in by:
                        r = by[g]
                        cells += r[1] == n
                        cells += r[2] is not None and f'{100 * r[2]:.1f}' == a
                        cells += r[3] is not None and f'{100 * r[3]:.1f}' == b
                a = by['a']
                w.writerow([label(change), ending, forms, pool, pairs, a[1],
                            f'{100 * a[2]:.2f}', f'{100 * a[3]:.2f}', f'{100 * weighted:.2f}', cells])

    with open(f'{outdir}/readings_t194.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['loader', 'others', 'unit', 'change', 'side', 'language', 'lines', 'before',
                    'others_mean', 'change_pct', 'p'])
        for change in one_off:
            lines = loaded(**{**base, **change})
            for others, unit in itertools.product(('all', 'non-m'), ('letter', 'composite')):
                for lang, case in t194(lines, others, unit).items():
                    ps = {side: sign_flip([a - b for a, b, _ in case], side, GRID_DRAWS)[0]
                          for side in ('two', 'greater', 'observed')}
                    for how, side in itertools.product(('ratio-of-means', 'mean-of-ratios'), ps):
                        n, x, m, rel = summary(case, how)
                        w.writerow([label(change), others, unit, how, side, lang, n, f'{x:.2f}',
                                    f'{m:.2f}', f'{100 * rel:.2f}', f'{ps[side]:.4f}'])


def label(change):
    return ';'.join(f'{k}={v}' for k, v in change.items()) or 'base'


if __name__ == '__main__':
    main(*sys.argv[1:3])
