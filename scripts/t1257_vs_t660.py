"""Line-by-line check of a T1257 run against the reader T660 imports, after the counts are committed.

Usage: t1257_vs_t660.py DL WT RUN RESEARCH   (needs the reviewed scripts' numpy)
"""
import csv, sys, tempfile
from pathlib import Path

dl, wt, run, research = (Path(a) for a in sys.argv[1:5])
# the reviewed modules read REPO BIBLES SCRIPTS DL from argv on import
sys.argv = [sys.argv[0], str(research), str(dl / 'bible'), str(wt / 'scripts'), str(dl)]
sys.path.insert(0, str(wt / 'scripts'))
import t442_ivtff as iv
import t442_load as mapping
import vx
from nulls_hapax_confirm import lines_from
from t325_oddity_screen import build
from t385_common import headers

GALLOWS = {'k', 't', 'p', 'f', 'ckh', 'cth', 'cph', 'cfh'}
with open(run / 'lines.csv', encoding='utf-8') as fh:
    mine = list(csv.DictReader(fh))
with tempfile.TemporaryDirectory() as tmp:
    gc = Path(tmp) / 'GC-eva.txt'
    iv.render(dl / 'ivtff/GC2a-n.txt', mapping.tables()['GC'], gc)
    for reading, path in (('ZL3b', dl / 'ivtff/ZL3b-n.txt'), ('IT2a', dl / 'ivtff/IT2a-n.txt'), ('GC2a', gc)):
        rows, hdr = lines_from(path), headers(path)
        for sec in 'AB':
            theirs = []
            for para in build(rows, sec, hdr):
                for j, words in enumerate(para['lines']):
                    theirs.append((para['page'], j == 0, ''.join(words[0]), words[0][0] in GALLOWS))
            ours = [(r['page'], r['role'] in ('only', 'first'), r['word'], r['gallows'] == '1')
                    for r in mine if r['reading'] == reading and r['section'] == sec]
            differ = sum(a != b for a, b in zip(theirs, ours)) + abs(len(theirs) - len(ours))
            print(f'{reading} {sec}: lines {len(ours)} mine, {len(theirs)} reviewed, differing {differ}')
