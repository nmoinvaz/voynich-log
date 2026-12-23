"""Exploratory: how often each hand passes the F power gate over fresh draws of the whole gate.
Usage: t1505_replicates.py DL ARCHIVE OUT.json RECOUNT.json T700_RESULTS"""
import json
import random
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1505_recount as R  # noqa: E402

REPS = 40
share = json.load(open(sys.argv[4]))['ZL3b']['calibration']['F']['share']
out = dict(share=share, reps=REPS, readings={})
for reading in ('ZL3b', 'IT2a'):
    lines = R.load(reading)
    theirs = json.load(open(f'{sys.argv[5]}/gate_{reading}_F.json'))
    rows = {h: [] for h in '123'}
    for rep in range(REPS):
        R.POURS.clear()
        own_bar = {h: R.bars(lines, reading, h, f'rep{rep}')['F'] for h in '123'}
        for h in '123':
            target = R.group_of(lines, h)
            words = [w for l in target if l['clean'] and l['p0'] for w in l['words']]
            random.Random(f'rep{rep}').shuffle(words)
            src = R.Source(words)
            lows = []
            for d in range(R.DRAWS):
                tag = f'rep{rep} {reading} {h} {d}'
                lows.append(R.fit(R.planted(target, src, 'F', share, tag), 'F').ci(random.Random(tag))[0])
            rows[h].append(dict(own_bar=own_bar[h], hits_own_bar=sum(x > own_bar[h] for x in lows),
                                hits_t700_bar=sum(x > theirs[h]['bar'] for x in lows)))
    out['readings'][reading] = summary = {}
    for kind in ('hits_own_bar', 'hits_t700_bar'):
        s = summary[kind] = {h: dict(mean=mean(r[kind] for r in rows[h]), min=min(r[kind] for r in rows[h]),
                                     max=max(r[kind] for r in rows[h]),
                                     pass_share=mean(r[kind] >= 16 for r in rows[h])) for h in '123'}
        n = [sum(rows[h][i][kind] >= 16 for h in '123') for i in range(REPS)]
        s['replicates_with_testable_hands'] = {k: n.count(k) for k in range(4)}
    summary['own_bar_mean'] = {h: mean(r['own_bar'] for r in rows[h]) for h in '123'}
    print(reading, json.dumps(summary), flush=True)
json.dump(out, open(sys.argv[3], 'w'), indent=1)
