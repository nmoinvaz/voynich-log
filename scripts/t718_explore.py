"""T718 pooled timing and shape check (pooled text only, no per-hand value)."""
import sys, time
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import t718_common as C
P = C.P
P.setup(sys.argv[1], sys.argv[2], sys.argv[4])
B = C.load(sys.argv[1], "ZL3b")
for lang in "AB":
    S, PP = C.pooled(B, lang)
    ids = B["ids"][lang]
    tab1, tab3 = C.core_table(S), C.first_table(PP)
    print(lang, "ctx", len(tab1[0]), "first ctx", len(tab3[0]), flush=True)
    for seed in range(3):
        t = time.time(); bs = C.base_S(S, ids, seed); v1 = C.value1(bs); t1 = time.time() - t
        t = time.time(); bp = C.base_P(PP, seed); v3 = C.value3(bp); t3 = time.time() - t
        print(lang, "base", seed, {k: round(v, 3) for k, v in v1.items()}, round(t1, 1), {k: round(v, 2) for k, v in v3.items()}, round(t3, 1), flush=True)
    for q in (.03, .06, .1, .2):
        t = time.time(); v1 = C.value1(C.plant_S(bs, tab1, q, 5)); t1 = time.time() - t
        t = time.time(); v3 = C.value3(C.plant_P(bp, tab3, q, 5)); t3 = time.time() - t
        print(lang, "plant q", q, {k: round(v, 3) for k, v in v1.items()}, round(t1, 1), {k: round(v, 2) for k, v in v3.items()}, round(t3, 1), flush=True)
