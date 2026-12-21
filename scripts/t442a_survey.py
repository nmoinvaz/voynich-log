"""T442a: coverage and independence of the candidate third transcriptions, before any test is replicated.

For each IVTFF file: pages, loci, paragraph (P) loci and their tokens, by Currier language ($L in the page header);
markup counts (drawing gaps <->/<~>, paragraph marks, uncertain spaces, unreadable '?', high-ascii codes).
Against ZL and IT2a, on the P loci both files have (same page and number): share with the same locus type, the same
token count, the same paragraph marks, and (where the file has gaps) gaps on the same lines. For files in EVA, word
agreement: on common P loci with the same token count, share of identical tokens (case folded). Agreement for the
native alphabets needs their EVA tables and is in t442b.
Usage: t442a_survey.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t442_ivtff as V  # noqa: E402

FILES = ["ZL3b-n.txt", "IT2a-n.txt", "VT0e-n.txt", "RF1b-e.txt", "RF1b-er.txt", "GC2a-n.txt", "FG2a-n.txt", "CD2a-n.txt"]
EVA = {"ZL3b-n.txt", "IT2a-n.txt", "VT0e-n.txt", "RF1b-e.txt", "RF1b-er.txt"}


def ploci(loci): return {(l["page"], l["num"]): l for l in loci if l["ltype"].startswith("P")}


def coverage(meta, loci):
    P = [l for l in loci if l["ltype"].startswith("P")]
    pages = {l["page"] for l in loci}; ppages = {l["page"] for l in P}
    lang = lambda pg: meta.get(pg, {}).get("L", "?")
    ntok = collections.Counter(); npg = collections.Counter()
    for l in P: ntok[lang(l["page"])] += len(l["toks"])
    for pg in ppages: npg[lang(pg)] += 1
    units = [u for l in P for t in l["toks"] for u in t]
    return dict(pages=len(pages), loci=len(loci), P=len(P), ptok=sum(len(l["toks"]) for l in P), ppages=len(ppages),
                A=(npg["A"], ntok["A"]), B=(npg["B"], ntok["B"]), other=(npg["?"], ntok["?"]),
                gaps=sum(s == "-" for l in P for s in l["seps"]), pst=sum(l["pstart"] for l in P), pend=sum(l["pend"] for l in P),
                comma=sum(s == "," for l in P for s in l["seps"]), q=units.count("?"), hi=sum(u.startswith("@") for u in units),
                gaplines=sum("-" in l["seps"] for l in P))


def against(ref, other, eva):
    common = sorted(set(ref) & set(other)); r = dict(ref_P=len(ref), common=len(common))
    r["type"] = sum(ref[k]["ltype"] == other[k]["ltype"] for k in common) / max(len(common), 1)
    same = [k for k in common if len(ref[k]["toks"]) == len(other[k]["toks"])]; r["ntok"] = len(same) / max(len(common), 1)
    for f in ("pstart", "pend"):
        a = {k for k in common if ref[k][f]}; b = {k for k in common if other[k][f]}
        r[f] = (len(a & b), len(a), len(b))
    a = {k for k in common if "-" in ref[k]["seps"]}; b = {k for k in common if "-" in other[k]["seps"]}; r["gapl"] = (len(a & b), len(a), len(b))
    if eva:
        n = m = 0
        for k in same:
            for x, y in zip(ref[k]["toks"], other[k]["toks"]):
                n += 1; m += "".join(x).lower() == "".join(y).lower()
        r["word"] = m / max(n, 1); r["wordn"] = n
    return r


if __name__ == "__main__":
    repo, dl, outd = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]); outd.mkdir(parents=True, exist_ok=True)
    data = {f: V.read(dl / "ivtff" / f) for f in FILES}; P = {f: ploci(data[f][1]) for f in FILES}
    md = ["## T442a: coverage and independence of candidate transcriptions\n",
          "Counts over paragraph loci (P types) unless stated. A / B: pages and tokens by the page header's Currier language. "
          "Tokens are split at '.', ',' and drawing gaps, in each file's own alphabet.\n",
          "| File | Pages | Loci | P loci | P pages | P tokens | A pages / tokens | B pages / tokens | No $L | Gap marks (lines) | Para starts / ends | Uncertain spaces | '?' units | High-ascii units |",
          "|---|---:|---:|---:|---:|---:|---|---|---|---|---|---:|---:|---:|"]
    for f in FILES:
        c = coverage(*data[f])
        md.append(f"| {f} | {c['pages']} | {c['loci']:,} | {c['P']:,} | {c['ppages']} | {c['ptok']:,} | {c['A'][0]} / {c['A'][1]:,} | "
                  f"{c['B'][0]} / {c['B'][1]:,} | {c['other'][0]} / {c['other'][1]:,} | {c['gaps']} ({c['gaplines']}) | {c['pst']} / {c['pend']} | "
                  f"{c['comma']:,} | {c['q']:,} | {c['hi']:,} |")
    for ref in ("ZL3b-n.txt", "IT2a-n.txt"):
        md += [f"\n### Against {ref[:4]} (P loci in common)\n",
               "| File | Common P loci | Same locus type | Same token count | Para starts both / ref / file | Para ends both / ref / file | Gap lines both / ref / file | Word identity (same-count lines) |",
               "|---|---:|---:|---:|---|---|---|---|"]
        for f in FILES:
            if f == ref: continue
            r = against(P[ref], P[f], f in EVA)
            w = f"{r['word']:.3f} ({r['wordn']:,} tokens)" if "word" in r else "needs EVA table (t442b)"
            md.append(f"| {f} | {r['common']:,} of {r['ref_P']:,} | {r['type']:.3f} | {r['ntok']:.3f} | {r['pstart'][0]} / {r['pstart'][1]} / {r['pstart'][2]} | "
                      f"{r['pend'][0]} / {r['pend'][1]} / {r['pend'][2]} | {r['gapl'][0]} / {r['gapl'][1]} / {r['gapl'][2]} | {w} |")
    meta = {f: data[f][0] for f in FILES}; pg = sorted(set(meta["ZL3b-n.txt"]) & set(meta["GC2a-n.txt"]))
    diff = {f: sum(meta[f].get(p, {}).get("L") != meta["ZL3b-n.txt"].get(p, {}).get("L") for p in meta[f] if p in meta["ZL3b-n.txt"]) for f in FILES}
    md.append("\nPage headers whose $L differs from ZL's: " + ", ".join(f"{f[:4]} {diff[f]}" for f in FILES if f != "ZL3b-n.txt") + ".\n")
    (outd / "t442a_survey.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
