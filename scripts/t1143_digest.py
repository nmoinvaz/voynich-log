import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1143_recount as R
dl, out = sys.argv[1], sys.argv[2]
want = {'ZL3b': '40019af922cbe2f0e5369d1d522f44aad61e739eee7daea71857ec96b32d07c5',
        'IT2a': '2e5c1610f187299f4e0c2128437e8f1fe07ee42b80fb31463565c89329c89e41'}
lines = ['file,variant,digest,matches_plan']
for name in ('ZL3b', 'IT2a'):
    pages, order = R.load(os.path.join(dl, 'ivtff', f'{name}-n.txt'), 't442')
    c = R.strata(R.cells_of(pages, order))
    t = sorted(((k, v[0], v[1], v[2]) for k, v in c.items()))
    t2 = sorted(((k, v[0], v[1], v[2]) for k, v in R.informative(c).items()))
    for var, tt in (('all_cells', t), ('informative_only', t2)):
        for rep in ('tuple_list', ):
            dg = hashlib.sha256(repr(tt).encode('utf-8')).hexdigest()
            lines.append(f'{name},{var},{dg},{int(dg == want[name])}')
open(os.path.join(out, 'pilot_digest.csv'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
