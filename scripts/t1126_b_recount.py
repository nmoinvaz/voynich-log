"""T1126 stage 2: recount of T442 part f under the reviewed code's conventions, in my own code.

Standard library only; imports nothing from T439/T442 scripts (reads only the data table
results/t442/t442b_tables.json, the EVA table the reviewed run used, as data).
Usage: t1126_b_recount.py REPO DLDIR TABLEJSON OUTDIR [REPS]
Writes OUTDIR/counts.json (exact counts), OUTDIR/mc.json (draw-based), OUTDIR/log.txt.
Deterministic: every random draw comes from random.Random(fixed seed).
"""
import json
import os
import random
import re
import statistics
import sys

LO, HI, NBOOT = .4, .7, 1000
PUB_SEED = 4396          # the seed the reviewed run reports (used only for the "same seed" row)
UNIT = re.compile(r'@\d{3};|.')
LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)')
HEAD = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')


def parse(path, table=None):
    """Line dicts for P-type loci in file order. table: native unit -> EVA string (GC), else text is EVA."""
    meta, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = HEAD.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        pg, body = m[1], m[5]
        body = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', body)
        gap = '<->' in body
        body = body.replace('<->', '.GAP.')
        pstart, pend = '<%>' in body or m[3] == '@', '<$>' in body
        body = re.sub(r'<[^>]*>', '', body)
        body = re.sub(r'\{([^}]*)\}', r'\1', body).replace(',', '.')
        toks, native = [], []
        for x in body.split('.'):
            if x == 'GAP' or not x:
                continue
            x = x.strip()
            if table is not None:
                units = [u for u in UNIT.findall(x) if not u.isspace()]
                native.append(len(units))
                x = ''.join(table.get(u, '?') for u in units)
            if x:
                toks.append(x)
        words = [x for x in toks if re.fullmatch(r'[a-z]+', x)]
        if not words:
            continue
        out.append(dict(page=pg, num=int(m[2]), lang=meta.get(pg, {}).get('L'), ltype=m[4], words=words,
                        toks=toks, clean=len(words) == len(toks), gap=gap, pstart=pstart, pend=pend,
                        native=native if table is not None else None))
    return out


def gap_loci(dl):
    """(page, num) of P loci with a drawing gap mark between tokens in ZL or IT2a (<-> or <~>)."""
    out = set()
    for f in ('ZL3b-n.txt', 'IT2a-n.txt'):
        for raw in open(os.path.join(dl, 'ivtff', f), encoding='utf-8'):
            m = LOCUS.match(raw)
            if not m or not m[4].startswith('P'):
                continue
            b = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[5])
            b = re.sub(r'<!.*?>|<@[^>]*>', '', b)
            b = re.sub(r'\{([^}]*)\}', r'\1', b).replace('<%>', '').replace('<$>', '')
            b = b.replace('<->', '\x01').replace('<~>', '\x01')
            b = re.sub(r'<[^>]*>', '', b)
            # a mark counts when a token follows it
            if re.search(r'\x01[.,\s]*[^.,\x01\s]', b):
                out.add((m[1], int(m[2])))
    return out


def paragraphs(L):
    by, cur, pg = {}, None, None
    for i, l in enumerate(L):
        if l['ltype'] != 'P0':
            continue
        if l['page'] != pg:
            pg = l['page']
            by[pg] = []
            cur = None
        if l['pstart'] or cur is None:
            cur = []
            by[pg].append(cur)
        cur.append(i)
        if l['pend']:
            cur = None
    return by


def width(toks):
    return sum(len(w) for w in toks) + len(toks) - 1


def held_out(L):
    out = []
    for pg, ps in paragraphs(L).items():
        for p in ps:
            if len(p) < 3 or not (L[p[0]]['pstart'] and L[p[-1]]['pend']) or L[p[0]]['lang'] != 'B':
                continue
            if any(L[i]['gap'] for i in p) or all(L[i]['clean'] for i in p):
                continue
            out.append((pg, [L[i]['toks'] for i in p]))
    return out


def keys(L, clean):
    out = set()
    for pg, ps in paragraphs(L).items():
        for p in ps:
            if len(p) < 3 or not (L[p[0]]['pstart'] and L[p[-1]]['pend']) or L[p[0]]['lang'] != 'B':
                continue
            if any(L[i]['gap'] for i in p):
                continue
            if all(L[i]['clean'] for i in p) == clean:
                out.add((pg, L[p[0]]['num'], L[p[-1]]['num']))
    return out


def fill(ls):
    return width(ls[-1]) / statistics.mean(width(l) for l in ls[:-1])


def by_page(ps):
    d = {}
    for pg, ls in ps:
        if len(ls) >= 2:
            d.setdefault(pg, []).append(fill(ls))
    return d


def share(d, pages, lo, hi):
    v = [f for p in pages for f in d.get(p, [])]
    return sum(lo <= f < hi for f in v) / len(v) if v else float('nan')


