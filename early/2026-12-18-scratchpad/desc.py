import sys, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_common as C
for name in ("ZL", "IT2a"):
    P = C.paragraphs(C.path_of(sys.argv[1], name)); L = C.labels(C.path_of(sys.argv[1], name))
    c = collections.Counter(); np = collections.Counter(); pages = collections.defaultdict(set)
    for p in P:
        k = (p["sec"], p["lang"]); c[k] += sum(len(l) for l in p["lines"]); np[k] += 1; pages[k].add(p["page"])
    print(name, "paragraph tokens by (sec, lang):", sorted(((str(k), v, np[k], len(pages[k])) for k, v in c.items())))
    lc = collections.Counter((s, lg, t) for _, s, lg, t, _ in L)
    print(name, "label tokens by (sec, lang, type):", sorted((str(k), v) for k, v in lc.items()))
    pl = [w for _, s, lg, t, w in L if s == "P"]
    print(name, "pharma label tokens", len(pl), "types", len(set(pl)))
