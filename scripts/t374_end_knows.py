"""T374: does a word's end know what follows it? The junction could be made two ways: the scribe picks the next word's start to fit
the end just written (forward), or writes each end for the stroke that follows, so the space sits inside a joined pair. In the second
way, an end with no partner (before a pen jump) takes another form, at a line end and also before a plant stem inside the line. A
habit of marking line ends would change line ends only.
Tests (conditional MI of the last glyph and the position given the rest of the word, z against shuffling positions within each word
head): in-line vs line-final, in-line vs pre-gap, line-final vs pre-gap; power: line-final tokens subsampled to the pre-gap count.
Start side (first glyph given the rest: in-line vs line-initial and post-gap) is descriptive.
Controls: Latin Bible poured into the Voynich's lines, plain and with a default end (m) written before pen jumps at rate P, either at
line ends and gaps or at line ends only.
Usage: t374_end_knows.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM [control]]"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, NSUB, SUBPERM, P = 1000, 50, 100, .3


def tokens(L, side):
    """(context, glyph, position): end side = (head, last glyph); start side = (rest, first glyph). Paragraph edges are left out."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j, w in enumerate(ws):
            if len(w) < 2: continue
            if side == "end":
                pos = ("gap" if gaps[j + 1] else "in") if j < len(ws) - 1 else (None if en else "line")
                if pos: out.append((w[:-1], w[-1], pos))
            else:
                pos = ("gap" if gaps[j] else "in") if j > 0 else (None if st else "line")
                if pos: out.append((w[1:], w[0], pos))
    return out


def cmi(groups):
    n = sum(len(v) for v in groups.values()); s = 0.
    for v in groups.values():
        m = len(v); cg = collections.Counter(g for g, _ in v); cp = collections.Counter(p for _, p in v)
        for (g, p), k in collections.Counter(v).items(): s += k * math.log(k * m / (cg[g] * cp[p]))
    return s / max(n, 1)


def test(T, a, b, r, nperm):
    by = collections.defaultdict(list)
    for c, g, p in T:
        if p in (a, b): by[c].append((g, p))
    by = {c: v for c, v in by.items() if len({p for _, p in v}) == 2}
    o = cmi(by); null = []
    for _ in range(nperm):
        sh = {}
        for c, v in by.items():
            ps = [p for _, p in v]; r.shuffle(ps); sh[c] = [(g, p) for (g, _), p in zip(v, ps)]
        null.append(cmi(sh))
    return dict(n=sum(1 for v in by.values() for _, p in v if p == b), z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))


