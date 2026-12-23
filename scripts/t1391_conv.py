import re, sys, os, html, unicodedata, random
sys.argv = [sys.argv[0], sys.argv[1], 'none']
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import t1391_recount as R

TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')

def load(brace):
    lang, out = {}, []
    for raw in open(R.DL + '/ivtff/ZL3b-n.txt', encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m: continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1', t) if brace == 'keep' else re.sub(r'\{[^}]*\}', '', t)
        t = t.replace(',', '.')
        for x in t.split('.'):
            if re.fullmatch(r'[a-z]+', x): out.append((lang.get(m[1]), tuple(TOK.findall(x)), 0))
    return out

def bible_latin(n=40000):
    raw = open(R.DL + '/bible/Latin.xml', encoding='utf-8').read()
    words = []
    for seg in re.findall(r'<seg(?:\s[^>]*)?>(.*?)</seg>', raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize('NFC', html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in 'LM': cur.append(ch)
            elif cur: words.append(cur); cur = []
        if cur: words.append(cur)
        if len(words) >= 120000: break
    return [tuple(''.join(w)) for w in words[:n]]

def replay5(pairs):
    ends = [a for a, _ in pairs]; base = 0
    for s in range(5):
        st = [b for _, b in pairs]; random.Random(s).shuffle(st); base += R.mi_of(list(zip(ends, st)))[0]
    mi, a, b = R.mi_of(pairs)
    return (mi - base / 5) / min(R.ent(a), R.ent(b))

lines = []; V = {}
for brace in ('delete', 'keep'):
    z = load(brace)
    for lang in 'AB':
        pr = [(w[:len(w) // 2], w[len(w) // 2:]) for lg, w, _ in z if lg == lang and len(w) >= 4]
        r = R.ratio(pr, 200)
        V[(lang, brace)] = (len(pr), r['ratio'], r['ratio_se'], replay5(pr))
        lines.append('%s loader=%s n=%d ratio200=%.5f se=%.5f replay5=%.5f' % (lang, brace, len(pr), r['ratio'], r['ratio_se'], replay5(pr)))
lw = bible_latin()
pr = [(w[:len(w) // 2], w[len(w) // 2:]) for w in lw if len(w) >= 4]
r = R.ratio(pr, 200)
V['L'] = (len(pr), r['ratio'], r['ratio_se'], replay5(pr))
lines.append('Latin first40000 n=%d ratio200=%.5f se=%.5f replay5=%.5f' % (len(pr), r['ratio'], r['ratio_se'], replay5(pr)))
open(R.OUT + '/conv_reviewed.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))

import math
rows = [('check', 'logged', 'own', 'tolerance', 'pass', 'case')]
ZL = 'scripts/t177_183.py:19'
def tok(name, logged, own, case):
    rows.append((name, logged, own, 0, own == logged, case))
def rat(name, logged, key, case, tdraws=5):
    n, rt, se, rp = V[key]
    sd = math.sqrt(se ** 2 + (se * math.sqrt(200 / tdraws)) ** 2)
    tol = 4 * sd + 0.0005
    rows.append((name, logged, '%.4f' % rt, '%.4f' % tol, abs(rt - logged) <= tol, case))
    sd1 = math.sqrt(2) * se
    rows.append((name + ' (plan assumption SE_t=SE_o)', logged, '%.4f' % rt, '%.4f' % (4 * sd1 + 0.0005), abs(rt - logged) <= 4 * sd1 + 0.0005, case))
tok('tokens A (committed loader, braces kept)', 7072, V[('A', 'keep')][0], 'scripts/t130_133.py:19')
tok('tokens B (committed loader, braces kept)', 17359, V[('B', 'keep')][0], 'scripts/t130_133.py:19')
tok('tokens Latin (first 40000 Bible words)', 28750, V['L'][0], 'scripts/t177_183.py:90')
tok('tokens A (logged-time loader, braces deleted)', 7072, V[('A', 'delete')][0], 'scripts/t130_133.py:19')
tok('tokens B (logged-time loader, braces deleted)', 17359, V[('B', 'delete')][0], 'scripts/t130_133.py:19')
rat('ratio A (committed loader)', 0.189, ('A', 'keep'), 'scripts/t177_183.py:97-98')
rat('ratio B (committed loader)', 0.259, ('B', 'keep'), 'scripts/t177_183.py:97-98')
rat('ratio Latin', 0.346, 'L', 'scripts/t177_183.py:97-98')
rat('ratio A (logged-time loader, braces deleted)', 0.189, ('A', 'delete'), 'scripts/t130_133.py:19')
rat('ratio B (logged-time loader, braces deleted)', 0.259, ('B', 'delete'), 'scripts/t130_133.py:19')
bar = V['L'][1] / 2
rows.append(('bar = Latin/2', 0.173, '%.4f' % bar, '0.0010', abs(bar - 0.173) <= 0.001, ''))
for k, nm in ((('A', 'keep'), 'A'), (('B', 'keep'), 'B')):
    rows.append(('call: %s above bar' % nm, 'True', str(V[k][1] > bar), '', V[k][1] > bar, ''))
rows.append(('A minus bar (printed .016)', 0.016, '%.4f' % (V[('A', 'keep')][1] - bar), '0.0013', abs(V[('A', 'keep')][1] - bar - 0.016) <= 0.0013, ''))
import csv
with open(R.OUT + '/checks.csv', 'w', newline='') as f:
    csv.writer(f, lineterminator='\n').writerows(rows)
print(open(R.OUT + '/checks.csv').read())
