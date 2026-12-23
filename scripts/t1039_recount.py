"""Independent XML and raw-text comparison for Bible controls."""
import argparse
from collections import Counter
import hashlib
import html
import math
import os
import random
import statistics
import csv
import io
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 't1039'


def as_csv(rows):
    stream = io.StringIO()
    csv.writer(stream, lineterminator='\n').writerows(rows)
    return stream.getvalue().encode()


def verses(data, leak=False):
    for _, node in ET.iterparse(io.BytesIO(data), events=('end',)):
        if node.tag != 'seg':
            continue
        ident = node.get('id', '')
        if re.fullmatch(r'b\.[^.]+\.\d+\.\d+', ident):
            yield ident, ('seg ' if leak else '') + ''.join(node.itertext())
        node.clear()


def gate(mutate=False):
    sample = b'''<doc>outside<seg id="else">ignore</seg>
    <seg id="b.GEN.1.1" type="verse">A <!--drop--><sup class="bold">small</sup> word</seg>
    <seg id="b.GEN.1.2" type="verse"/>
    <seg id="b.GEN.1.3" type="verse">The &lt;next&gt; one.</seg>outside</doc>'''
    wanted = [('b.GEN.1.1', 'A small word'), ('b.GEN.1.2', ''),
              ('b.GEN.1.3', 'The <next> one.')]
    got = list(verses(sample, leak=mutate))
    if got != wanted:
        raise SystemExit('XML gate failed: ' + repr(got))
    demo = b'''<doc><seg id="b.GEN.1.1" type="verse">old <sup class="versenum">2</sup> book</seg>
    <seg id="b.GEN.1.2" type="verse"/><seg id="b.GEN.1.3" type="verse">more</seg></doc>'''
    raw = re.findall(r'<seg [^>]*>(.*?)</seg>', demo.decode(), re.S)
    fields = [re.findall('[a-z]+', text.lower()) for text in raw]
    if fields != [['old', 'sup', 'class', 'versenum', 'sup', 'book'],
                  ['seg', 'id', 'b', 'gen', 'type', 'verse', 'more']]:
        raise SystemExit('Tag leak fixture failed')
    if [s for _, s in verses(demo)] != ['old 2 book', '', 'more']:
        raise SystemExit('Text loss on tag leak fixture')
    return as_csv([('case', 'id', 'text'), *(('XML', *row) for row in got),
                   *(('raw', i, ' '.join(words)) for i, words in enumerate(fields))])



LANGS = ('Dutch', 'Italian')
SIZES = {'A': 11200, 'B': 23000}
FRACTIONS = (.05, .25, .45, .65, .85)
MASK32, MASK64, MASK128 = (2**n - 1 for n in (32, 64, 128))
MULT = 0x2360ED051FC65DA44385DF649FCCF645


def seed_pair(seed):
    """Expand a 64-bit integer using the four-word SeedSequence pool."""
    def fold(x):
        x &= MASK32
        return x ^ (x >> 16)

    factor = 0x43B0D7E5

    def stir(x):
        nonlocal factor
        value = x ^ factor
        factor = (factor * 0x931E8875) & MASK32
        return fold(value * factor)

    pool = [stir((seed >> shift) & MASK32) for shift in range(0, 128, 32)]
    for src in range(4):
        for dst in range(4):
            if dst != src:
                pool[dst] = fold(0xCA01F9DD*pool[dst] - 0x4973F715*stir(pool[src]))
    factor = 0x8B51F9DD
    blocks = []
    for x in pool * 2:
        y = factor ^ x
        factor = (factor * 0x58F38DED) & MASK32
        blocks.append(fold(y * factor))
    return [sum(v << shift for v, shift in zip(words, (64, 96, 0, 32)))
            for words in (blocks[:4], blocks[4:])]


def stream(seed):
    a, b = seed_pair(seed)
    inc = ((b << 1) + 1) & MASK128
    state = ((a + inc) * MULT + inc) & MASK128
    while True:
        state = (state * MULT + inc) & MASK128
        value = (state ^ (state >> 64)) & MASK64
        rot = state >> 122
        yield ((value >> rot) | (value << (64-rot))) & MASK64


def generator(label):
    return stream(random.Random(label).getrandbits(64))


def halves(bits):
    for value in bits:
        yield value & MASK32
        yield value >> 32


def shuffle(values, bits, steps):
    out = values.copy()
    for i, mask in steps:
        k = next(bits) & mask
        while k > i:
            k = next(bits) & mask
        out[i], out[k] = out[k], out[i]
    return out


