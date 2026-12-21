import sys, time, random
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_a_lists as A
P = A.C.paragraphs(A.C.path_of(".", "ZL")); SB = A.sect(P, "S", "B"); ts = A.itoks(SB)
t = time.time(); print(A.dependence(ts, random.Random(1), 200), time.time() - t)
# check: null with a single shuffle equals cond_mi of shuffled tokens
r1 = random.Random(9); import collections
