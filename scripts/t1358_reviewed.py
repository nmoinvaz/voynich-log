#!/usr/bin/env python3
"""T171 recount under the reviewed code's conventions, in this recount's own code.

Usage: <dl> <outdir> recount|effects|replay
Each switch in CODE is one step the report leaves open; FIRST holds the first-pass choice.
"""
import csv
import html
import json
import math
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SHARES = (0, .10, .25, .50, .75, 1.0)
MARKS = 1500
CLOGC = [0.0] + [c * math.log2(c) for c in range(1, 20000)]

# name: (code's choice, first-pass choice)
STEPS = {
    'loci': ('paragraph', 'all'),
    'gap': ('space', 'break'),
    'glyphs': ('benches', 'letters'),
    'unreadable': ('word', 'glyph'),
    'clear165': ('any', 'dot'),
    'latin_text': ('first40000', 'all_by_verse'),
    'latin_pools': ('keep_marked', 'drop_marked'),
    'marks': ('nested', 'per_share'),
    'curve_draws': ('shared', 'per_share'),
    'shuffles': (5, 1),
    'boot_draws': (3, 1),
    'outside': ('dropped', 'clamped'),
}
CODE = {k: v[0] for k, v in STEPS.items()}

ALL_LOCI = re.compile(r'^<(f[^.>,]+\.\d+[a-z]?),[^>]*>\s*(.*)$')
P_LOCI = re.compile(r'^<(f\d+[rv]\d?\.\d+),[@+*=~&]?P\w?>\s*(.*)$')


def glyphs_of(word, conv):
    word = word.replace('{', '').replace('}', '')
    pattern = r'cth|ckh|cph|cfh|ch|sh|[a-z]' if conv['glyphs'] == 'benches' else r'[a-z]'
    if conv['unreadable'] == 'word':
        return re.findall(pattern, word) if re.fullmatch(r'[a-z]+', word) else [None]
    tokens = re.findall(r'@\d+;|' + pattern + r'|\S', word, re.I)
    return [t.lower() if t.isascii() and t.isalpha() else None for t in tokens]


def parse_line(text, conv):
    """Segments of words; each word is (separator before it, glyph list)."""
    gap = '.' if conv['gap'] == 'space' else '|'
    text = re.sub(r'<[^>]*>', lambda m: gap if m[0] == '<->' else '|' if m[0] == '<~>'
                  and conv['gap'] == 'break' else '', text)
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text)
    segments = []
    for part in text.split('|'):
        words, sep = [], ''
        for piece in re.split(r'([.,])', part):
            if piece in ('.', ','):
                sep = piece if sep != '.' else sep
            elif piece.strip():
                words.append((sep, glyphs_of(piece, conv)))
                sep = ''
        if words:
            segments.append(words)
    return segments


def read_ivtff(path, conv):
    pattern = P_LOCI if conv['loci'] == 'paragraph' else ALL_LOCI
    loci = {}
    for line in path.read_text(encoding='utf-8' if conv['loci'] == 'paragraph' else 'latin-1').splitlines():
        found = pattern.match(line)
        if found:
            loci[found[1]] = parse_line(found[2], conv)
    return loci


def uncertain_classes(zl):
    mark, space, within = [], [], []
    for segments in zl.values():
        for words in segments:
            for (_, a), (sep, b) in zip(words, words[1:]):
                if a[-1] and b[0]:
                    (mark if sep == ',' else space).append((a[-1], b[0]))
            for _, word in words:
                within.extend((x, y) for x, y in zip(word, word[1:]) if x and y)
    return {'mark': mark, 'space': space, 'within': within}


def flat(segments):
    """Glyphs, {position: separator} and the segment breaks of a line."""
    seq, seps, breaks = [], {}, []
    for words in segments:
        start = len(seq)
        for sep, word in words:
            if len(seq) > start:
                seps[len(seq)] = sep
            seq += word
        breaks.append(len(seq))
    return seq, seps, breaks


