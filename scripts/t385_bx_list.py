"""T385b exploratory: which pharma label types recur in herbal B and recipe paragraphs, and on which pages. Descriptive, no rule.
Usage: t385_bx_list.py REPO BIBLES WORK DL OUT.md"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402

if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); P = C.paragraphs(C.path_of(repo, "ZL")); L = C.labels(C.path_of(repo, "ZL"))
    pages = collections.defaultdict(lambda: collections.Counter()); cnt = collections.defaultdict(collections.Counter)
    for p in P:
        k = "S-B" if p["sec"] == "S" and p["lang"] == "B" else "H-B" if p["sec"] == "H" and p["lang"] == "B" else "P" if p["sec"] == "P" else "rest"
        for l in p["lines"]:
            for w in l:
                cnt[w][k] += 1
                if k == "H-B": pages[w][p["page"]] += 1
    lab = collections.defaultdict(set)
    for pg, sec, lg, t, w in L:
        if sec == "P" and t in ("Lc", "Lf"): lab[w].add(f"{pg} {t}")
    rows = sorted((w for w in lab if cnt[w]["rest"]), key=lambda w: (-cnt[w]["H-B"], -cnt[w]["S-B"], C.g(w)))
    md = ["# T385b exploratory: pharma label types found in herbal B (ZL)\n", "Eligible label types (>= 1 token in the rest), sorted by herbal-B count. "
          "Counts are paragraph tokens. A shared spelling does not show a shared referent.\n",
          "| Label | Labeled on | Rest | Pharma paragraphs | H-B | S-B | H-B pages |", "|---|---|---:|---:|---:|---:|---|"]
    md += [f"| `{C.g(w)}` | {', '.join(sorted(lab[w]))} | {cnt[w]['rest']} | {cnt[w]['P']} | {cnt[w]['H-B']} | {cnt[w]['S-B']} | "
           f"{', '.join(f'{pg} ({c})' for pg, c in pages[w].most_common(4))} |" for w in rows]
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md[:30]))
