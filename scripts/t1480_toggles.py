"""Effect of each unstated step: flip one convention at a time from the reviewed reading.
Usage: t1480_toggles.py DL OUTDIR"""
import json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1480_recount as rc  # noqa: E402

FLIPS = ['braces=delete', 'gap=join', 'tilde=split', 'at_start=no', 'para=strict', 'empty=keep', 'unit=char',
         'cap=99', 'denom=shared', 'pour=eligible', 'clean=plain', 'pool=random']


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rc.low_priority()
    res = {flip: rc.run(dl, rc.parse_options([flip, 'draws=0'])) for flip in ['braces=keep'] + FLIPS}
    res['null pools: last=any, first=nonlast'] = rc.run(dl, rc.parse_options(['cand_last=any', 'cand_first=nonlast']))
    o = rc.parse_options(['draws=0'])
    latin = rc.latin_words(os.path.join(dl, 'bible', 'Latin.xml'), o)
    paras = rc.texts(dl, o)['latin']
    spread = {}
    for seed in [405] + list(range(20)):
        planted = rc.planted(paras, latin, dict(o, plant_seed=seed))
        spread[seed] = rc.run_test(planted, 'last', o, random.Random(0))['observed']
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'toggles.json'), 'w', newline='\n') as f:
        json.dump(dict(flips=res, plant_seeds=spread), f, indent=1, sort_keys=True)
    observed_base = res.pop('braces=keep')
    for flip, r in res.items():
        base = observed_base
        if flip.startswith('null pools'):
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 't1480', 'own', 'recount.json'), encoding='utf-8') as f:
                base = json.load(f)['results']
        diff = []
        for name, x in r.items():
            if x['paragraphs'] != base[name]['paragraphs']:
                diff.append(f"{name} n {base[name]['paragraphs']}->{x['paragraphs']}")
            for w in ('last', 'first'):
                for key, fmt in (('observed', '.4f'), ('null', '.4f'), ('p', '.3f')):
                    if key in x[w] and key in base[name][w] and format(x[w][key], fmt) != format(base[name][w][key], fmt):
                        diff.append(f"{name} {w} {key} {base[name][w][key]:{fmt}}->{x[w][key]:{fmt}}")
        print(flip, '|', len(diff), '|', '; '.join(diff))
    others = [v for k, v in spread.items() if k != 405]
    print(f'planted last JS: seed 405 {spread[405]:.4f}; seeds 0-19 {min(others):.4f} to {max(others):.4f}')


if __name__ == '__main__':
    main()
