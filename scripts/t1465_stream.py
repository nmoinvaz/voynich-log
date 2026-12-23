"""T1465 third pass: the second pass's own code, with the reviewed scripts' seeds and call order (read from them), to see
whether the logged control rows and intervals reproduce draw for draw.  usage: t1465_stream.py <ivtff dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "t1465_code.py")).read().split("# ---------- main")[0]
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "keep"]
exec(compile(src, "t1465_code_head", "exec"))
LOG.close()
LOG = open(os.path.join(OUT, "run_stream.log"), "w")


def shuffled_stream(G, rr):
    st = collections.OrderedDict()
    for i, g in enumerate(G):
        st.setdefault((g["page"], g["L"], g["R"], g["len"]), []).append(i)
    out = [dict(g) for g in G]
    for idx in st.values():
        u = [G[i]["u"] for i in idx]
        rr.shuffle(u)
        for i, x in zip(idx, u):
            out[i]["u"] = x
    return out


def burn(r, G, nboot):
    n = len({g["page"] for g in G})
    for _ in range(nboot):
        for _ in range(n):
            r.choice(range(n))


def run_family(seed, strata, kinds, ZLg, ITg, label):
    r = random.Random(seed)
    cnt = collections.Counter()
    rows = {}
    for name, G in (("ZL", ZLg), ("IT2a", ITg)):
        for kind in kinds:
            for k in range(10):
                rr = random.Random(seed + 100 * k + len(kind))
                X = shuffled_stream(G, rr)
                if kind != "negative":
                    X = plant(X, "hi" if kind == "squeeze plant" else "pos", rr)
                if name == "IT2a":
                    burn(r, G, 500)
                    continue
                s = stats(X, strata, 500, r)
                cnt[kind] += reading(s) == "supported"
                if k < 2:
                    rs, _ = rates(X)
                    say("%s %s %s run %d: rates %.3f / %.3f / %.3f OR k1 %.2f (%.2f to %.2f) OR k2 %.2f (%.2f to %.2f) hi/lo %.2f / %.2f ratio %.2f (%.2f to %.2f) %s" % (
                        label, name, kind, k + 1, rs["mid"], rs["k2"], rs["k1"], s["k1"][0], s["k1"][1], s["k1"][2], s["k2"][0], s["k2"][1], s["k2"][2],
                        s["k1hi"][0], s["k1lo"][0], s["ratio"][0], s["ratio"][1], s["ratio"][2], reading(s)))
                if strata == "ctx":
                    say("%s %s %s run %d: OR k1 %.2f (%.2f to %.2f) hi/lo ratio %.2f (%.2f to %.2f) %s" % (
                        label, name, kind, k + 1, s["k1"][0], s["k1"][1], s["k1"][2], s["ratio"][0], s["ratio"][1], s["ratio"][2], reading(s))) if k >= 2 else None
    say("%s supported out of 10 (ZL): %s" % (label, dict(cnt)))
    return r, cnt


L_, ZLg, _ = prep("ZL3b-n.txt")
L2, ITg, _ = prep("IT2a-n.txt")
say("# stream-matched with seeds 4184 (T418d) and 41842 (T418d2) read from the scripts")
# T418d: negative control only (it stopped there), pages pooled; ZL negative runs first on its stream
r = random.Random(4184)
dn = collections.Counter(); ors = []
for k in range(10):
    rr = random.Random(4184 + 100 * k + len("negative"))
    X = shuffled_stream(ZLg, rr)
    s = stats(X, "ctx", 500, r)
    ors.append(s["k1"][0]); dn["neg"] += reading(s) == "supported"
    say("T418d ZL negative run %d: OR k1 %.2f (%.2f to %.2f) k2 %.2f hi/lo %.2f ratio %.2f (%.2f to %.2f) %s" % (
        k + 1, s["k1"][0], s["k1"][1], s["k1"][2], s["k2"][0], s["ratio"][0], s["ratio"][0], s["ratio"][1], s["ratio"][2], reading(s)))
say("T418d negative: OR k1 range %.2f to %.2f; supported %d of 10" % (min(ors), max(ors), dn["neg"]))
# T418d2: full order ZL negative, squeeze, position; IT2a burned; then Voynich rows
kinds = ("negative", "squeeze plant", "position-only plant")
r, cnt = run_family(41842, "page", kinds, ZLg, ITg, "T418d2")
say("\nVoynich rows on the continued stream (1000 draws)")
for lab, lgs in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",))):
    G = [g for g in ZLg if g["lang"] in lgs]
    s = stats(G, "page", 1000, r)
    say("Voynich ZL %s: gaps %d OR k1 %.2f (%.2f to %.2f) OR k2 %.2f (%.2f to %.2f) hi/lo %.2f / %.2f ratio %.2f (%.2f to %.2f)" % (
        lab, len(G), s["k1"][0], s["k1"][1], s["k1"][2], s["k2"][0], s["k2"][1], s["k2"][2], s["k1hi"][0], s["k1lo"][0], s["ratio"][0], s["ratio"][1], s["ratio"][2]))
LOG.close()
