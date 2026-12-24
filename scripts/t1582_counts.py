from t1582_load import hands, layout_words
for reading in ('ZL3b', 'IT2a'):
    for brace in ('delete', 'keep'):
        H = hands(reading, brace)
        for g, ls in H.items():
            ws = [w for l in ls for w in l['words']]
            print(reading, brace, g, len(ls), len(ws), sum(len(w) >= 2 for w in ws),
                  len({l['page'] for l in ls}), {k: len(layout_words(ls, k)) for k in 'AB'})
