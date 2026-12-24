"""Power forecast (coordinator, 2026-12-24) for T1789: merge gain and share of types removed for 2 and 3 planted edge spellings per word in a Bible language. Usage: python3 -B scripts/t1776_explore_plant_band.py <repo> <language>"""
import sys, random
sys.argv_repo = sys.argv[1]
src = open(sys.argv[1] + '/scripts/t1776_explore_plant_german.py').read().split('rng = random.Random(1788)')[0]
ns = {}; exec(compile(src.replace("lang = [n for n in L.names() if n.startswith('German')][0]", "lang = sys.argv[2]"), 'm', 'exec'), ns)
cut, link, plant, samples, words = ns['cut'], ns['link'], ns['plant'], ns['samples'], ns['words']
rng = random.Random(1789)
print('| run | n | G | types removed |\n|---|---:|---:|---:|')
for n in (2, 3):
    for i, s in enumerate(samples(words)):
        p = plant(s, n, rng); m = [[cut(w, 9, 9) for w in l] for l in p]
        t0 = len({w for l in p for w in l}); t1 = len({w for l in m for w in l})
        print(f"| {i} | {n} | {link(m, rng) / link(p, rng):.3f} | {1 - t1 / t0:.1%} |")
