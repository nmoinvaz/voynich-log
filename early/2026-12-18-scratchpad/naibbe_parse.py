import collections, csv, sys
R = sys.argv[1] + "/voynich_20261028/controls/"
T = collections.defaultdict(lambda: collections.defaultdict(set))
for r in csv.DictReader(open(R + "references/naibbe_tables.csv", encoding="utf-8-sig")):
    role, tab, let = r["code"].split("_"); T[role[0].upper()][r["glyphs"]].add(let)
for k in "UPS": print(k, len(T[k]), "strings;", sum(len(v) > 1 for v in T[k].values()), "shared by 2+ letters")
plain = "".join(open(R + "generated/normalized_plaintext.txt").read().split())
words = [w for l in open(R + "generated/naibbe_ciphertext.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
i = fail = amb = 0; nparse = collections.Counter()
for w in words[:23000]:
    c = []
    if w in T["U"]: c += [(("U", w),)]
    c += [(("P", w[:k]), ("S", w[k:])) for k in range(1, len(w)) if w[:k] in T["P"] and w[k:] in T["S"]]
    ok = [p for p in c if all(plain[i + j] in T[r][s] for j, (r, s) in enumerate(p)) and i + len(p) <= len(plain)]
    nparse[len(c)] += 1; amb += len(ok) > 1
    if not ok: fail += 1; print("fail at", w, i, plain[i:i+4], c[:3]); break
    i += len(ok[0])
print("words", len(words), "first 23000 parsed to letter", i, "of", len(plain), "; ambiguous kept", amb, "; parses per word", dict(nparse))
