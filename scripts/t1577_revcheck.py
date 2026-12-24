"""T1577 phase 2 checks: compare the rev outputs (reviewed conventions) with the printed values.
revrows(rdir, add) calls add(id, quantity, target, own, tolerance, ok, deciding, location, note)."""
import json, math, itertools, statistics as st

KEYS6 = ['edge', 'R', 'halves', 'wordmi', 'Rlast', 'types']
FLOOR = dict(edge=.02, R=.02, wordmi=.01, halves=.03, types=300, Rlast=.03)
R452 = 'results/t452/REPORT.md'; R448 = 'results/t448/t448.md'
PRINT = {
 'Voynich': {'A': dict(edge=.119, R=.08, wordmi=.060, halves=.189, types=2966, Rlast=.491), 'B': dict(edge=.225, R=.14, wordmi=.082, halves=.259, types=2307, Rlast=.615)},
 'Bible':   {'A': dict(edge=.050, R=.07, wordmi=.197, halves=.290, types=2649, Rlast=.750), 'B': dict(edge=.031, R=.05, wordmi=.106, halves=.315, types=2649, Rlast=.768)},
 'Pliny':   {'A': dict(edge=.062, R=.09, wordmi=.168, halves=.185, types=4272, Rlast=.757), 'B': dict(edge=.034, R=.05, wordmi=.048, halves=.174, types=4896, Rlast=.722)},
 'Timm':    {'A': dict(edge=.018, R=.01, wordmi=.056, halves=.281, types=2121, Rlast=.515), 'B': dict(edge=.018, R=.01, wordmi=.056, halves=.281, types=2121, Rlast=.514)},
}
T448LINE = dict(edge=20, R=21, wordmi=23, halves=26, types=28, Rlast=31)
R452LINE = dict(edge=21, R=22, halves=23, wordmi=24, Rlast=25, types=26)
DIG = dict(edge=3, R=2, wordmi=3, halves=3, types=0, Rlast=3)


def jsd_of(p, q):
    keys = sorted(set(p) | set(q)); m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in keys}
    def kl(a): return sum(a[k] * math.log2(a[k] / m[k]) for k in keys if k in a and a[k] > 0)
    return (kl(p) + kl(q)) / 2


