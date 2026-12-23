"""Recount under the reviewed reader's conventions: t1341_reviewed.py <ivtff dir> <out dir>"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1341_count as base  # noqa: E402

SWITCHES = {
    'pages': 'only pages named f<number><r or v> are read, so fRos is left out',
    'at_start': 'an @ locus also starts a paragraph',
    'no_end': '<$> does not end a paragraph; only a new start or a new page does',
    'tilde': '<~> joins the two words instead of splitting them',
    'letters': 'only all a-z words count and a line with none is dropped (with any <%> on it)',
    'a_first': 'all Currier A paragraphs come before all B paragraphs (order of the draws)',
}


def load(path, on):
    paragraphs, header, current = [], {}, None
    for number, raw in enumerate(open(path, encoding='utf-8'), 1):
        if raw.startswith('#'):
            continue
        head = re.match(r'<(f[A-Za-z0-9]+)>\s*(<!.*?>)?', raw)
        if head:
            current = None
            meta = dict(re.findall(r'\$(\w)=(\w+)', head.group(2) or ''))
            if 'pages' not in on or re.fullmatch(r'f\d+[rv]\d?', head.group(1)):
                header[head.group(1)] = meta
            continue
        locus = re.match(r'<([A-Za-z0-9]+)\.\d+[a-z]?,(.)(\w)(\w)[^>]*>\s*(.*)', raw)
        if not locus or locus.group(3) != 'P':
            continue
        page, text = locus.group(1), locus.group(5)
        lang = header.get(page, {}).get('L')
        if lang not in ('A', 'B'):
            continue
        start = '<%>' in text or ('at_start' in on and locus.group(2) == '@')
        if 'letters' in on:
            clean = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text).replace('<->', '.')
            if 'tilde' not in on:
                clean = clean.replace('<~>', '.')
            clean = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', clean)).replace(',', '.')
            word = next((w for w in clean.split('.') if re.fullmatch('[a-z]+', w)), None)
            if word is None:
                continue
        else:
            word = base.first_word(text.replace('<~>', '') if 'tilde' in on else text)
        if start or current is None or current['page'] != page:
            current = {'page': page, 'quire': header[page].get('Q', '?'), 'lang': lang, 'words': [], 'lines': []}
            paragraphs.append(current)
        current['words'].append(word)
        current['lines'].append(number)
        if 'no_end' not in on and '<$>' in text:
            current = None
    if 'a_first' in on:
        paragraphs.sort(key=lambda p: p['lang'])
    return paragraphs


def exact_values(paragraphs):
    seqs = [base.labels(p['words'], 'q', 'ch') for p in paragraphs]
    both = [s for s in seqs if 1 in s and 2 in s]
    out = {}
    for lag in (1, 2, 3):
        f, r, n = base.lag_counts(seqs, lag)
        out[f'D{lag}'], out[f'pairs{lag}'] = f - r, n
        if lag == 1:
            out['F1'] = f
    out['p_orient'] = base.tail(base.convolve(base.conditional_f(s) for s in both), out['F1'])
    out['p_block_exact'] = base.tail(base.convolve(base.block_exact(s) for s in both), out['D1'])
    out['paragraphs'] = len(paragraphs)
    return out


def reviewed_perms(seqs):
    """Index permutations in the reviewed draw order: one paragraph at a time, blocks then free."""
    rng = random.Random(644)
    out = {'block': [[] for _ in seqs], 'shuffle': [[] for _ in seqs]}
    for i, seq in enumerate(seqs):
        if 1 not in seq or 2 not in seq or len(seq) < 5:
            continue
        m = len(seq) - 3
        for _ in range(base.DRAWS):
            order, at = list(range(m)), 0
            for size in base.block_lengths(m, rng.randrange(3)):
                part = order[at:at + size]
                rng.shuffle(part)
                order[at:at + size] = part
                at += size
            out['block'][i].append(bytes(order))
        for _ in range(base.DRAWS):
            order = list(range(m))
            rng.shuffle(order)
            out['shuffle'][i].append(bytes(order))
    return out


def reviewed_drift(seqs):
    """Drift grid in the reviewed draw order: shuffle every usable paragraph, then draw all keys."""
    rng = random.Random(644)
    usable = [s for s in seqs if 1 in s and 2 in s]
    strengths = [i / 10 for i in range(11)]
    sums = [[0, 0] for _ in strengths]
    for _ in range(500):
        middles = []
        for seq in usable:
            middle = base.split(seq)[1]
            if len(seq) >= 5:
                rng.shuffle(middle)
            middles.append(middle)
        keys = [[(rng.random(), lab) for lab in middle] for middle in middles]
        for j, s in enumerate(strengths):
            f, r, _ = base.lag_counts(base.drifted(usable, keys, s), 1)
            sums[j][0] += f
            sums[j][1] += f - r
    return [{'strength': s, 'mean_F': f / 500, 'mean_D': d / 500} for s, (f, d) in zip(strengths, sums)]


def main(data, out):
    base.selftest()
    out = Path(out)
    values, effects, stream = {}, {}, {}
    everything = set(SWITCHES)
    for reading, name in base.READINGS.items():
        path = f'{data}/{name}'
        assert [(p['page'], p['words']) for p in load(path, set())] == \
               [(p['page'], p['words']) for p in base.load(path)], 'all switches off must give the first pass'
        paragraphs = load(path, everything)
        effects[reading] = {'all': exact_values(paragraphs),
                            'without': {s: exact_values(load(path, everything - {s})) for s in SWITCHES},
                            'only': {s: exact_values(load(path, {s})) for s in SWITCHES},
                            'none': exact_values(load(path, set()))}
        sizes = [len(base.split(p['words'])[1]) for p in paragraphs]
        perms = {'block': base.permutations_for(sizes, True), 'shuffle': base.permutations_for(sizes, False)}
        entry = {'paragraphs': len(paragraphs), 'lines': sum(len(p['words']) for p in paragraphs)}
        for pair in base.PAIRS:
            entry['-'.join(pair)] = base.measure(paragraphs, pair, perms, pair == ('q', 'ch'))
        entry['controls'] = base.controls(paragraphs, entry['q-ch'], perms)
        values[reading] = entry
        same = {'drift_table': reviewed_drift([base.labels(p['words'], 'q', 'ch') for p in paragraphs])}
        for pair in base.PAIRS:
            seqs = [base.labels(p['words'], *pair) for p in paragraphs]
            same['-'.join(pair)] = base.measure(paragraphs, pair, reviewed_perms(seqs), pair == ('q', 'ch'))
        stream[reading] = same
    for name, content in (('values.json', values), ('effects.json', effects), ('stream.json', stream)):
        with open(out / name, 'w') as handle:
            json.dump(content, handle, indent=1, sort_keys=True)
            handle.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
