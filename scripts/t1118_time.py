"""Times one small T718 step and prints only seconds, never a value.
Run from voynich-research. Args: . BIBLES SCRIPTS DL"""
import sys, time
ARGS = sys.argv[:]
sys.path.insert(0, ARGS[3])
import t718_common as C  # noqa: E402
C.P.setup(ARGS[1], ARGS[2], ARGS[4])
t = time.time(); B = C.load(ARGS[1], "ZL3b"); print(f"load {time.time() - t:.1f}s")
S, PP = C.hand_cut(B, "3", "B")
ids = [p for p in B["ids"]["B"] if p in C.H.pages_of(B, "3", "B")]
t = time.time(); C.value3(C.base_P(PP, 718000)); print(f"one item 3 value, hand 3 B {time.time() - t:.1f}s")
t = time.time(); C.value1(C.base_S(S, ids, 718000)); print(f"one item 1 value, hand 3 B {time.time() - t:.1f}s")
for lang in "AB":
    S, PP = C.pooled(B, lang)
    t = time.time(); C.value3(C.base_P(PP, 718000)); print(f"one item 3 value, pooled {lang} {time.time() - t:.1f}s")
    t = time.time(); C.value1(C.base_S(S, B["ids"][lang], 718000)); print(f"one item 1 value, pooled {lang} {time.time() - t:.1f}s")
