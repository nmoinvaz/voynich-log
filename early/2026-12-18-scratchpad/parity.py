import re, sys, math, collections
def H(c):
    n = sum(c.values()); return -sum(k/n*math.log2(k/n) for k in c.values())
def parity(stream, label):
    ev = collections.Counter(stream[0::2]); od = collections.Counter(stream[1::2])
    print(f'{label:28s} distinct {len(set(stream)):2d}  H(even pos) {H(ev):.2f}  H(odd pos) {H(od):.2f}  gap {abs(H(ev)-H(od)):.2f}')
# Voynich ZL, spaces removed, each line its own stream so parity restarts per line
vs = []
for line in open(sys.argv[1], encoding='latin-1'):
    if not line.startswith('<f'): continue
    body = re.sub(r'\{[^}]*\}|<[^>]*>|\[[^\]]*\]|@\d+;', '', line.split('>',1)[1])
    vs.append(''.join(c for c in body if c.isalpha()))
parity(''.join(vs), 'Voynich ZL (stream)')
# per-word parity: high/low nibble would show up inside words too
w = [x for x in re.split(r'[^a-z]+', ' '.join(re.sub(r'\{[^}]*\}|<[^>]*>|\[[^\]]*\]|@\d+;', ' ', l.split('>',1)[1]) for l in open(sys.argv[1], encoding='latin-1') if l.startswith('<f'))) if x]
ev = collections.Counter(c for x in w for c in x[0::2]); od = collections.Counter(c for x in w for c in x[1::2])
print(f'{"Voynich ZL (within words)":28s} distinct {len(set(ev)|set(od)):2d}  H(even pos) {H(ev):.2f}  H(odd pos) {H(od):.2f}  gap {abs(H(ev)-H(od)):.2f}')
# control: Latin plaintext hex-encoded
lat = open(sys.argv[2], encoding='utf-8').read()[:200000]
parity(lat.encode('latin-1', 'ignore').hex(), 'Latin -> hex (control)')
