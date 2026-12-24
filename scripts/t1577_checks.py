"""T1577: build checks.csv and tables.md from run outputs. Args: DL RUNDIR OUTDIR"""
import sys, os, json, glob, math, csv, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1577_voy as V, t1577_texts as T, t1577_mix as M, t1577_traits as R

DL, RUN, OUT, REV = sys.argv[1:5]
R452 = 'results/t452/REPORT.md'
R448 = 'results/t448/t448.md'
rows = []
PHASE = ['own-1']


def add(cid, qty, target, own, tol, ok, deciding, loc, note=''):
    rows.append(dict(phase=PHASE[0], id=cid, quantity=qty, target=target, own=own, tolerance=tol,
                     status='match' if ok else 'differs', deciding='yes' if deciding else 'no',
                     location='' if ok else loc, note=note))


# ---- deterministic text checks
ids, bw = T.bible_words(DL + '/bible/Latin.xml')
lat = [w for v in bw for w in v]
add('C01', 'Latin tokens', 60010, len(lat), 'exact', len(lat) == 60010, True, R452 + ':6')
add('C02', 'last verse id of the 60k stream', 'b.NUM.2.18', ids[-1], 'exact', ids[-1] == 'b.NUM.2.18', False, R452 + ':6',
    'target from F548 note (Genesis 1 to Numbers 2:18)')
add('C03', 'Latin Bible types per 10k, layout A', 2649, len(set(lat[:10000])), 'exact', len(set(lat[:10000])) == 2649, False, R448 + ':28')
add('C04', 'Latin Bible types per 10k, layout B (stream from word 30,000)', 3068, len(set(lat[30000:40000])), 'exact',
    len(set(lat[30000:40000])) == 3068, False, R452 + ':47')
tm = [w for l in T.timm(DL + '/timm/timm_generated_text.txt') for w in l]
add('C05', 'Timm types per 10k', 2121, len(set(tm[:10000])), 'exact', len(set(tm[:10000])) == 2121, False, R448 + ':28')
pl = T.pliny(DL + '/pliny/phi0978.phi001.perseus-lat2.xml')
add('C06', 'Pliny words (books 20-27)', 78499, len(pl), 'exact (source note)', len(pl) == 78499, False,
    'dl/pliny/SOURCE.md', 'target from dl/pliny/SOURCE.md, not from the T452 report')
add('C07', 'Pliny types per 10k, layout A', 4272, len(set(pl[:10000])), 'exact', len(set(pl[:10000])) == 4272, True, R448 + ':28',
    'Pliny tokenization unstated')
add('C08', 'Pliny types per 10k, layout B (from 30,000)', 4896, len(set(pl[30000:40000])), 'exact',
    len(set(pl[30000:40000])) == 4896, True, R448 + ':50', 'Pliny tokenization/offset unstated')
for lang, tgt in (('Italian', 14), ('German', 0)):
    vb = {i: T.words(t) for i, t in T.bible(DL + '/bible/%s.xml' % lang)}
    none = sum(1 for i in ids if not vb.get(i))
    add('C09' + lang[0], f'verses with no {lang} content word (no vernacular filter)', tgt, none, 'exact', none == tgt, True, R452 + ':15')
# Voynich under three loaders
for name, kw in (('delete', dict(loci='PLCR', brace='delete')), ('keep', dict(loci='PLCR', brace='keep')),
                 ('P_delete', dict(loci='P', brace='delete'))):
    pg = V.load(DL + '/ivtff/ZL3b-n.txt', **kw)
    for k, tgt in (('A', 2966), ('B', 2307)):
        tk = [w for l in V.layout(pg, k) for w in l]
        n = len(set(tk[:10000]))
        add('C10' + name[0] + k, f'Voynich {k} types per 10k, loader {name}', tgt, n, 'exact', n == tgt, name == 'delete', R452 + ':26',
            f'{len(tk)} tokens; no loader variant tried reproduces both')

# ---- run outputs
files = sorted(glob.glob(RUN + '/score_*.json'))
res = [json.load(open(f)) for f in files]
r0 = res[0]
seeds = {}
for r in res:
    seeds.update(r['seeds'])
seeds = {int(k): v for k, v in seeds.items()}
voyT, DIFF = r0['voyT'], r0['DIFF']
for t, (ta, tb) in {'edge': (.119, .225), 'R': (.08, .14), 'halves': (.189, .259), 'wp': (.060, .082), 'types': (2966, 2307)}.items():
    for k, tgt in (('A', ta), ('B', tb)):
        own = voyT[k][t]
        dig = 0 if t == 'types' else (2 if t in ('R',) else 3)
        okv = round(own, dig) == tgt if t != 'types' else round(own) == tgt
        add(f'V_{t}_{k}', f'Voynich {k} {t} (own definition)', tgt, round(own, 3) if t != 'types' else round(own),
            'last printed digit', okv, True, R452 + ':%d' % {'edge': 21, 'R': 22, 'halves': 23, 'wp': 24, 'types': 26}[t],
            'definition unstated' if t in ('halves', 'wp') else 'sign unit / loader unstated')
add('V_RLAST', 'Last-sign share R_last', '.491/.615', 'definition not recoverable', 'last printed digit', False, True, R452 + ':25',
    'no report defines it')
add('V_JSD', 'Glyph-bigram JSD, Voynich A vs B', .094, round(r0['voyJ'], 3), 'last printed digit', round(r0['voyJ'], 3) == .094, True, R452 + ':28',
    'bigram unit and boundary marks unstated')
