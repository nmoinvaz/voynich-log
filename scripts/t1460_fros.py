"""Outside the fixed rule: ZL rows with the page fRos given its header. Usage: t1460_fros.py DL_DIR OUT_CSV"""
import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1460_recount as rc  # noqa: E402

hdr = rc.headers()
with_ros = dict(hdr)
for line in open(f'{rc.DL}/ivtff/ZL3b-n.txt', encoding='utf-8'):
    m = re.match(r'<(fRos)>\s*<!(.*)>', line)
    if m:
        with_ros[m[1]] = dict(re.findall(r'\$(\w)=(\w+)', m[2]))
W = rc.loci('ZL3b-n.txt')
out = []
for name, h in (('as_logged', hdr), ('with_fRos', with_ros)):
    c = rc.Corpus(W, h)
    for seed in range(40):
        rows, nopool = c.score(c.labels, random.Random(seed), False)
        v = rc.summarize(rows, random.Random(seed))
        v['nopool'] = nopool
        v['call_refuted'] = int(rc.call(v) == 'refuted')
        v['call_supported'] = int(rc.call(v) == 'supported')
        out.append((name, seed, v))
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(('headers', 'name', 'mean', 'min', 'max'))
    for name in ('as_logged', 'with_fRos'):
        runs = [v for n, _, v in out if n == name]
        for k in runs[0]:
            x = [r[k] for r in runs]
            w.writerow((name, k, f'{sum(x) / len(x):.4g}', f'{min(x):.4g}', f'{max(x):.4g}'))