def disputed_classes(zl, it, conv):
    mark, space, within = [], [], []
    for locus, segments in zl.items():
        if locus not in it:
            continue
        a, sa, ka = flat(segments)
        b, sb, kb = flat(it[locus])
        if conv['unreadable'] == 'word' and None in a + b:
            continue
        if a != b or ka != kb:
            continue
        for i in range(1, len(a)):
            if i in ka or not (a[i - 1] and a[i]):
                continue
            pair = (a[i - 1], a[i])
            one, two = sa.get(i), sb.get(i)
            if one and two:
                if conv['clear165'] == 'any' or one == two == '.':
                    space.append(pair)
            elif one or two:
                mark.append(pair)
            else:
                within.append(pair)
    return {'mark': mark, 'space': space, 'within': within}


def latin_pools(dl, conv):
    raw = (dl / 'bible' / 'Latin.xml').read_text(encoding='utf-8')
    space, within = [], []
    if conv['latin_text'] == 'first40000':
        words = []
        for seg in re.findall(r'<seg(?:\s[^>]*)?>(.*?)</seg>', raw, re.S):
            cur = ''
            for ch in unicodedata.normalize('NFC', html.unescape(seg).lower()) + ' ':
                if unicodedata.category(ch)[0] in 'LM':
                    cur += ch
                elif cur:
                    words.append(cur)
                    cur = ''
            if len(words) >= 40000:
                break
        words = words[:40000]
        space = [(a[-1], b[0]) for a, b in zip(words, words[1:])]
        within = [p for w in words for p in zip(w, w[1:])]
    else:
        for seg in re.findall(r'<seg[^>]*>(.*?)</seg>', raw, re.S):
            words = re.findall(r'[a-z]+', seg.lower())
            space += [(a[-1], b[0]) for a, b in zip(words, words[1:])]
            within += [p for w in words for p in zip(w, w[1:])]
    return space, within


def excess(pairs, shufflers):
    left = [a for a, _ in pairs]
    base = 0.0
    for rng in shufflers:
        right = [b for _, b in pairs]
        rng.shuffle(right)
        base += math.fsum(map(CLOGC.__getitem__, Counter(zip(left, right)).values()))
    return (math.fsum(map(CLOGC.__getitem__, Counter(pairs).values())) - base / len(shufflers)) / len(pairs)


class OwnSeeds:
    def __init__(self, seed, conv):
        self.seed, self.conv = seed, conv

    def rng(self, label):
        return random.Random(f'{self.seed} {label}')

    def shufflers(self, rng):
        return [rng] * self.conv['shuffles']


class CodeSeeds:
    """The seeds scripts/t170_176.py and t162_169.py use."""

    def __init__(self, conv):
        self.conv = conv

    def shufflers(self, rng):
        return [random.Random(s) for s in range(5)]


def mean_excess(pool, n, draws, rng, seeds):
    total = 0.0
    for _ in range(draws):
        total += excess(rng.sample(pool, n), seeds.shufflers(rng))
    return total / draws


def unmarked(pool, marked, n, rng):
    picked = rng.sample(range(len(pool)), n + len(marked))
    return [pool[i] for i in picked if i not in marked][:n]


def read_share(r, curve, conv):
    for (s0, r0), (s1, r1) in zip(curve, curve[1:]):
        if r0 <= r <= r1:
            return s0 + (s1 - s0) * (r - r0) / (r1 - r0)
    if conv['outside'] == 'dropped':
        return float('nan')
    return 0.0 if r < curve[0][1] else 1.0


