import sys, time, random
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
t = time.time()
import t385_a_lists as A
print("import", time.time() - t, flush=True); t = time.time()
P = A.C.paragraphs(A.C.path_of(".", "ZL")); SB = A.sect(P, "S", "B")
print("load", time.time() - t, flush=True); t = time.time()
rows = A.a1(SB, random.Random(1), 5); print("a1x5", time.time() - t, flush=True); t = time.time()
lat = [w for w in (A.clean(x) for x in A.bible_u(A.Path(sys.argv[2]), "Latin")) if w]; print("latin", time.time() - t, len(lat), flush=True); t = time.time()
api = [w for p in A.apicius(A.Path(sys.argv[4])) for w in p]; print("api", time.time() - t, flush=True); t = time.time()
ts = A.itoks(SB); print(len(ts)); d = A.dependence(ts, random.Random(1), 5); print("dep x5", time.time() - t, d, flush=True)
