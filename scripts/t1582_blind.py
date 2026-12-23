"""T1582 blind first pass. Usage: t1582_blind.py OUT.json"""
import json
import random
import sys
import time

from t1582_load import hands, layout_words
from t1582_stats import (above, base10, bible, calibrate, calibrate10, fast_peak, lock, mean, measure,
                         pct, plant10, plant_echo, sd, shuffled_base, window_values)

CELLS = [('1A', '1', 'A'), ('2B', '2', 'B'), ('3A', '3', 'A'), ('3B', '3', 'B'), ('5B', '5', 'B'), ('A-1A', 'A-1', 'A')]
LOGGED = {'A': .7768, 'B': .8099, '6': .0529}


def log(t):
    print(f'{time.strftime("%H:%M:%S")} {t}', file=sys.stderr, flush=True)


def resample(lines, rng):
    pages = {}
    for ln in lines:
        pages.setdefault(ln['page'], []).append(ln)
    names = list(pages)
    out = []
    for n in range(len(names)):
        out += [dict(ln, page=f'{n}') for ln in pages[rng.choice(names)]]
    return out


def boot(lines, stat, draws):
    rng = random.Random(692)
    v = [stat(resample(lines, rng)) for _ in range(draws)]
    return pct(v, 2.5), pct(v, 97.5)


def main(out):
    res = {}
    H = {r: hands(r) for r in ('ZL3b', 'IT2a')}
    for r in H:
        for brace in ('delete', 'keep'):
            hh = hands(r, brace)
            res[f'counts_{r}_{brace}'] = {g: dict(lines=len(ls), words=sum(len(l['words']) for l in ls),
                                                  words2=sum(len(w) >= 2 for l in ls for w in l['words']),
                                                  A=len(layout_words(ls, 'A')), B=len(layout_words(ls, 'B')))
                                          for g, ls in hh.items()}
            res[f'lock_{r}_{brace}'] = {g: {k: lock(layout_words(ls, k)) for k in 'AB' if len(layout_words(ls, k)) > 150}
                                        for g, ls in hh.items()}
            log(f'item6 {r} {brace}')
            res[f'real6_{r}_{brace}'] = {g: dict(measure(ls), lines=len(ls), fast_peak=fast_peak(ls)) for g, ls in hh.items()}
    for r in H:
        log(f'item10 boot and gate {r}')
        real = {}
        for g, ls in H[r].items():
            for k in 'AB':
                ws = layout_words(ls, k)
                if len(ws) > 150:
                    v = window_values(ws)
                    lo, hi = boot([l for l in ls if l["lang"] == k], lambda x: lock(layout_words(x, k)), 200)
                    real[g + k] = dict(value=mean(v), window_sd=sd(v), boot_lo=lo, boot_hi=hi)
        res[f'real10_{r}'] = real
    cal = {k: calibrate10(layout_words(H['ZL3b']['all'], k), LOGGED[k]) for k in 'AB'}
    res['calib10'] = cal
    for r in H:
        for cell, g, k in CELLS:
            ws = layout_words(H[r][g], k)
            bases = [base10(ws, 720100 + i) for i in range(20)]
            bv = [lock(b) for b in bases]
            pv = [lock(plant10(ws, b, cal[k]['q'], 721100 + i)) for i, b in enumerate(bases)]
            bar = pct(bv, 95)
            res[f'gate10_{r}_{cell}'] = dict(words=len(ws), base=bv, half=pv, bar=bar, detected=sum(p > bar for p in pv))
    for name in ('Latin', 'Italian', 'German', 'English', 'French', 'Spanish'):
        ws = bible(name)
        bv = [lock(base10(ws, 720100 + i)) for i in range(20)]
        v = window_values(ws)
        res[f'ctrl10_{name}'] = dict(words=len(ws), real=mean(v), window_sd=sd(v), base=bv, bar=pct(bv, 95), base_mean=mean(bv))
    log('calibration 6')
    lines = H['ZL3b']['all']
    frac, added = calibrate(lines, LOGGED['6'] / 2)

    def pair(s0, s1, i0, i1):
        out = []
        for i in range(i0, i1):
            b = shuffled_base(lines, s0 + i)
            out.append(dict(base=measure(b)['peak'], planted=measure(plant_echo(b, frac, s1 + i))['peak']))
        return out

    c = pair(720500, 721500, 0, 6)
    base, planted = mean([x['base'] for x in c]), mean([x['planted'] for x in c])
    half = (base + LOGGED['6']) / 2
    res['calib6'] = dict(frac=frac, cal_added=added, rows=c, base=base, planted=planted, halfway=half,
                         rel_err=abs(planted - half) / half)
    log('diagnostic 6')
    res['diag6'] = pair(723000, 724000, 0, 15)
    for r in H:
        for g in ('1', '2', '3'):
            log(f'design {r} {g}')
            ls = H[r][g]
            f, a = calibrate(ls, LOGGED['6'] / 2)
            neg, half_ = [], []
            for i in range(20):
                b = shuffled_base(ls, 692000 + i)
                neg.append(measure(b)['peak'])
                half_.append(measure(plant_echo(b, f, 693000 + i))['peak'])
            bar = pct(neg, 95)
            res[f'design_{r}_{g}'] = dict(frac=f, added=a, neg=neg, half=half_, bar=bar, detected=sum(p > bar for p in half_))
    log('boot 6')
    for r in H:
        res[f'boot6_{r}'] = {g: boot(ls, fast_peak, 1000) for g, ls in H[r].items()}
    with open(out, 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    log('done')


main(sys.argv[1])