def load(language):
    folder = Path(os.environ['DATA'])
    file = folder/'bible'/(language + '.xml')
    if not file.exists():
        file = folder/'bible-corpus'/'bibles'/file.name
    data = file.read_bytes()
    source = data.decode('utf-8')
    legacy = re.finditer(r"""<seg id=["']b\.\w+\.\d+\.\d+["'][^>]*>(.*?)</seg>""", source, re.S)
    old = (html.unescape(m[1]) for m in legacy)
    clean = (s for _, s in verses(data))
    tokens = re.compile(r'[^\W\d_]+')
    for name, texts in [('raw', old), ('xml', clean)]:
        words, starts = [], set()
        for text in texts:
            pieces = tokens.findall(text.lower())
            if pieces:
                starts.add(len(words))
                words.extend(pieces)
        yield name, hashlib.sha256(data).hexdigest(), words, starts


def slice_text(data, starts, size, index):
    a = int(FRACTIONS[index] * len(data))
    b = a + SIZES[size]
    if b > len(data):
        raise ValueError('Short Bible input')
    return data[a:b], {0} | {j-a for j in starts if a < j < b}


def ranks(x):
    """Twice each centered midrank."""
    count = Counter(x)
    below = 0
    score = {}
    for v in sorted(count):
        score[v] = 2*below + count[v] - len(x)
        below += count[v]
    return [score[v] for v in x]


def standardized(x):
    centered = ranks(x)
    norm = math.sqrt(math.sumprod(centered, centered))
    return [v/norm for v in centered]


def brevity(words):
    pairs = [(n, len(w)) for w, n in Counter(words).items() if n >= 3]
    return math.sumprod(*(standardized(col) for col in zip(*pairs)))


def surprise(words, starts):
    n = len(words)
    count = Counter(words)
    selected = sorted((w for w in count if count[w] >= 5), key=lambda w: (-count[w], w))
    contexts = [None if k in starts else words[k-1] for k in range(n)]
    previous = Counter(contexts)
    joint = Counter(zip(contexts, words))
    total = dict.fromkeys(selected, 0.0)
    for prev, word in zip(contexts, words):
        if word in total:
            prob = (joint[prev, word]-1+count[word]/n)/previous[prev]
            total[word] -= math.log2(prob)
    u = standardized([-count[w] for w in selected])
    h = standardized([total[w]/count[w] for w in selected])
    r = math.sumprod(u, h)
    residual = [(y-r*x)/math.sqrt(1-r*r) for x, y in zip(u, h)]

    def rho(lengths):
        b = math.sumprod(lengths, u)
        return math.sumprod(lengths, residual) / math.sqrt(1-b*b)
    return standardized([len(w) for w in selected]), rho


def scramble(ys, rho, label):
    bits = halves(generator('859:scr:' + label))
    steps = [(j, (1 << j.bit_length())-1) for j in range(len(ys)-1, 0, -1)]
    observed = shuffle(ys, bits, steps)
    value = rho(observed)
    sign = 1 if value > 0 else -1
    hits = 0
    # With a plus-one tail, 25 exceedances already put p above .0025.
    for trial in range(1, 10001):
        if sign * rho(shuffle(observed, bits, steps)) >= sign*value - 1e-12:
            hits += 1
            if hits == 25:
                return value, 0, trial
    return value, sign, trial


