"""Merge the blind and final comparison tables into checks.csv. usage: t1682_checks.py BLIND.csv FINAL.csv OUT.csv"""
import csv, sys
blind, final, out = sys.argv[1:4]
LOC = {('turn pairs', 'ZL3b'): 'results/t1667/README.md:32', ('turn pairs', 'IT2a'): 'results/t1667/README.md:32'}
with open(out, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['stage', 'row', 'transcription', 'deciding', 'target', 'mine', 'tolerance', 'result', 'location'])
    for stage, path in (('blind', blind), ('final', final)):
        for r in list(csv.reader(open(path)))[1:]:
            loc = LOC.get((r[0], r[1]), 'results/t1667/README.md') if r[6] != 'pass' else ''
            w.writerow([stage] + r + [loc])
