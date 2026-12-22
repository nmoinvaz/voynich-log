"""T519: one glyph key per quire? Gate: count quires of one hand and one section with enough text.
Plan and rule: results/t519/plan.md. Scores only if the gate passes; otherwise writes the count and stops.
Usage: t519_one_key_per_quire.py REPO BIBLES WORK DL OUT_DIR"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t459_hands import page_info  # noqa: E402

MINPAGES, MINHALF, MINSTRATUM, MINUNITS = 8, 99, 3, 4


def quires(path, text):
    info = page_info(path); fol = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m: fol[m[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2])).get("F")
    q = defaultdict(list)
    for pg, i in info.items(): q[i["quire"]].append(pg)
    rows = []
    for k, pgs in sorted(q.items()):
        hs = {info[p]["hand"] for p in pgs}; ss = {info[p]["section"] for p in pgs}
        txt = [p for p in pgs if text.get(p)]
        leaves = sorted({fol[p] for p in txt}); h = len(leaves) // 2
        half = lambda ls: sum(len(text[p]) for p in txt if fol[p] in ls)
        tok = (half(leaves[:h]), half(leaves[len(leaves) - h:])) if h else (0, 0)
        why = []
        if len(hs) != 1 or None in hs or "@" in hs: why.append("hands " + "/".join(sorted(map(str, hs))))
        if len(ss) != 1 or None in ss: why.append("sections " + "/".join(sorted(map(str, ss))))
        if len(txt) < MINPAGES: why.append(f"text pages {len(txt)}<{MINPAGES}")
        if min(tok) < MINHALF: why.append(f"half tokens {min(tok)}<{MINHALF}")
        rows.append({"quire": k, "pages": len(pgs), "text_pages": len(txt), "leaves": len(leaves), "hands": sorted(map(str, hs)),
                     "sections": sorted(map(str, ss)), "half_tokens": tok, "eligible": not why, "why": "; ".join(why),
                     "stratum": f"{next(iter(ss))}/{next(iter(hs))}" if len(hs) == len(ss) == 1 else None})
    return rows


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); outd.mkdir(parents=True, exist_ok=True)
    vx.setup(repo, Path(sys.argv[4]))
    text = defaultdict(list)
    for _, pg, words, *_ in zl_lines(repo): text[pg] += [tuple(w) for w in words]
    rows = quires(repo / "voynich_20261028/data/ZL3b-n.txt", text)
    el = [r for r in rows if r["eligible"]]; st = defaultdict(list)
    for r in el: st[r["stratum"]].append(r["quire"])
    units = sum(len(v) for v in st.values() if len(v) >= MINSTRATUM)
    verdict = "testable" if units >= MINUNITS else "untestable"
    md = ["## T519 count", "", "| Quire | Pages | Text pages | Leaves | Hands | Sections | Half tokens | Eligible | Why not |", "|---|---:|---:|---:|---|---|---|---|---|"]
    md += [f"| {r['quire']} | {r['pages']} | {r['text_pages']} | {r['leaves']} | {','.join(r['hands'])} | {','.join(r['sections'])} | {r['half_tokens'][0]}/{r['half_tokens'][1]} | {'yes' if r['eligible'] else 'no'} | {r['why']} |" for r in rows]
    md += ["", f"Eligible quires: {len(el)}. Strata: " + "; ".join(f"{k}: {','.join(v)}" for k, v in st.items()) + ".",
           f"Strata units (quires in strata of >= {MINSTRATUM}): {units}. Gate >= {MINUNITS}: **{verdict}**."]
    (outd / "count.md").write_text("\n".join(md) + "\n"); json.dump({"rows": rows, "units": units, "verdict": verdict}, open(outd / "count.json", "w"))
    print("\n".join(md))
