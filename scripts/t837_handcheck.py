"""T837 hand check. usage: t837_handcheck.py REPO OUT sample|merge"""
import csv, random, sys
from pathlib import Path
repo, out, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
nums = list(csv.DictReader(open(out / 'numbers.csv')))
rows = {r['id']: r for r in csv.DictReader(open(repo / 'findings.csv'))}
idx = sorted(random.Random(837).sample(range(len(nums)), 30))
if mode == 'sample':
    lines = []
    for k, i in enumerate(idx, 1):
        n = nums[i]
        lines.append(f"## H{k}: num_id {n['num_id']}, STRUCTURE.md line {n['line']}, token `{n['token']}`, cites {n['f_ids']}\n")
        lines.append('context: ' + n['context'] + '\n')
        for f in n['f_ids'].split():
            r = rows.get(f)
            if r:
                lines.append(f"- {f} ({r['task_id']}): {r['finding']} || {r['key_numbers']} || {r['controls']} || {r['caveats']}\n")
        lines.append('\n')
    (out / 'handcheck_sample.md').write_text('\n'.join(lines))
    print(len(idx), 'sampled')
else:
    man = {r['h']: r for r in csv.DictReader(open(out / 'handcheck_manual.csv'))}
    res = []
    agree = 0
    for k, i in enumerate(idx, 1):
        n = nums[i]; m = man['H%d' % k]
        pc = 'match' if n['cls'] == 'match' else 'absent'
        ok = int(pc == m['hand_class'])
        agree += ok
        res.append(dict(h='H%d' % k, num_id=n['num_id'], line=n['line'], f_ids=n['f_ids'], token=n['token'],
                        parser_class=n['cls'], parser_how=n['how'], hand_class=m['hand_class'], agree=ok, note=m['note']))
    with open(out / 'handcheck.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0].keys())); w.writeheader(); w.writerows(res)
    print('agree', agree, 'of', len(res))
