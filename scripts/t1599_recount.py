"""Recount of T058: edge MI excess within verses and across verse ends.

usage: t1599_recount.py DLDIR OUTDIR [--set key=value ...]

Defaults are the reviewed code's conventions. The blind reading is
--set tokens=letters --set norm=none. R=0 keeps only the replay of the reviewed draws.
"""
import ctypes, json, math, os, random, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

LANGS = ['Latin', 'Italian', 'Vietnamese', 'German', 'Finnish']
OPTS = {
    'verses': 6000,
    'tokens': 'marks',        # marks (letter and mark runs) | letters | split (on whitespace)
    'norm': 'NFC',            # none | NFC | NFD
    'vietnamese': 'Vietnamese',
    'across': 'all',          # all | chapter (both verses in one chapter)
    'K': 5,
    'sub': 'one',             # one (a sample of the across count) | full
    'sample_seed': 1,
    'R': 200,
}


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def words(text):
    text = text.lower()
    if OPTS['norm'] != 'none':
        text = unicodedata.normalize(OPTS['norm'], text)
    if OPTS['tokens'] == 'split':
        out = (''.join(c for c in w if c.isalpha()) for w in text.split())
        return [w for w in out if w]
    if OPTS['tokens'] == 'marks':
        return ''.join(c if unicodedata.category(c)[0] in 'LM' else ' ' for c in text).split()
    return re.findall(r'[^\W\d_]+', text)


def verses(dl, lang):
    name = OPTS['vietnamese'] if lang == 'Vietnamese' else lang
    out, segs = [], 0
    for seg in ET.parse(os.path.join(dl, 'bible', name + '.xml')).iter('seg'):
        if seg.get('type') != 'verse':
            continue
        segs += 1
        w = words(''.join(seg.itertext()))
        if w:
            out.append((seg.get('id', '').rsplit('.', 1)[0], w))
        if segs == OPTS['verses']:
            break
    return out


LG = [0.0, 0.0]


def lgf(n):
    while len(LG) <= n + 1:
        LG.append(math.lgamma(len(LG)))
    return LG[n + 1]


def mi(pairs):
    n = len(pairs)
    a = Counter(p[0] for p in pairs)
    b = Counter(p[1] for p in pairs)
    return math.fsum(c / n * math.log2(c * n / (a[x] * b[y]))
                     for (x, y), c in Counter(pairs).items())


def emi(pairs):
    """Exact expected MI when the second letters are permuted among these pairs."""
    n = len(pairs)
    a = Counter(Counter(p[0] for p in pairs).values())
    b = Counter(Counter(p[1] for p in pairs).values())
    lgf(n)
    terms = []
    for ai, ma in a.items():
        for bj, mb in b.items():
            base = (LG[ai + 1] + LG[bj + 1] + LG[n - ai + 1] + LG[n - bj + 1] - LG[n + 1])
            s = []
            for k in range(max(1, ai + bj - n), min(ai, bj) + 1):
                p = math.exp(base - LG[k + 1] - LG[ai - k + 1] - LG[bj - k + 1]
                             - LG[n - ai - bj + k + 1])
                s.append(p * k / n * math.log2(k * n / (ai * bj)))
            terms.append(ma * mb * math.fsum(s))
    return math.fsum(terms)


def shuffled_mean(pairs, k, rng):
    first = [p[0] for p in pairs]
    second = [p[1] for p in pairs]
    total = 0.0
    for _ in range(k):
        rng.shuffle(second)
        total += mi(list(zip(first, second)))
    return total / k


def mi_shuffled(pairs, seed):
    second = [p[1] for p in pairs]
    random.Random(seed).shuffle(second)
    return mi([(p[0], y) for p, y in zip(pairs, second)])


def measure(dl, lang):
    v = verses(dl, lang)
    within = [(l[-1], r[0]) for _, w in v for l, r in zip(w, w[1:])]
    across = [(a[-1][-1], b[0][0]) for (ca, a), (cb, b) in zip(v, v[1:])
              if OPTS['across'] == 'all' or ca == cb]
    n, K, R = len(across), OPTS['K'], OPTS['R']
    a_obs, a_emi = mi(across), emi(across)
    sample = (within if OPTS['sub'] == 'full'
              else random.Random(OPTS['sample_seed']).sample(within, n))
    rw = mi(sample) - sum(mi_shuffled(sample, s) for s in range(K)) / K
    ra = a_obs - sum(mi_shuffled(across, s) for s in range(K)) / K
    replay = {'within_excess': rw, 'across_excess': ra, 'share': ra / rw}
    base = {'verses': len(v), 'verse_ends': len(v) - 1, 'within_pairs': len(within),
            'across_pairs': n, 'across_obs': a_obs, 'across_expected': a_emi,
            'across_excess': a_obs - a_emi, 'replay': replay}
    if not R:
        return base
    a_reps, w_exact, w_reps, w_obs, w_emi = [], [], [], [], []
    for r in range(R):
        sample = random.Random(f'1599:{lang}:sample:{r}').sample(within, n)
        o, e = mi(sample), emi(sample)
        w_obs.append(o)
        w_emi.append(e)
        w_exact.append(o - e)
        w_reps.append(o - shuffled_mean(sample, K, random.Random(f'1599:{lang}:w:{r}')))
        a_reps.append(a_obs - shuffled_mean(across, K, random.Random(f'1599:{lang}:a:{r}')))
    within_x = statistics.fmean(w_exact)
    across_x = a_obs - a_emi
    share = across_x / within_x
    within_se_o = statistics.stdev(w_exact) / math.sqrt(R)
    base.update({
        'across_se_t': statistics.stdev(a_reps),
        'across_se_o': 0.0,
        'within_obs_mean': statistics.fmean(w_obs),
        'within_expected_mean': statistics.fmean(w_emi),
        'within_excess': within_x,
        'within_se_t': statistics.stdev(w_reps),
        'within_se_o': within_se_o,
        'within_full_excess': mi(within) - emi(within),
        'share': share,
        'share_se_t': statistics.stdev([a / w for a, w in zip(a_reps, w_reps)]),
        'share_se_o': abs(share) * within_se_o / within_x,
    })
    return base


def main():
    args = sys.argv[1:]
    dl, out = args[0], args[1]
    for flag, kv in zip(args[2::2], args[3::2]):
        assert flag == '--set', flag
        k, v = kv.split('=', 1)
        assert k in OPTS, k
        OPTS[k] = type(OPTS[k])(v)
    low_priority()
    res = {'options': OPTS, 'languages': {l: measure(dl, l) for l in LANGS}}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'recount.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    for l in LANGS:
        r = res['languages'][l]
        q = r['replay']
        print(f"{l:11s} replay ends {r['verse_ends']} within {q['within_excess']:+.3f} "
              f"across {q['across_excess']:+.3f} share {100 * q['share']:.0f}%")
        if OPTS['R']:
            print(f"{l:11s} ends {r['verse_ends']} within {r['within_excess']:+.4f} "
              f"across {r['across_excess']:+.4f} share {100 * r['share']:.1f}% "
              f"full-within {r['within_full_excess']:+.4f}")


if __name__ == '__main__':
    main()
