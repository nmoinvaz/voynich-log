"""T907: which unstated parse steps move S, L, D?  Usage: t907_sens.py DL_IVTFF OUT_CSV
Exact quantities only (n, m, S, L, E, D); no Monte Carlo."""
import sys, csv, importlib.util, os
spec = importlib.util.spec_from_file_location("rc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "t907_recount.py"))
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)
dl, out = sys.argv[1], sys.argv[2]


def key_bench_all(word, drop_gallows=True, n=2):
    return rc.key_of(word, drop_gallows, n, bench_all=True)


variants = [
    ("adopted (T889 convention)", dict()),
    ("bench->ch at every unit, not only the leading one", dict(keyfn=key_bench_all)),
    ("apostrophe dropped", dict(apos="drop")),
    ("braces removed with contents", dict(brace="drop")),
    ("comma does not split words", dict(comma_split=False)),
    ("leading gallows not dropped", dict(drop_gallows=False)),
    ("key = first 1 unit", dict(n=1)),
    ("key = first 3 units", dict(n=3)),
    ("[a:b] left as written", dict(alt="raw")),
]
rows = []
for name, kw in variants:
    for reading, f in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        paras = rc.paragraphs(rc.read(os.path.join(dl, f)), **{k: v for k, v in kw.items() if k in ("brace", "apos", "alt")})
        kf = kw.get("keyfn", rc.key_of)
        cs = kw.get("comma_split", True); dg = kw.get("drop_gallows", True); n = kw.get("n", 2)
        heads = [kf(rc.first_word(p["lines"][0], cs), dg, n) for p in paras]
        l2 = [kf(rc.first_word(p["lines"][1], cs), dg, n) for p in paras if len(p["lines"]) > 1]
        s = rc.summary(heads, l2)
        rows.append(dict(variant=name, reading=reading, n=s["n"], m=s["m"], S=s["S"], E_S=round(s["ES"], 3), L=s["L"], E_L=round(s["EL"], 3), D=round(s["D"], 3)))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
