"""Diagnostic, run after the blind counts were committed: compare parses chant by chant with mx.parse.
Usage: t1573_diag.py"""
import json, os
import ast, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
# only parse() and RANK are taken from mx.py, so none of its imports run
with open(os.path.join(HERE, 'mx.py')) as f:
    tree = ast.parse(f.read())
tree.body = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == 'parse')
             or (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'RANK')]
mx = {'re': re}
exec(compile(tree, 'mx.py', 'exec'), mx)

path = os.path.join(HERE, 't1573_reviewed.py')
with open(path) as f:
    src = f.read().replace('\nmain(sys.argv[1])', '')
ns = {'__file__': path}
exec(compile(src, path, 'exec'), ns)

with open(os.path.join(HERE, '..', 'results', 'mx_chants.json')) as f:
    rows = json.load(f)
differ, chars, examples = 0, Counter(), []
for r in rows:
    theirs = [w for _, w in mx['parse'](r['v'])]
    mine = ns['parse'](r['v'], ns['REVIEWED'])
    if theirs != mine:
        differ += 1
        chars.update(set(r['v']) - set('123456789abcdefghjklmnopqrsABCDEFGHJKLMNOPQRS-'))
        if len(examples) < 3:
            examples.append(r['v'][:120])
print('chants', len(rows), 'parsed differently', differ)
print('other characters in them', chars.most_common(8))
for e in examples:
    print(repr(e))
