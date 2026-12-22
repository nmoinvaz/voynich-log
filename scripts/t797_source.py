"""T797: where did the IT2a arm of T721, T724, T772 and T778 take its gaps from? Plan: results/t797/README.md.

Usage: t797_source.py REPO BIBLES SCRIPTS DL OUTDIR
Reads no score. Compares the producers' IT2a first gap per line with T793's literal alignment and with ZL3b's pairs,
and sets the pair counts against the logged gate files. Writes OUTDIR/source.json.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO, SCRIPTS, DL, OUT = Path(sys.argv[1]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
sys.path.insert(0, str(SCRIPTS))
import t343_stem_columns as P3  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

LOGGED = {"T721": "pairs", "T724": "pairs", "T772": "units", "T778": "units"}


def loci(path):
    """Locus of each line lines() returns, in order, under the same conditions as lines()."""
    out, lang = [], {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        if any(re.fullmatch(r"[a-z]+", x) for x in t.split(".")) and lang.get(m[1]):
            out.append(f"{m[1]}.{m[2]}")
    return out


def first_gaps(L, names):
    return {n: next((k for k, g in enumerate(r[3]) if g), None) for n, r in zip(names, L)}


def pair_keys(L):
    post, _, _ = P3.pairs(L)
    keys = {}
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]:
            continue
        ga = next((k for k, g in enumerate(a[3]) if g), None)
        gb = next((k for k, g in enumerate(b[3]) if g), None)
        if ga is not None and gb is not None:
            keys[i] = (ga, gb, a[2][ga], b[2][gb])
    assert len(keys) == len(post)
    return keys


def main():
    path = DL / "ivtff" / "IT2a-n.txt"
    L, zl = lines(path), lines(DL / "ivtff" / "ZL3b-n.txt")
    assert len(L) == len(zl)
    names = loci(path)
    assert len(names) == len(L)
    mine = first_gaps(L, names)
    al = defaultdict(list)
    for r in csv.DictReader(open(REPO / "results/t793/alignment.csv")):
        if r["edition"] == "IT2a-n" and r["scope"] == "literal" and r["status"] != "lost" and r["word"] and int(r["word"]) >= 1:
            al[r["locus"]].append(int(r["word"]))
    t793 = {k: min(v) for k, v in al.items()}
    para = [k for k in mine]
    same = [k for k in para if mine[k] == t793.get(k)]
    off = [k for k in para if mine[k] != t793.get(k) and mine[k] is not None and k in t793]
    only_mine = [k for k in para if mine[k] is not None and k not in t793]
    only_al = [k for k in para if mine[k] is None and k in t793]
    outside = [k for k in t793 if k not in mine]
    z, i = pair_keys(zl), pair_keys(L)
    common = set(z) & set(i)
    res = dict(
        lines=len(L), first_gap_lines=sum(v is not None for v in mine.values()), alignment_lines=len(t793),
        agree=len(same), differ_by_count=len(off), loader_only=len(only_mine), alignment_only=len(only_al), alignment_outside_paragraphs=len(outside),
        differ_by_count_loci=sorted(off),
        pairs=dict(ZL3b=len(z), IT2a=len(i), common=len(common), ZL_only=len(set(z) - set(i)), IT2a_only=len(set(i) - set(z)),
                   same_indexes=sum(z[k][:2] == i[k][:2] for k in common), same_words=sum(z[k][2:] == i[k][2:] for k in common)),
        logged={})
    for t in LOGGED:
        res["logged"][t] = {r: json.loads((REPO / f"results/{t.lower()}/gate_{r}.json").read_text())[LOGGED[t]] for r in ("ZL3b", "IT2a")}
    assert res["logged"]["T721"] == dict(ZL3b=len(z), IT2a=len(i)) == res["logged"]["T724"]
    (OUT / "source.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "differ_by_count_loci"}, indent=1))


main()