def adjacency(words, starts):
    count = Counter(words)
    z = ranks([count[w] for w in words])
    pairs = [k for k in range(len(words)-1) if (k+1) % 400 and k+1 not in starts]
    pages = [z[j:j+400] for j in range(0, len(z), 400)]
    totals = Counter(j//400 for j in pairs)
    expected = sum(totals[j]*(sum(page)**2-math.sumprod(page, page))/(len(page)*(len(page)-1))
                   for j, page in enumerate(pages))
    scale = len(pairs) * math.sumprod(z, z)/len(z)

    def delta(v):
        return (sum(v[j]*v[j+1] for j in pairs) - expected)/scale
    return pages, delta, delta(z)



def stored(task):
    files = sorted((ROOT/'results'/task).glob('controls_part*of4.csv'))
    if len(files) != 4:
        raise ValueError(task)
    for path in files:
        with path.open(newline='') as f:
            yield from csv.reader(f)


def original_call(row):
    if float(row[5]) > 0 and float(row[6]) <= .0025:
        return 1
    if float(row[5]) < 0 and float(row[7]) <= .0025:
        return -1
    return 0


def emit(name, rows, verify):
    path = OUT / (name+'.csv')
    data = as_csv(rows)
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Replay mismatch in ' + name)
    else:
        path.write_bytes(data)


def permutations(verify):
    baseline = {':'.join(r[1:5]): r for r in stored('t859') if r[0] == 'scr'}
    if len(baseline) != 1900:
        raise ValueError('Unexpected permutation inventory')
    for lang in LANGS:
        for mode, _, data, starts in load(lang):
            rows = [('key', 'rho', 'call', 'nulls_used', 'stored_rho', 'stored_call', 'raw_match')]
            for size in SIZES:
                for i in range(5):
                    y, rho = surprise(*slice_text(data, starts, size, i))
                    for j in range(10):
                        key = f'{lang}:{size}:{i}:{j}'
                        value, sign, draws = scramble(y, rho, key)
                        row = baseline[key]
                        match = (abs(float(row[5])-value) <= .0000005 and original_call(row) == sign)
                        rows.append((key, f'{value:.10f}', sign, draws, row[5], original_call(row),
                                     int(match) if mode == 'raw' else ''))
            emit(f'scr_{lang}_{mode}', rows, verify)
            print(lang, mode, Counter(r[2] for r in rows[1:]), 'mismatches',
                  sum(r[-1] == 0 for r in rows[1:]), flush=True)


def uniforms(bits):
    for x in bits:
        yield (x >> 11) * 2.0**-53


def gaussian(label):
    """Construct equal-area strips from the normal tail and use PCG64 words."""
    bits = generator(label)
    u = uniforms(bits)
    limit = 3.6541528853610088
    def height(x):
        return math.exp(-x*x/2)
    area = limit*height(limit) + math.sqrt(math.pi/2)*math.erfc(limit/math.sqrt(2))
    x = [0.0]*256
    x[255] = limit
    for i in range(254, 0, -1):
        t = x[i+1]
        x[i] = math.sqrt(-2*math.log(height(t)+area/t))
    f = list(map(height, x))
    x[0] = area/f[255]
    bound = [limit, 0.0] + x[1:255]
    step = [t*2.0**-52 for t in x]
    while True:
        raw = next(bits)
        i = raw & 255
        m = (raw >> 9) & ((1 << 52)-1)
        v = m*step[i]
        if v >= bound[i]:
            if not i:
                while True:
                    dx = -math.log1p(-next(u))/limit
                    if -2*math.log1p(-next(u)) > dx*dx:
                        break
                yield -(limit+dx) if m & 256 else limit+dx
                continue
            if f[i]+(f[i-1]-f[i])*next(u) >= height(v):
                continue
        yield -v if raw & 256 else v


def replay_plant(words, starts, key):
    pages, delta, point = adjacency(words, starts)
    label = '865:ctl:' + key
    u = uniforms(generator(label))
    nulls = []
    for _ in range(2000):
        shuffled = []
        for page in pages:
            shuffled.extend(sorted(page, key=lambda _: next(u)))
        nulls.append(delta(shuffled))
    spread = statistics.stdev(nulls)
    target = -(max(.05, 2.8070337683438042*spread)+2*spread)
    # A supported plant may have at most four nulls at or below its score.
    ceiling = sorted(nulls)[4]
    signs = []
    for j in range(len(words)):
        if j % 400 == 0 or j in starts:
            sign = 1
        signs.append(sign)
        sign *= -1
    levels = [sorted(page) for page in pages]

    def noise(suffix, n):
        draws = gaussian(label+suffix)
        return [[next(draws) for _ in words] for _ in range(n)]

    def measure(errors, strength):
        shift = math.sqrt(strength/(1-strength))
        priority = [e + s*shift for e, s in zip(errors, signs)]
        v = [0]*len(words)
        for k, level in enumerate(levels):
            start = k*400
            ix = sorted(range(start, start+len(level)), key=priority.__getitem__)
            for dest, value in zip(ix, level):
                v[dest] = value
        return delta(v)

    calibration = noise(':cal', 30)
    low, high = 0., 1.
    for _ in range(24):
        mid = (low+high)/2
        if statistics.fmean(measure(e, mid) for e in calibration) > target:
            low = mid
        else:
            high = mid
    strength = (low+high)/2
    trials = [measure(e, strength) for e in noise(':plant', 100)]
    return point, spread, target, strength, ceiling, trials


def plants(verify):
    inventory = sorted(stored('t865'), key=lambda r: r[:3])
    pick = random.Random('865:plantpick').sample(range(len(inventory)), 10)
    chosen = [inventory[j] for j in pick if inventory[j][0] in LANGS]
    if len(inventory) != 190 or [r[:3] for r in chosen] != [['Italian', 'B', '0']]:
        raise ValueError('Unexpected affected plant inventory')
    original = chosen[0]
    for mode, _, data, starts in load('Italian'):
        d, sd, target, strength, cutoff, trials = replay_plant(
            *slice_text(data, starts, 'B', 0), 'Italian-B-0')
        calls = [int(v <= -.05 and v < cutoff) for v in trials]
        rows = [('copy', 'delta', 'supported')]
        rows.extend((i, f'{v:.10f}', flag) for i, (v, flag) in enumerate(zip(trials, calls)))
        emit('copies_'+mode, rows, verify)
        summary = [('key', 'delta', 'sd', 'target', 'strength', 'cutoff', 'found', 'total'),
                   ('Italian-B-0', *(f'{v:.10f}' for v in (d, sd, target, strength, cutoff)),
                    sum(calls), len(calls))]
        emit('plant_'+mode, summary, verify)
        print(mode, summary[1], 'stored', original, flush=True)


def saved(name):
    with (OUT/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def report(verify):
    checks = [('case', 'expected', 'observed', 'tolerance', 'status')]
    def check(case, expected, observed, tolerance=0):
        ok = abs(expected-observed) <= tolerance
        checks.append((case, expected, observed, tolerance, 'pass' if ok else 'fail'))

    word_rows = [('language', 'sha256', 'raw', 'xml', 'difference')]
    points = [('mode', 'task', 'stretch', 'estimate')]
    for language, expected in zip(LANGS, (376, 72)):
        counts = {}
        for mode, sha, data, starts in load(language):
            counts[mode] = len(data)
            if language == 'Dutch':
                b = brevity(slice_text(data, starts, 'B', 2)[0])
                y, fn = surprise(*slice_text(data, starts, 'A', 2))
                d = adjacency(*slice_text(data, starts, 'A', 3))[2]
                for task, stretch, estimate, raw, xml in [
                        ('T848', 'Dutch B 2', b, -.3545, -.3601),
                        ('T859', 'Dutch A 2', fn(y), -.0189, -.0309),
                        ('T865', 'Dutch A 3', d, -.1264, -.1233)]:
                    points.append((mode, task, stretch, f'{estimate:.10f}'))
                    check(task+' '+mode, raw if mode == 'raw' else xml, estimate, .0005)
        extra = counts['raw']-counts['xml']
        word_rows.append((language, sha, counts['raw'], counts['xml'], extra))
        # Both original readers use the same word stream.
        for task in ('T848', 'T859'):
            check(task+' '+language+' markup', expected, extra)
    emit('inputs', word_rows, verify)
    emit('points', points, verify)

    retained = [r for r in stored('t859') if r[0] == 'scr' and r[1] not in LANGS]
    held = Counter(map(original_call, retained))
    unaffected = [r for r in stored('t865') if r[0] not in LANGS]
    successes = sum(int(r[8]) for r in unaffected)
    copies = sum(int(r[9]) for r in unaffected)
    check('unchanged scrambles', 1700, len(retained))
    check('unchanged copies', 900, copies)
    totals = [('measure', 'mode', 'unaffected_hits', 'affected_hits', 'combined_hits', 'denominator')]
    for mode in ('raw', 'xml'):
        trials = [r for lang in LANGS for r in saved(f'scr_{lang}_{mode}')]
        check(mode+' unique keys', 200, len({r['key'] for r in trials}))
        check(mode+' total draws', 1900, len(retained)+len(trials))
        hits = Counter(int(r['call']) for r in trials)
        if mode == 'raw':
            misses = [r for r in trials if r['raw_match'] != '1']
            check('raw row misses', 0, len(misses))
            for r in misses:
                check(r['key']+' rho', float(r['stored_rho']), float(r['rho']), .0000005)
                check(r['key']+' call', int(r['stored_call']), int(r['call']))
        for sign, name in [(1, 'supported'), (-1, 'reversed')]:
            full = held[sign]+hits[sign]
            totals.append((name, mode, held[sign], hits[sign], full, len(retained)+len(trials)))
            check(mode+' '+name, 4 if mode == 'raw' else 5, full)
        plant, = saved('plant_'+mode)
        draws = saved('copies_'+mode)
        found = sum(int(row['supported']) for row in draws)
        check(mode+' affected copies', 100, len(draws))
        check(mode+' plant reconciliation', int(plant['found']), found)
        totals.append(('plant', mode, successes, found, successes+found, copies+len(draws)))
        check(mode+' plant', 960 if mode == 'raw' else 963, successes+found)
    emit('combined', totals, verify)
    emit('checks', checks, verify)
    if any(row[-1] == 'fail' for row in checks):
        raise SystemExit('Mismatch. See checks.csv')
    print('Recount matched', flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('step', choices=['gate', 'scramble', 'plant', 'report', 'all'], nargs='?', default='all')
    p.add_argument('--mutate', action='store_true')
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    if (OUT/'gate.csv').read_bytes() != gate(args.mutate):
        raise SystemExit('XML gate changed')
    if next(stream(42)) != 14276969152011380360:
        raise SystemExit('Stream mismatch')
    if args.step in ('scramble', 'all'):
        permutations(args.verify)
    if args.step in ('plant', 'all'):
        plants(args.verify)
    if args.step in ('report', 'all'):
        report(args.verify)


if __name__ == '__main__':
    main()