def latin_curve(pools, seeds, conv):
    space, within = pools
    rng = seeds.rng('placement')
    nested_on = rng.sample(range(len(space)), MARKS)
    nested_in = rng.sample(range(len(within)), MARKS)
    curve, detail, cache = [], {}, {}
    for share in SHARES:
        k = int(MARKS * share)
        if conv['marks'] == 'nested':
            on_at, in_at = nested_on[:MARKS - k], nested_in[:k]
        else:
            own = seeds.rng(f'placement {share}')
            on_at = own.sample(range(len(space)), MARKS - k)
            in_at = own.sample(range(len(within)), k)
        mark = [within[i] for i in in_at] + [space[i] for i in on_at]
        means = {'mark': mean_excess(mark, MARKS, 20, seeds.rng(f'mark {share}'), seeds)}
        for name, pool, marked in (('space', space, set(on_at)), ('within', within, set(in_at))):
            tag = 'all' if conv['curve_draws'] == 'shared' else share
            draw = seeds.rng(f'{name} {tag}')
            if conv['latin_pools'] == 'keep_marked':
                if tag not in cache or name not in cache[tag]:
                    cache.setdefault(tag, {})[name] = mean_excess(pool, MARKS, 20, draw, seeds)
                means[name] = cache[tag][name]
            else:
                means[name] = statistics.fmean(
                    excess(unmarked(pool, marked, MARKS, draw), seeds.shufflers(draw)) for _ in range(20))
        curve.append((share, (means['mark'] - means['space']) / (means['within'] - means['space'])))
        detail[share] = means
    return curve, detail


def voynich_r(classes, label, seeds):
    n = min(map(len, classes.values()))
    means = {name: mean_excess(pool, n, 20, seeds.rng(f'{label} {name}'), seeds)
             for name, pool in classes.items()}
    return (means['mark'] - means['space']) / (means['within'] - means['space']), means


def one_repetition(seed, comma, one, pools, conv):
    seeds = OwnSeeds(seed, conv)
    curve, detail = latin_curve(pools, seeds, conv)
    out = {}
    for share, r in curve:
        out[f'curve_{round(share * 100)}'] = r
        for name, value in detail[share].items():
            out[f'latin_{round(share * 100)}_{name}'] = value
    for label, classes in (('comma', comma), ('one', one)):
        r, means = voynich_r(classes, label, seeds)
        out[f'{label}_r'] = r
        share = read_share(r, curve, conv)
        out[f'{label}_share'] = 0.0 if math.isnan(share) and r < curve[0][1] else 1.0 if math.isnan(share) else share
        for name, value in means.items():
            out[f'{label}_{name}'] = value
    n = min(map(len, comma.values()))
    shares, below = [], 0
    for d in range(20):
        rng = seeds.rng(f'boot {d}')
        sub = rng.choices(comma['mark'], k=len(comma['mark']))
        es = mean_excess(comma['space'], n, conv['boot_draws'], rng, seeds)
        ei = mean_excess(comma['within'], n, conv['boot_draws'], rng, seeds)
        r = (mean_excess(sub, n, conv['boot_draws'], rng, seeds) - es) / (ei - es)
        below += r < out['comma_r']
        shares.append(read_share(r, curve, conv))
    kept = [s for s in shares if not math.isnan(s)]
    out['boot_lo'], out['boot_hi'] = min(kept), max(kept)
    out['boot_dropped'] = 20 - len(kept)
    out['boot_r_below_point'] = below
    return out


def load(dl, conv):
    zl = read_ivtff(dl / 'ivtff' / 'ZL3b-n.txt', conv)
    it = read_ivtff(dl / 'ivtff' / 'IT2a-n.txt', conv)
    return uncertain_classes(zl), disputed_classes(zl, it, conv), latin_pools(dl, conv)


def recount(dl, conv, reps):
    comma, one, pools = load(dl, conv)
    counts = {'comma': {k: len(v) for k, v in comma.items()}, 'one': {k: len(v) for k, v in one.items()},
              'latin': {'space': len(pools[0]), 'within': len(pools[1])}}
    runs = [one_repetition(seed, comma, one, pools, conv) for seed in range(reps)]
    values = {k: {'mean': statistics.fmean(r[k] for r in runs), 'sd': statistics.stdev(r[k] for r in runs)}
              for k in runs[0]}
    return {'reps': reps, 'counts': counts, 'values': values}


