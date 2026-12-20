"""T322: does the line-opening rule (avoid the first glyph that opens the line above) need the two openings stacked at the left margin?
Pairs: consecutive lines of one paragraph. Stacked: both lines are normal left-justified text (locus P0). Displaced: the lower line is P1
(text well away from the left margin, typically because of a drawing). Same-first-glyph O/E against the exact mean of the T357 null
(lower openings permuted within page and class, no self-matches). Reference: 5000 random subsets of the stacked pairs, the size of the
displaced set.
Usage: t322_stacked_margin.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

NSUB, SEED = 5000, 322


def lines(path):
    """(page, words, locus subtype, paragraph start, paragraph end) for paragraph text, as t328_gap_junction.lines."""
    out = []
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P(\w?)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws = [vx.glyphs(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if ws: out.append((m[1], ws, m[4], start, end))
    return out


def pairs(L):
    out = []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[0] != b[0] or b[3] or a[4]: continue
        out.append(((b[0], i % 2), a[1][0][0], b[1][0][0], a[2], b[2]))
    return out


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    P = pairs(lines(repo / src)); S = [p for p in P if p[3] == "0" and p[4] == "0"]; D = [p for p in P if p[4] == "1"]
    # a subset's expectation draws from its page-and-class pool over all pairs
    pool = collections.defaultdict(list)
    for p in P: pool[p[0]].append(p)

    def oe_in_pool(sub):
        o = sum(p[1] == p[2] for p in sub); e = 0.0
        for p in sub:
            g = pool[p[0]]; e += sum(q[2] == p[1] for q in g) / len(g)
        return o, e, o / max(e, 1e-9)

    od, ed, rd = oe_in_pool(D); os_, es, rs = oe_in_pool(S); subs = sorted(oe_in_pool(r.sample(S, len(D)))[2] for _ in range(NSUB))
    med, p95, p5 = statistics.median(subs), subs[int(.95 * NSUB)], subs[int(.05 * NSUB)]
    verdict = ("supported: the rule weakens where the lower line starts away from the margin" if rd >= p95 else
               "refuted: displaced lines keep the rule as strongly as stacked ones" if rd <= med else "undecided")
    md = [f"## T322: does the opening rule need stacked lines? ({src})\n",
          "Consecutive lines of one paragraph; same first glyph as the line above. Expected count: the mean of a null that permutes the lower "
          f"opening within (page, class) over all pairs, so no opening meets itself. Reference: {NSUB} random subsets of stacked pairs of the displaced size.\n",
          "| Pairs | n | Same first glyph | Expected | O/E |", "|---|---:|---:|---:|---:|",
          f"| Stacked (both lines P0) | {len(S)} | {os_} | {es:.1f} | {rs:.2f} |", f"| Displaced (lower line P1) | {len(D)} | {od} | {ed:.1f} | {rd:.2f} |",
          f"| All pairs | {len(P)} | {oe_in_pool(P)[0]} | {oe_in_pool(P)[1]:.1f} | {oe_in_pool(P)[2]:.2f} |",
          f"\nStacked subsets of {len(D)} pairs: O/E 5th pct {p5:.2f}, median {med:.2f}, 95th pct {p95:.2f}.\n",
          "- Rule, fixed before the run: supported if the displaced O/E is at or above the 95th percentile of the stacked subsets; refuted if at "
          "or below their median; else undecided.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
