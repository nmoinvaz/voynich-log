import sys
sys.path.insert(0,'/Users/nathan/Source/voynich-log-t386/scripts')
from t386_common import load
L, sec = load(sys.argv[1], 'ZL3b-n.txt')
for l in L:
    ws=l[2]
    for k in range(len(ws)-3):
        if ws[k]==ws[k+2] and ws[k+1]==ws[k+3] and ws[k]!=ws[k+1]: print(l[1], l[0], ' '.join(''.join(w) for w in ws[k:k+4]))
for a,b in zip(L,L[1:]):
    if a[1]==b[1] and not b[4] and not a[5] and len(a[2])>=2 and len(b[2])>=2 and a[2][-2:]==b[2][:2]: print('break', a[1], ' '.join(''.join(w) for w in a[2][-2:]))