def replay(dl):
    """T171 with the code's own seeds, to show that the conventions above are all of them."""
    conv = CODE
    comma, one, (space, within) = load(dl, conv)
    seeds = CodeSeeds(conv)
    placement = random.Random(21)
    on = placement.sample(space, MARKS)
    inside = placement.sample(within, MARKS)

    def fixed(pool, n, seed, draws=20):
        return mean_excess(pool, n, draws, random.Random(seed), seeds)

    curve = []
    for share in SHARES:
        k = int(MARKS * share)
        es, ei = fixed(space, MARKS, 1), fixed(within, MARKS, 2)
        curve.append((share, (fixed(inside[:k] + on[:MARKS - k], MARKS, 0) - es) / (ei - es)))
    shares, rs = [], []
    for d in range(20):
        rb = random.Random(d)
        sub = [rb.choice(comma['mark']) for _ in comma['mark']]
        n = min(len(sub), len(comma['space']), len(comma['within']))
        es, ei = fixed(comma['space'], n, d, 3), fixed(comma['within'], n, d + 50, 3)
        r = (fixed(sub, n, d + 99, 3) - es) / (ei - es)
        rs.append(r)
        shares.append(read_share(r, curve, conv))
    kept = sorted(s for s in shares if not math.isnan(s))
    out = {'curve': curve, 'comma_share': read_share(0.2746, curve, conv), 'boot_lo': kept[0],
           'boot_hi': kept[-1], 'one_share': read_share(0.2651, curve, conv)}
    for label, classes in (('comma', comma), ('one', one)):
        n = min(map(len, classes.values()))
        means = {name: fixed(classes[name], n, seed) for name, seed in (('mark', 0), ('space', 1), ('within', 2))}
        out[label] = {'spots': len(classes['mark']), **means,
                      'r': (means['mark'] - means['space']) / (means['within'] - means['space'])}
    out['boot_dropped'] = 20 - len(kept)
    out['boot_r_below_point'] = sum(r < out['comma']['r'] for r in rs)
    return out


KEYS = ('curve_0', 'curve_10', 'curve_25', 'curve_50', 'curve_75', 'curve_100', 'comma_r', 'one_r',
        'comma_share', 'boot_lo', 'boot_hi', 'one_share')


def effects(dl, out, reps=10):
    """Each step put back alone to the first-pass choice."""
    base = recount(dl, CODE, reps)
    with open(out / 'unstated.csv', 'w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(('step', 'code', 'first_pass', 'value', 'under_code', 'with_first_pass', 'change'))
        for step, (code, first) in STEPS.items():
            other = recount(dl, {**CODE, step: first}, reps)
            moved = []
            for kind, key in [('spots', 'comma'), ('spots', 'one')] + [('value', k) for k in KEYS]:
                if kind == 'spots':
                    a, b = base['counts'][key]['mark'], other['counts'][key]['mark']
                    name, change = f'{key}_spots', b - a
                else:
                    a, b = round(base['values'][key]['mean'], 4), round(other['values'][key]['mean'], 4)
                    name, change = key, round(b - a, 4)
                if change:
                    moved.append(name)
                    writer.writerow((step, code, first, name, a, b, change))
            if not moved:
                writer.writerow((step, code, first, '(none)', '', '', 0))
            print(step, 'moved', len(moved), flush=True)


def main():
    dl, out, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    if mode == 'effects':
        effects(dl, out)
        return
    result = recount(dl, CODE, 40) if mode == 'recount' else replay(dl)
    name = 'values.json' if mode == 'recount' else 'replay.json'
    (out / name).write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result.get('counts', result)))
    for key, value in result.get('values', {}).items():
        print(f"{key:22s} {value['mean']:+.4f} {value['sd']:.4f}")


if __name__ == '__main__':
    main()