def matched(T, k, r):
    line = [t for t in T if t[2] == "line"]; rest = [t for t in T if t[2] == "in"]
    zs = sorted(test(rest + r.sample(line, min(k, len(line))), "in", "line", r, SUBPERM)["z"] for _ in range(NSUB))
    return statistics.median(zs), zs[len(zs) // 20]


def measure(L, r, nperm, power=True):
    E, S = tokens(L, "end"), tokens(L, "start"); out = {}
    for name, T in (("end", E), ("start", S)):
        out[name] = {k: test(T, a, b, r, nperm) for k, (a, b) in {"line": ("in", "line"), "gap": ("in", "gap"), "line vs gap": ("line", "gap")}.items()}
        ng = sum(1 for t in T if t[2] == "gap")
        out[name]["matched"] = matched(T, ng, r) if power and name == "end" and ng else (float("nan"), float("nan"))
    return out


def inject(L, where, r):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j, w in enumerate(ws):
            jump = (j == len(ws) - 1 and not en) or (where == "both" and j < len(ws) - 1 and gaps[j + 1])
            if jump and len(w) >= 2 and r.random() < P: ws[j] = w[:-1] + ("m",)
        out.append((lg, pg, ws, gaps, st, en))
    return out


def call(m, ctl_ok):
    e = m["end"]; z1, z2, z3 = e["line"]["z"], e["gap"]["z"], e["line vs gap"]["z"]; med, p5 = e["matched"]
    if not ctl_ok: return "control-failed: a control did not behave as fixed"
    if z1 < 2: return "refuted: word ends do not change at line ends; only the start adapts (forward)"
    if z1 >= 3 and med < 3: return "undecided: line ends differ, but the gap sample is too small to tell"
    if z1 >= 3 and z2 >= 3 and z2 >= p5: return "supported: ends change before any pen jump, at line ends and before stems; the end is written for the next stroke"
    if z1 >= 3 and z2 < 2: return "refuted: ends change at line ends only, a line-end habit, not a joined stroke"
    return "undecided"


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(374)
    L = lines(repo / src); only_ctl = sys.argv[8:] == ["control"]; rows = []
    if not only_ctl:
        rows = [("Voynich A+B", "v", measure(L, r, nperm))]
        rows += [("Voynich A", "x", measure([l for l in L if l[0] == "A"], r, nperm, False)), ("Voynich B", "x", measure([l for l in L if l[0] == "B"], r, nperm, False))]
        print("Voynich", {k: round(v["z"], 1) for k, v in rows[0][2]["end"].items() if k != "matched"}, file=sys.stderr, flush=True)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    for name, kind, T in (("Latin Bible in the Voynich's lines", "plain", B), ("Latin, default end before line ends and gaps", "both", inject(B, "both", r)),
                          ("Latin, default end before line ends only", "line only", inject(B, "line", r))):
        rows.append((name, kind, measure(T, r, nperm, False))); print(name, {k: round(v["z"], 1) for k, v in rows[-1][2]["end"].items() if k != "matched"}, file=sys.stderr, flush=True)
    z = lambda m, k: m["end"][k]["z"]
    chk = {"plain": lambda m: z(m, "line") < 2 and z(m, "gap") < 2, "both": lambda m: z(m, "line") >= 3 and z(m, "gap") >= 3,
           "line only": lambda m: z(m, "line") >= 3 and z(m, "gap") < 2}
    ctl_ok = all(chk[k](m) for _, k, m in rows if k in chk)
    if only_ctl: print("controls", "pass" if ctl_ok else "FAIL"); sys.exit(0)
    md = [f"## T374: does a word's end know what follows it? ({src})\n",
          "Conditional MI of the glyph and its position given the rest of the word; z against shuffling positions within each word head "
          f"({nperm} draws). Matched: line-final tokens subsampled to the pre-gap count ({NSUB} draws of {SUBPERM}). Paragraph edges left out. "
          f"Controls inject a default end m at rate {P} before pen jumps.\n",
          "| Text | Side | In-line vs line edge (n, z) | In-line vs gap (n, z) | Line edge vs gap (z) | Line edge at gap size: median z, 5th pct |",
          "|---|---|---:|---:|---:|---:|"]
    for name, _, m in rows:
        for side in ("end", "start"):
            e = m[side]
            md.append(f"| {name} | {side} | {e['line']['n']}, {e['line']['z']:.1f} | {e['gap']['n']}, {e['gap']['z']:.1f} | {e['line vs gap']['z']:.1f} | "
                      f"{e['matched'][0]:.1f}, {e['matched'][1]:.1f} |")
    md += ["", "- Rule, fixed before the run: the plain control must stay under z 2 at line ends and gaps (end side); the line-and-gap injection must "
           "reach z >= 3 at both; the line-only injection z >= 3 at line ends and < 2 at gaps; else control-failed. Then Voynich A+B, end side: "
           "refuted (forward only) if line-end z < 2; undecided if line-end z >= 3 but the matched median is < 3 (no power at gaps); supported "
           "(ends written for the next stroke) if line-end and gap z >= 3 and gap z >= the matched 5th percentile; refuted (line-end habit) if "
           "line-end z >= 3 and gap z < 2; else undecided. Start-side rows, A and B rows are descriptive.", f"- Verdict: {call(rows[0][2], ctl_ok)}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