def hstat(dv, dp, rnd, lo=LO, hi=HI, nboot=NBOOT):
    pages = sorted(set(dv) & set(dp))
    h = lambda pp: share(dv, pp, lo, hi) - share(dp, pp, lo, hi)
    bs = sorted(x for x in (h([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(nboot)) if x == x)
    return dict(pages=len(pages), n=sum(len(dv[p]) for p in pages), H=h(pages), lo=bs[int(.025 * len(bs))],
                hi=bs[int(.975 * len(bs)) - 1], v=share(dv, pages, lo, hi), p=share(dp, pages, lo, hi))


def pour(ps, stream, rnd, mv):
    """Own-word greedy pour: each paragraph keeps its token count and (jittered) line widths."""
    ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1)
    j, out = 0, []
    for pg, ls in ps:
        N = sum(len(l) for l in ls)
        S = [(width(l) + rnd.uniform(0, mv + 1)) * f for l in ls]
        med = statistics.median(S[:-1]) if len(S) > 1 else S[0]
        lines, k, left = [], 0, N
        while left > 0:
            Wk = S[k] if k < len(S) - 1 else med
            cur, ln = [], -1
            while left > 0:
                w = stream[j % len(stream)]
                if not cur or ln + 1 + len(w) <= Wk:
                    cur.append(w)
                    ln += 1 + len(w)
                    j += 1
                    left -= 1
                    continue
                break
            lines.append(cur)
            k += 1
        out.append((pg, lines))
    return out


def pours(ps, stream, mv, base):
    out = []
    for k in range(5):
        out += [(pg, ls) for pg, ls in pour(ps, stream, random.Random(base + 17 * k), mv) if len(ls) >= 3]
    return out


def plan_plant(po, stream, rnd):
    """Last lines of 1-3 words extended to a width drawn from the pour's own 4+-word last lines."""
    widths = [width(ls[-1]) / statistics.median(width(l) for l in ls[:-1]) for pg, ls in po if len(ls[-1]) >= 4]
    out, j = [], rnd.randrange(len(stream))
    for pg, ls in po:
        ls = [l[:] for l in ls]
        if len(ls[-1]) <= 3:
            med = statistics.median(width(l) for l in ls[:-1])
            last = ls[-1]
            tgt = rnd.choice(widths) * med
            while True:
                w = stream[j % len(stream)]
                if width(last) + 1 + len(w) > tgt:
                    break
                last.append(w)
                j += 1
        out.append((pg, ls))
    return out


def run(L, seed, nboot=NBOOT):
    """One full draw of the reviewed pipeline on line list L with master seed `seed`."""
    rnd = random.Random(seed)
    mv = statistics.mean(len(w) for l in L for w in l['words'])
    ps = held_out(L)
    own = [w for l in L if l['clean'] and l['ltype'] == 'P0' for w in l['words']]
    random.Random(seed).shuffle(own)
    po = pours(ps, own, mv, seed)
    dp = by_page(po)
    pl = hstat(by_page(plan_plant(po, own, random.Random(seed + 4))), dp, rnd, nboot=nboot)
    nu = hstat(by_page(pours(ps, own, mv, seed + 1000)), dp, rnd, nboot=nboot)
    dv = by_page(ps)
    r = hstat(dv, dp, rnd, nboot=nboot)
    f9 = hstat(dv, dp, rnd, .9, 99, nboot=nboot)
    return dict(plan=pl, null=nu, V=r, full=f9, n_pour=len(po),
                ctrl=bool(pl['lo'] > 0 and nu['lo'] <= 0 <= nu['hi']))


def main():
    repo, dl, tabj, outd = sys.argv[1:5]
    reps = int(sys.argv[5]) if len(sys.argv) > 5 else 40
    os.makedirs(outd, exist_ok=True)
    table = json.load(open(tabj))['GC']
    data = os.path.join(repo, 'voynich_20261028/data')
    ZL = parse(os.path.join(data, 'ZL3b-n.txt'))
    IT = parse(os.path.join(data, 'IT2a-n.txt'))
    GC = parse(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), table)
    gaps = gap_loci(dl)
    for l in GC:
        if (l['page'], l['num']) in gaps:
            l['gap'] = True
    log = []
    cnt = {}
    # control: the reviewed ZL / IT2a counts of T439e and T439b
    cnt['ZL_heldout'] = (len(held_out(ZL)), len({p for p, _ in held_out(ZL)}))
    cnt['IT2a_heldout'] = (len(held_out(IT)), len({p for p, _ in held_out(IT)}))
    cnt['ZL_T439b_set'] = len(keys(ZL, True))
    cnt['IT2a_T439b_set'] = len(keys(IT, True))
    ps = held_out(GC)
    cnt['GC_heldout'] = (len(ps), len({p for p, _ in ps}))
    held = keys(GC, False)
    ref = {'ZL': (keys(ZL, True), keys(ZL, False)), 'IT2a': (keys(IT, True), keys(IT, False))}
    cnt['overlap'] = {v: [len(held & ref[v][0]), len(held & ref[v][1])] for v in ref}
    cnt['in_neither_ZL'] = len(held - ref['ZL'][0] - ref['ZL'][1])
    cnt['shared_with_ZL'] = len(held & (ref['ZL'][0] | ref['ZL'][1]))
    dv = by_page(ps)
    cnt['voynich_in_band'] = [sum(LO <= f < HI for v in dv.values() for f in v), sum(len(v) for v in dv.values())]
    cnt['voynich_share'] = cnt['voynich_in_band'][0] / cnt['voynich_in_band'][1]
    cnt['voynich_full'] = [sum(f >= .9 for v in dv.values() for f in v), cnt['voynich_in_band'][1]]
    cnt['gc_P_loci'] = len(GC)
    zl_keys = {(l['page'], l['num']) for l in ZL}
    cnt['gc_loci_same_key_in_zl'] = sum(1 for l in GC if (l['page'], l['num']) in zl_keys)
    cnt['gap_loci_ZL_IT'] = len(gaps)
    cnt['gc_lines_gap_flagged'] = sum(1 for l in GC if l['gap'])
    json.dump(cnt, open(os.path.join(outd, 'counts.json'), 'w'), indent=1, sort_keys=True)
    # same-seed row: reviewed seed, own code
    mc = {'same_seed': run(GC, PUB_SEED)}
    mc['same_seed_ZL'] = run(ZL, PUB_SEED)
    mc['reps'] = [run(GC, 7000 + 101 * r) for r in range(reps)]
    json.dump(mc, open(os.path.join(outd, 'mc.json'), 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