add('V_LF', 'Latin function tokens in 60,010', 23245, r0['lf_tokens'], 'exact', r0['lf_tokens'] == 23245, True, R452 + ':15',
    'the 190-word list is not in any report')

# draw-based: realized shares
tg = {'Italian': {.25: .248, .5: .496, .75: .745}, 'German': {.25: .248, .5: .498, .75: .748}}
for vn in tg:
    for f, t in tg[vn].items():
        sh = [s['stats'][f'{vn}_{f}']['share'] for s in seeds.values()]
        m, sd = st.mean(sh), st.pstdev(sh)
        n = seeds[452]['stats'][f'{vn}_{f}']['content']
        se_t = math.sqrt(t * (1 - t) / n); se_o = sd / math.sqrt(len(sh))
        tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + .0005
        add(f'S_{vn}_{f}', f'realized share {vn} f={f}', t, round(m, 4), f'+-{tol:.4f} (4 SE + half digit)', abs(m - t) <= tol, True, R452 + ':16')
for vn, tgt in (('Italian', .996), ('German', 1.0)):
    m = st.mean(s['stats'][f'{vn}_1.0']['share'] for s in seeds.values())
    add(f'S_{vn}_1', f'content replaced at f=1, {vn}', tgt, round(m, 4), 'exact to printed digits', round(m, 3) == tgt, True, R452 + ':15')
for vn, tgt in (('German', 1926), ('Italian', 2129)):
    own = seeds[452]['tr'][f'{vn}_1.0']['B']['types']
    add(f'S_types_{vn}', f'{vn} f=1 types per 10k, layout B', tgt, own, 'exact (f=1 draws nothing)', own == tgt, False, R452 + ':47',
        'Italian pick depends on verses lacking a vernacular word')
# f=0 identity (own: f=0 draws nothing)
t0, _ = M.mix(ids, bw, {}, set(M.LATIN_FUNCTION), set(), 0.0, 1)
add('S_f0', 'f=0 stream equals plain Latin', 'identical', 'identical' if t0 == lat else 'differs', 'exact', t0 == lat, True, R452 + ':14')

# pair scoring (own definitions, five of the six traits)
TR = ['edge', 'R', 'halves', 'wp', 'types']


def score(ta, tb, ff):
    return [t for t in TR if (tb[t] - ta[t]) * DIFF[t] > 0 and abs(tb[t] - ta[t]) >= ff * abs(DIFF[t])]


b = r0['base']
tab = ['| floor | seed stat | best mix pair | pairs at best | JSD of best pairs | Pliny(A) Bible(B) | Bible(A) Pliny(B) | Timm |', '|---|---|---|---|---|---|---|---|']
summary = {}
for ff in (0.0, .25):
    pb = score(b['pliny']['A'], b['bible']['B'], ff); bp = score(b['bible']['A'], b['pliny']['B'], ff)
    tmm = max(len(score(b['timm']['A'], b['timm']['B'], ff)), 0)
    bests, nbest, jr, n_gt = [], [], [], []
    for sd, s in sorted(seeds.items()):
        sc = [(len(p['s0' if ff == 0 else 's25']), p) for p in s['pairs']]
        mx = max(c for c, _ in sc)
        at = [p for c, p in sc if c == mx]
        bests.append(mx); nbest.append(len(at)); jr.append((min(p['jsd'] for p in at), max(p['jsd'] for p in at)))
        n_gt.append(sum(1 for c, _ in sc if c > max(len(pb), len(bp))))
    summary[ff] = dict(pliny_bible=pb, bible_pliny=bp, timm=tmm, best=bests, nbest=nbest, jsd=jr, n_gt=n_gt)
    tab.append(f'| {ff} | seeds 452-463 | {bests} | {nbest} | {[(round(a,3),round(b2,3)) for a,b2 in jr]} | {len(pb)} {pb} | {len(bp)} {bp} | {tmm} |')
json.dump(summary, open(OUT + '/own_scores.json', 'w'), indent=1, sort_keys=True)
open(OUT + '/own_scores.md', 'w').write('\n'.join(tab) + '\n')
for ff in (0.0, .25):
    s = summary[ff]
    mode = st.mode(s['best'])
    tgt_in = 4
    add(f'P_best_{ff}', f'best mix pair of 48, own five-trait score (floor {ff} x |Voynich diff|)', 4, mode,
        'modal over 12 seeds; target scored 6 traits', False, True, R452 + ':35',
        'own scale is 5 traits (R_last not definable): not comparable; see own_scores.md')
    add(f'P_base_{ff}', f'Pliny(A) Bible(B) own score (floor {ff})', 4, len(s['pliny_bible']), 'exact', False, True, R452 + ':34',
        f"{s['pliny_bible']}; R_last missing so the target 4 cannot be reached by 3 traits + R_last unless R_last passes")
    add(f'P_base2_{ff}', f'Bible(A) Pliny(B) own score (floor {ff})', 0, len(s['bible_pliny']), 'exact', len(s['bible_pliny']) == 0, True, R452 + ':33')
    add(f'P_timm_{ff}', f'Timm one text in both layouts (floor {ff})', 0, s['timm'], 'exact', s['timm'] == 0, True, R452 + ':37')
import t1577_revcheck as RC
PHASE[0] = 'rev-2'
summ = RC.revrows(REV, add)
json.dump(summ, open(OUT + '/rev_scores.json', 'w'), indent=1, sort_keys=True)
with open(OUT + '/checks.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(len(rows), 'rows;', sum(1 for r in rows if r['status'] == 'differs'), 'differ')
