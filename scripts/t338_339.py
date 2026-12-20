"""T338-T339: B hapax insertion candidates (T337 E1 score: left unlinked + bridge linked + right unlinked, in nats).
T338: do lines holding high-scoring hapaxes run longer than the other middle lines of their paragraph?
T339: do high-scoring hapaxes sit at transcription trouble: an uncertain space (ZL ','), an alternate reading ([a:b]) or a drawing gap (<->)?
High = top 20% of mid-line hapax tokens by score, low = bottom 50%. Labels are permuted within page.
Usage: t338_339.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_class as NC  # noqa: E402
import nulls_hapax_explore as E  # noqa: E402
import nulls_screen as NS  # noqa: E402
import vx  # noqa: E402

T = NS.T
NPERM, SEED = 5000, 338


def flagged_rows(repo):
    """As t130_133.zl_lines, plus per word (uncertain space next to it, alternate reading inside, drawing gap next to it)."""
    lang, out = {}, []
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", lambda a: a[1] + ("\x01" if a[2] else ""), m[4]).replace("<->", ".\x02.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        parts = [x for x in re.split(r"([.,])", t) if x != ""]; ws, fl = [], []
        for i, x in enumerate(parts):
            if x in ".,\x02": continue
            core = x.replace("\x01", "")
            if not re.fullmatch(r"[a-z]+", core): continue
            near = lambda d: next((parts[j] for j in range(i + d, len(parts) if d > 0 else -1, d) if parts[j] not in "."), None)
            unc = (i > 0 and parts[i - 1] == ",") or (i + 1 < len(parts) and parts[i + 1] == ",")
            ws.append(vx.glyphs(core)); fl.append((unc, "\x01" in x, near(-1) == "\x02" or near(1) == "\x02"))
        if ws: out.append((lang.get(m[1]), m[1], ws, start, end, fl))
    return out


def scored(P):
    """Mid-line tokens in token_sides order with (score, para, line, k)."""
    cl, _, _ = NC.classes(P); hap = cl["C3 hapax"]; L = E.token_sides(P); out, i = [], 0
    for pi, p in enumerate(P):
        for li, l in enumerate(p["lines"]):
            for k in range(1, len(l) - 1):
                w, pg, v = L[i]; i += 1
                if hap(w): out.append((sum(v), pi, li, k, pg))
    s = sorted(x[0] for x in out); hi, lo = s[int(.8 * len(s))], s[len(s) // 2]
    return [(x, "high" if x[0] >= hi else "low" if x[0] < lo else None) for x in out]


def perm_diff(items, stat, r):
    """items: (page, label, value); difference high minus low; labels permuted within page."""
    obs = stat(items); by = collections.defaultdict(list)
    for i, it in enumerate(items): by[it[0]].append(i)
    null = []
    for _ in range(NPERM):
        lab = [it[1] for it in items]
        for idx in by.values():
            v = [lab[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): lab[i] = x
        null.append(stat([(it[0], l, it[2]) for it, l in zip(items, lab)]))
    return obs, (1 + sum(n >= obs for n in null)) / (NPERM + 1)


def mean_diff(items):
    h = [v for _, l, v in items if l == "high"]; lo = [v for _, l, v in items if l == "low"]
    return statistics.mean(h) - statistics.mean(lo)


def ratio(items):
    h = [v for _, l, v in items if l == "high"]; lo = [v for _, l, v in items if l == "low"]
    return (sum(h) / len(h)) / max(sum(lo) / len(lo), 1e-9)


def line_items(P, S):
    """Middle lines of paragraphs with 4+ lines: (page, label, excess glyphs over the median of the paragraph's other middle lines)."""
    lab = collections.defaultdict(set)
    for (sc, pi, li, k, pg), l in S:
        if l: lab[(pi, li)].add(l)
    out = []
    for pi, p in enumerate(P):
        L = p["lines"]
        if len(L) < 4: continue
        ln = [sum(len(w) for w in l) + len(l) - 1 for l in L]
        for li in range(1, len(L) - 1):
            others = [ln[j] for j in range(1, len(L) - 1) if j != li]
            if not others or not lab[(pi, li)]: continue
            out.append((p["page"], "high" if "high" in lab[(pi, li)] else "low", ln[li] - statistics.median(others)))
    return out


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); r = random.Random(SEED); outp = Path(sys.argv[5])
    rows = flagged_rows(repo); plain = T.zl_lines(repo)
    assert [(a[1], a[2]) for a in rows] == [(b[1], b[2]) for b in plain], "flagged parse differs from zl_lines"
    P = T.build([x[:5] for x in rows], "B", hdr); FL = []
    for x in rows:
        if x[0] != "B": continue
        if x[3] or not FL or FL[-1][0] != x[1]: FL.append((x[1], []))
        FL[-1][1].append(x[5])
    S = scored(P)
    plantP = NC.gibberish(P, .03, 91)
    SP = scored(plantP)
    li_v, li_p = line_items(P, S), line_items(plantP, SP)
    dv, pv = perm_diff(li_v, mean_diff, r); dp, pp = perm_diff(li_p, mean_diff, r)
    ctl = dp >= 2 and pp < .01
    v338 = "control-failed" if not ctl else "supported" if dv >= 1.5 and pv < .01 else "refuted" if dv < .5 or pv >= .2 else "undecided"
    tok = [(pg, l, FL[pi][1][li][k]) for (sc, pi, li, k, pg), l in S if l]
    res = {}
    for j, nm in enumerate(("uncertain space", "alternate reading", "drawing gap")): res[nm] = perm_diff([(pg, l, int(f[j])) for pg, l, f in tok], ratio, r)
    anyf = [(pg, l, int(any(f))) for pg, l, f in tok]; ra, pa = perm_diff(anyf, ratio, r)
    rate = lambda items, lab: sum(v for _, l, v in items if l == lab) / max(sum(1 for _, l, _ in items if l == lab), 1)
    v339 = "supported" if ra >= 1.5 and pa < .01 else "refuted" if ra < 1.1 or pa >= .2 else "undecided"
    md = ["## T338-T339: B hapax insertion candidates (ZL)\n",
          f"Mid-line B hapax tokens scored as in T337 E1 (left unlinked + bridge linked + right unlinked). High: top 20% ({sum(1 for _, l in S if l == 'high')} tokens); "
          f"low: bottom 50% ({sum(1 for _, l in S if l == 'low')}). Labels permuted within page, {NPERM} times; p is one-sided (high above low).\n",
          "### T338: do their lines run long?\n", "Middle lines of paragraphs with 4+ lines; excess = the line's glyphs and spaces minus the median of the paragraph's other middle lines.\n",
          "| Text | Lines high / low | Mean excess high | Mean excess low | Difference | p |", "|---|---|---:|---:|---:|---:|"]
    for nm, items, d, p in (("Voynich B", li_v, dv, pv), ("Voynich B + 3% gibberish nulls (control)", li_p, dp, pp)):
        h = [v for _, l, v in items if l == "high"]; lo = [v for _, l, v in items if l == "low"]
        md.append(f"| {nm} | {len(h)} / {len(lo)} | {statistics.mean(h):+.2f} | {statistics.mean(lo):+.2f} | {d:+.2f} | {p:.4f} |")
    md += ["", "- Rule, fixed before the run: control passes if the planted text shows a difference >= 2 glyphs with p < 0.01. Supported if the Voynich "
           "difference is >= 1.5 glyphs with p < 0.01; refuted if under 0.5 glyph or p >= 0.2; else undecided.", f"- Verdict: {v338}\n",
           "### T339: do they sit at transcription trouble?\n", "| Flag | Rate high | Rate low | Ratio | p |", "|---|---:|---:|---:|---:|"]
    for j, nm in enumerate(("uncertain space", "alternate reading", "drawing gap")):
        items = [(pg, l, int(f[j])) for pg, l, f in tok]; md.append(f"| {nm} | {rate(items, 'high'):.3f} | {rate(items, 'low'):.3f} | {res[nm][0]:.2f} | {res[nm][1]:.4f} |")
    md += [f"| any of the three | {rate(anyf, 'high'):.3f} | {rate(anyf, 'low'):.3f} | {ra:.2f} | {pa:.4f} |", "",
           "- Rule, fixed before the run: supported if the any-flag rate of high tokens is >= 1.5x that of low tokens with p < 0.01; refuted if under "
           "1.1x or p >= 0.2; else undecided.", f"- Verdict: {v339}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
