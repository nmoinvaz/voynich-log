import sys, itertools
sys.argv = [sys.argv[0], sys.argv[1], 'none']
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import t1391_recount as R
rows = []
for brace, alt, comma, apos, bad, loci in itertools.product(('delete', 'keep'), 'ab', ('sep', 'join'), ('drop', 'unit'), ('drop', 'keep'), ('all', 'P')):
    pg = R.load_zl(brace, alt, comma, apos, bad, loci)
    def cnt(lang):
        n = 0
        for lg, w, ln in pg:
            if lg != lang: continue
            if apos == 'unit': w = w.replace("'", '\x01') if False else w
            n += len(R.units(w)) >= 4
        return n
    rows.append((brace, alt, comma, apos, bad, loci, cnt('A'), cnt('B')))
with open(R.OUT + '/grid_counts.csv', 'w') as f:
    f.write('brace,alt,comma,apos,bad,loci,A,B\n')
    for r in rows: f.write(','.join(map(str, r)) + '\n')
hit = [r for r in rows if r[6] == 7072 or r[7] == 17359]
print(len(rows), 'cells; exact on A or B:', hit)
print('A range', min(r[6] for r in rows), max(r[6] for r in rows), 'B range', min(r[7] for r in rows), max(r[7] for r in rows))
