"""T945 exploratory: L of six Bible stretches at the cells' sizes (tokenization is mine; T928 used 19 languages)."""
import sys, os, re, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t945_recount as R
d, out = sys.argv[1], sys.argv[2]
res = []
for lang in ('English', 'French', 'German', 'Italian', 'Latin', 'Spanish'):
    txt = open(f'{d}/{lang}.xml', encoding='utf-8').read()
    txt = re.sub(r'<[^>]*>', ' ', txt)
    words = re.findall(r"[^\W\d_]+", txt.lower())
    for N in (23002, 11194):
        for pos in (.05, .45, .85):
            s = int(pos * len(words)); w = words[s:s + N]
            seq, cnt, top, T = R.prepare(w); hist = collections.Counter(cnt); obs = R.distinct_side(seq, T, 'left')
            x = {}
            for nm, band in (('c', R.COMMON), ('r', R.RARE)):
                e = sum(float(R.exact_mean(cnt[top[r - 1]], hist, len(w))) for r in band)
                x[nm] = R.band_sum(obs, top, band) / e - 1
            res.append(dict(lang=lang, N=N, pos=pos, X_common=x['c'], X_rare=x['r'], L=x['c'] - x['r']))
            print(res[-1], flush=True)
json.dump(res, open(f'{out}/bible_exploratory.json', 'w'), indent=1)