def revrows(rd, add):
    b = json.load(open(rd + '/rev_base.json'))
    import glob, re
    allseeds = sorted(int(re.search(r'rev_seed_(\d+)', f)[1]) for f in glob.glob(rd + '/rev_seed_*.json'))
    sd = {s: json.load(open(rd + f'/rev_seed_{s}.json')) for s in allseeds}
    out = {}
    # 1 Voynich values
    for L in 'AB':
        for k in KEYS6:
            own = b['Voynich'][L][k]; t = PRINT['Voynich'][L][k]
            tol = 'last printed digit' + (' (+ tolerance .0025 = 4 SE + half digit, SE .0003 from 20 reseeded runs)' if k == 'Rlast' else '')
            ok = (round(own, DIG[k]) == t) if k != 'Rlast' else abs(own - t) <= .0025
            add(f'R_voy_{k}_{L}', f'Voynich {L} {k}', t, round(own, 4) if k != 'types' else round(own), tol, ok, True, R452 + f':{R452LINE[k]}',
                'reviewed loader: letters in {..} kept, P loci, A/B by $L')
    # 2 plain texts, T448 table
    for name in ('Bible', 'Pliny', 'Timm'):
        for L in 'AB':
            src = b['t448'][name][L]
            if name == 'Pliny' and L == 'B': src = b['t452'][name][L]   # T448 used word 30,000 for streams over 200,000 words (whole file)
            for k in KEYS6:
                own = src[k]; t = PRINT[name][L][k]
                ok = (round(own, DIG[k]) == t) if k != 'Rlast' else abs(own - t) <= .0025
                add(f'R_{name}_{k}_{L}', f'{name} plain, layout {L}, {k}', t, round(own, 4) if k != 'types' else round(own),
                    'last printed digit' + (' (+ draw tolerance)' if k == 'Rlast' else ''), ok, True,
                    R448 + f":{T448LINE[k] + (22 if L == 'B' else 0)}")
    # 3 ranking from the Voynich values computed here is the 6-set by construction; check the set from printed values in phase 1.
    # 4 controls
    c = b['ctrl']
    add('R_tokens', 'Latin tokens', 60010, c['tokens'], 'exact', c['tokens'] == 60010, True, R452 + ':14')
    add('R_func', 'Latin function tokens', 23245, c['latin_func_tokens'], 'exact', c['latin_func_tokens'] == 23245, True, R452 + ':15',
        'function list copied from the reviewed script')
    D = {'Latin': b['t452']['Bible'], 'Pliny': b['t452']['Pliny'], 'Timm': b['t452']['Timm']}
    add('R_latinB_types', 'Latin types per 10k, layout B', 3068, round(D['Latin']['B']['types']), 'exact', round(D['Latin']['B']['types']) == 3068, False, R452 + ':47')
    for s in (452, 453, 454):
        o = sd[s]
        for v in ('Italian', 'German'):
            add(f'R_f0_{v}_{s}', f'f=0 {v} identical to Latin, seed {s}', True, o[f'ctrl_{v}']['f0_identical'], 'exact', o[f'ctrl_{v}']['f0_identical'], True, R452 + ':14')
            add(f'R_funcunch_{v}_{s}', f'f=1 {v} function tokens unchanged, seed {s}', True, o[f'ctrl_{v}_1']['func_unchanged'], 'exact',
                o[f'ctrl_{v}_1']['func_unchanged'], True, R452 + ':15')
        for v, tg in (('Italian', .996), ('German', 1.0)):
            sh = o[f'ctrl_{v}_1']['share']
            add(f'R_share1_{v}_{s}', f'content replaced at f=1, {v}, seed {s}', tg, round(sh, 4), 'last printed digit', round(sh, 3) == tg, True, R452 + ':15')
        add(f'R_empty_It_{s}', f'Italian verses lacking vernacular content word, seed {s}', 14, o['ctrl_Italian_1']['empty_verses'], 'exact',
            o['ctrl_Italian_1']['empty_verses'] == 14, True, R452 + ':15')
    shr = {'Italian': {.25: .248, .5: .496, .75: .745}, 'German': {.25: .248, .5: .498, .75: .748}}
    for v in shr:
        for f, t in shr[v].items():
            vals = [sd[s][f'ctrl_{v}_{f:g}']['share'] for s in (452, 453, 454)]
            add(f'R_share_{v}_{f}', f'realized share {v} f={f} (seed 452 / mean of 452-454)', t, f'{vals[0]:.4f} / {st.mean(vals):.4f}',
                'seed 452 same draws: last printed digit; seeds 453,454 within 4 SE + half digit', round(vals[0], 3) == t, True, R452 + ':16')
    for v, tg in (('German', 1926), ('Italian', 2129)):
        own = sd[452][f'{v}_1']['B']['types']
        add(f'R_types_{v}', f'{v} f=1 types per 10k, layout B', tg, round(own), 'exact', round(own) == tg, False, R452 + ':47')
    # 5 pair scoring
    Vd = {k: b['Voynich']['B'][k] - b['Voynich']['A'][k] for k in KEYS6}
    summ = {}
    for s in allseeds:
        o = sd[s]; Dd = dict(D)
        for n in o:
            if n.startswith(('Italian_', 'German_')) and 'ctrl' not in n: Dd[n] = o[n]
        def val(x, L, k): return Dd[x][L][k]
        def hit(x, y):
            return [k for k in KEYS6 if (val(y, 'B', k) - val(x, 'A', k)) * Vd[k] > 0 and abs(val(y, 'B', k) - val(x, 'A', k)) >= FLOOR[k]]
        def jd(x, y): return jsd_of(Dd[x]['A']['bg'], Dd[y]['B']['bg'])
        pairs = []
        for v in ('Italian', 'German'):
            tx = lambda f: 'Latin' if f == 0 else f'{v}_{f:g}'
            for f1, f2 in itertools.permutations([0.0, .25, .5, .75, 1.0], 2): pairs.append((tx(f1), tx(f2)))
        for f in (.25, .5, .75, 1.0): pairs += [(f'Italian_{f:g}', f'German_{f:g}'), (f'German_{f:g}', f'Italian_{f:g}')]
        assert len(pairs) == 48
        sc = [(x, y, hit(x, y), jd(x, y)) for x, y in pairs]
        bl = [('Latin', 'Pliny'), ('Pliny', 'Latin')]
        bs = {f'{x}->{y}': hit(x, y) for x, y in bl}
        vj = jsd_of(b['Voynich_bg']['A'], b['Voynich_bg']['B'])
        timm = hit('Timm', 'Timm')
        same = max(len(hit(x, x)) for x in ['Latin'] + [n for n in Dd if '_' in n])
        best = max(len(h) for _, _, h, _ in sc)
        n4 = [f'{x}->{y}' for x, y, h, _ in sc if len(h) >= 4]
        jb = [len(h) for _, _, h, j in sc if abs(j - vj) <= .25 * vj]
        j4 = [j for _, _, h, j in sc if len(h) >= 4]
        summ[s] = dict(vj=vj, bs=bs, timm=timm, same=same, best=best, n4=n4, jb_n=len(jb), jb_best=max(jb) if jb else None,
                       j4=(min(j4), max(j4)) if j4 else None, scores={f'{x}->{y}': h for x, y, h, _ in sc if len(h) >= 3})
    s0 = summ[452]
    base_best = {s: max(len(v) for v in summ[s]['bs'].values()) for s in allseeds}
    add('R_call_all', f'call over seeds {allseeds[0]}-{allseeds[-1]} ({len(allseeds)} seeds): best mix <= better baseline order',
        'refuted in every seed', f"best mix {[summ[s]['best'] for s in allseeds]}; baseline {[base_best[s] for s in allseeds]}", 'exact',
        all(summ[s]['best'] <= base_best[s] for s in allseeds), False, R452 + ':35')
    lo = min(summ[s]['j4'][0] for s in allseeds if summ[s]['j4']); hi = max(summ[s]['j4'][1] for s in allseeds if summ[s]['j4'])
    worst = max(allseeds, key=lambda s: summ[s]['j4'][1] if summ[s]['j4'] else 0)
    add('R_j4_all', f'JSD range of pairs scoring 4, over seeds {allseeds[0]}-{allseeds[-1]}', '.025-.054', f'{lo:.3f}-{hi:.3f} (max at seed {worst})',
        'last printed digit', round(lo, 3) == .025 and round(hi, 3) == .054, False, R452 + ':41',
        'the .025-.054 range is seed 452 and 454; seed 453 adds German .25 -> German 1 with JSD .094, equal to the Voynich A-B JSD')
    o = sd[452]; Dd = dict(D)
    for n in o:
        if n.startswith(('Italian_', 'German_')) and 'ctrl' not in n: Dd[n] = o[n]
    same_bad = all(Dd[n]['B'][k] - Dd[n]['A'][k] <= 0 for n in Dd for k in ('edge', 'R'))
    add('R_wrongway', 'edge and R: B <= A for every text in its own two layouts (seed 452)', True, same_bad, 'exact', same_bad, True, R452 + ':43')
    mixn = [n for n in Dd if '_' in n]
    rp = [(x, y, round(Dd[y]['B']['R'] - Dd[x]['A']['R'], 3)) for x in mixn + ['Latin'] for y in mixn + ['Latin'] if x != y and Dd[y]['B']['R'] - Dd[x]['A']['R'] >= FLOOR['R']]
    ep = [(x, y) for x in mixn + ['Latin'] for y in mixn + ['Latin'] if x != y and Dd[y]['B']['edge'] - Dd[x]['A']['edge'] >= FLOOR['edge']]
    add('R_ceiling', 'no mix pair (X in A, Y in B) can reach R or edge, so a mix scores at most 4 of 6 (seed 452; 72 ordered mix/Latin pairs)',
        'none reach R or edge', f'edge reached by {len(ep)} pairs; R reached by {len(rp)} pairs, e.g. {rp[:3]}', 'exact', not rp and not ep, False, R452 + ':43',
        'the sentence holds for each text against itself, not for pairs; the one pair that reaches R (German .75 in A, Latin in B) scores 2 of 6 (R, word-pair MI)')
    json.dump({s: {k: v for k, v in summ[s].items() if k != 'scores'} for s in allseeds}, open(rd + '/../rev_seed_table.json', 'w'), indent=1, sort_keys=True)
    add('R_JSD', 'glyph-bigram JSD, Voynich A vs B', .094, round(s0['vj'], 4), 'last printed digit', round(s0['vj'], 3) == .094, True, R452 + ':28')
    add('R_base_BP', 'Bible(A) vs Pliny(B) score', 0, len(s0['bs']['Latin->Pliny']), 'exact', len(s0['bs']['Latin->Pliny']) == 0, True, R452 + ':33', str(s0['bs']['Latin->Pliny']))
    add('R_base_PB', 'Pliny(A) vs Bible(B) score', 4, len(s0['bs']['Pliny->Latin']), 'exact', len(s0['bs']['Pliny->Latin']) == 4, True, R452 + ':34', str(s0['bs']['Pliny->Latin']))
    add('R_timm', 'Timm one text in both layouts', 0, len(s0['timm']), 'exact', len(s0['timm']) == 0, True, R452 + ':37', str(s0['timm']))
    add('R_same', 'best same-text pair', 2, s0['same'], 'exact', s0['same'] == 2, False, R452 + ':38')
    for s, tgt in ((452, 3), (453, 4), (454, 3)):
        add(f'R_best_{s}', f'best mix pair of 48, seed {s}', 4, summ[s]['best'], 'exact', summ[s]['best'] == 4, True, R452 + ':35')
        add(f'R_n4_{s}', f'mix pairs scoring 4, seed {s}', tgt, len(summ[s]['n4']), 'exact', len(summ[s]['n4']) == tgt, True, R452 + ':36', ' '.join(summ[s]['n4']))
    j4 = s0['j4']
    add('R_j4', 'JSD range of the pairs scoring 4 (seed 452)', '.025-.054', f"{j4[0]:.3f}-{j4[1]:.3f}" if j4 else 'none',
        'last printed digit', bool(j4) and round(j4[0], 3) == .025 and round(j4[1], 3) == .054, True, R452 + ':41')
    add('R_band', 'best score among mix pairs with JSD within 25% of the Voynich (n=9)', '3 (9 pairs)', f"{s0['jb_best']} ({s0['jb_n']} pairs)", 'exact',
        s0['jb_best'] == 3 and s0['jb_n'] == 9, False, R452 + ':39')
    verdict = 'refuted' if all(s['best'] <= max(len(v) for v in s['bs'].values()) for s in summ.values()) else 'not refuted'
    add('R_call', 'call: no mix beats the better baseline order', 'refuted', verdict, 'exact', verdict == 'refuted', True, R452 + ':3')
    return summ
