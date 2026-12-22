"""T837 summary. usage: t837_summary.py OUT. Reads numbers.csv, numbers_all.csv, handcheck.csv; writes adjudication.csv, summary.json, tables."""
import csv, json, sys, collections
from pathlib import Path
out = Path(sys.argv[1])
nums = list(csv.DictReader(open(out / 'numbers.csv')))
allnums = list(csv.DictReader(open(out / 'numbers_all.csv')))
by = {r['num_id']: r for r in nums}

# hand adjudication of every non-match and every non-exact match (read against the cited rows)
D = {}
def a(ids, cls, why):
    for i in ids.split():
        D[i] = (cls, why)
a('100 102', 'absent', 'swap-test shares come from F388/F391, not the cited F467')
a('101', 'absent', "`l` 76% is F391's pre-correction value; F388 (not cited here) gives 75%; line 310 says 75%")
a('103', 'absent', 'r change before stems (-7) is not in F467')
a('109 110', 'absent', 'z 7.4/7.3 are in F398 (T383a), not F689 whose z are matched variants (12.4, 8.2, 3.8; IT2a 7.9, 3.3)')
a('112', 'absent', '+10% nearby plumes is in F398')
a('114 115', 'absent', 'long-line .94 and last-word .70 are in no cited row')
a('118', 'absent', 'quoted 56% is the ZL value (results/t632); F708 gives IT2a 60% for B; transcription unstated in STRUCTURE.md: near-conflict')
a('119', 'absent', 'later-line t shares 31%/34% not in F708')
a('117', 'absent', 'false match: quoted A 60% (ZL) hit F708 IT2a B 60%; F708 gives A 65% for the same quantity; transcription unstated: near-conflict')
a('251', 'absent', 'panel count 14 not in F467 (panel is F454)')
a('349', 'absent', 'odds ratio 1.33 belongs to T680, not F478')
a('396', 'artifact', 'task range 610-614 in a table cell, not a quantity')
a('481 482 483 484 485', 'absent', 'T655 margin-column bits not in F322')
a('495 497 498', 'absent', 'plant-list sizes and detection rates not in F333 row')
a('501', 'absent', '108 languages not in F544')
a('744 746 747 748 749 750', 'absent', 'T776-T779 values not in F392')
a('773 774 775', 'absent', 'T439 values not in F496/F499/F507')
a('863', 'absent', 'follow-up count not in F001/F544')
a('985', 'absent', 'consistent by range: F634 says 23-27% (quoted "near 25%")')
a('995', 'absent', '23% against 9% not in F641/F643')
a('1024', 'absent', 'consistent by range: F660 gives 78% and 76% (quoted "about 77%")')
a('1077 1078', 'absent', '400-600 lines not in F721')
a('1085', 'absent', '47 empty cells not in F746-F756')
a('1172', 'absent', 'consistent by range: F668 gives 23.7% and 19.3% (quoted "about 20%")')
a('392', 'absent', 'false match: .08 hit "within 8%" in F668, a different quantity')
a('421', 'absent', 'false match: quoted 28% (B 24-28%) hit 28.7% below the whole-section, a different quantity')
a('745', 'absent', 'false match: +.48 hit ".5" in F392, a different quantity')
a('751', 'absent', 'false match: +.77 hit "IT2a 77% vs 46%", a different quantity')
a('776', 'absent', 'false match: 59% mid-line hit ".59" given the rest of the word, a different quantity')
for i in '386 387 388 479 795 878 1042 1043 1149 1150'.split():
    D[i] = ('match', 'non-exact match read by hand: same quantity')
with open(out / 'adjudication.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['num_id', 'line', 'f_ids', 'token', 'parser_class', 'parser_how', 'hand_class', 'reason', 'context'])
    for i, (c, why) in sorted(D.items(), key=lambda kv: int(kv[0])):
        n = by[i]
        w.writerow([i, n['line'], n['f_ids'], n['token'], n['cls'], n['how'], c, why, n['context']])

N = len(nums)
pm = sum(r['cls'] == 'match' for r in nums)
final = {r['num_id']: ('match' if r['cls'] == 'match' else 'absent') for r in nums}
for i, (c, _) in D.items():
    final[i] = c
art = [i for i, c in final.items() if c == 'artifact']
valid = N - len(art)
hm = sum(c == 'match' for c in final.values())
rangey = 3
S = dict(
    numbers_in_scope=N, sentences_in_scope=len({r['sid'] for r in nums}),
    parser_match=pm, parser_rate=round(pm / N, 4),
    parser_conflict_candidates=sum(r['cls'] == 'conflict_candidate' for r in nums),
    hand_artifacts=len(art), hand_valid_numbers=valid, hand_match=hm, hand_rate=round(hm / valid, 4),
    hand_conflicts=0, near_conflict_transcription=['117', '118'],
    lenient_rate_with_range_paraphrases=round((hm + rangey) / valid, 4),
    wide_match_rate=round(sum(1 for r in nums if r['cls'] == 'match' or r['wide_cls'] == 'match') / N, 4),
    nontrivial_parser_rate=None,
)
nt = [r for r in nums if r['trivial'] == '0']
S['nontrivial_n'] = len(nt)
S['nontrivial_parser_rate'] = round(sum(r['cls'] == 'match' for r in nt) / len(nt), 4)
S['trivial_n'] = N - len(nt)
S['out_of_scope_numbers'] = sum(1 for r in allnums if not r['f_ids'])
S['all_numbers'] = len(allnums)
hc = list(csv.DictReader(open(out / 'handcheck.csv')))
S['handcheck_agree'] = sum(int(r['agree']) for r in hc)
S['handcheck_n'] = len(hc)

sec = collections.defaultdict(lambda: [0, 0])
for r in nums:
    key = r['section'] + (' / item ' + r['item'] if r['item'] and r['section'] == 'The structure' else '')
    sec[r['section']][0] += 1; sec[r['section']][1] += r['cls'] == 'match'
S['by_section'] = {k: dict(n=v[0], match=v[1], rate=round(v[1] / v[0], 3)) for k, v in sec.items()}
# per cited finding: number of absent
fa = collections.Counter()
for i, c in final.items():
    if c == 'absent':
        for f in by[i]['f_ids'].split(): fa[f] += 1
S['absent_by_f'] = dict(fa.most_common(12))
# changelog (dated lines) vs rest
chg = [r for r in nums if r['context'] and r['section'] == 'Changelog']
S['changelog_n'] = len(chg); S['changelog_match'] = sum(r['cls'] == 'match' for r in chg)
(out / 'summary.json').write_text(json.dumps(S, indent=1))
print(json.dumps(S, indent=1))
