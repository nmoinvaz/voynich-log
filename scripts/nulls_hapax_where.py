"""E3 (exploratory): B hapax signature by section, and the hapax tokens with the strongest bridge.
Usage: nulls_hapax_where.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_class as NC  # noqa: E402
import nulls_hapax_explore as E  # noqa: E402

T = NS.T

if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo)
    P = T.build(T.zl_lines(repo), "B", hdr); cl, _, _ = NC.classes(P); hap = cl["C3 hapax"]; L = E.token_sides(P); sec = {p["page"]: hdr.get(p["page"], {}).get("I", "?") for p in P}
    md = ["## E3 (exploratory): B hapax signature by section\n", "| Section ($I) | Pages | Mid-line tokens | Hapax tokens | Left unlinked | Bridge linked | Right unlinked |", "|---|---:|---:|---:|---:|---:|---:|"]
    for s in sorted(set(sec.values())):
        Ls = [t for t in L if sec[t[1]] == s]; r = random.Random(81)
        if sum(hap(w) for w, _, _ in Ls) < 50: continue
        c = [E.shift(Ls, hap, lambda w, pg: (w[0], w[-1]), k, r) for k in range(3)]
        md.append(f"| {s} | {sum(1 for v in sec.values() if v == s)} | {len(Ls)} | {c[0][2]} | " + " | ".join(f"{z:.1f} ({m:+.3f})" for z, m, _ in c) + " |")
    ctx = []
    for p in P:
        for li, l in enumerate(p["lines"]):
            for k in range(1, len(l) - 1):
                if hap(l[k]): ctx.append((p["page"], li + 1, k, l[k - 1], l[k], l[k + 1]))
    s = [v for w, _, v in L if hap(w)]
    rows = sorted(zip(s, ctx), key=lambda x: -(x[0][1] + x[0][0] + x[0][2]))[:40]
    md += ["\n### 40 B hapax tokens with the largest summed score (left + bridge + right, nats)\n", "| Page | Line (in paragraph) | Previous | Hapax | Next | Left | Bridge | Right |", "|---|---:|---|---|---|---:|---:|---:|"]
    j = lambda w: "".join(w)
    md += [f"| {c[0]} | {c[1]} | {j(c[3])} | **{j(c[4])}** | {j(c[5])} | {v[0]:+.2f} | {v[1]:+.2f} | {v[2]:+.2f} |" for v, c in rows]
    allp = collections.Counter(sec[pg] for pg, *_ in ctx); top = collections.Counter(sec[c[0]] for _, c in rows)
    md.append(f"\nSections of all mid-line hapaxes: {dict(allp)}; of the top 40: {dict(top)}")
    Path(sys.argv[5]).write_text("\n".join(md) + "\n")
