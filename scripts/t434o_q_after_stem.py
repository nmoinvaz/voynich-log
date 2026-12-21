"""T434o (exploratory, rule fixed before scoring): after a plant stem, does the scribe write `oX` where mid-line he writes `qoX`?

Label: exploratory. The lead came from looking at the post-stem words (T434c, T434r section 5): q nearly vanishes after a
stem (.04 vs .11 mid-line), o rises (.24 vs .17), and 70% of post-stem o-words go on with a gallows (ok-, ot-), more than
mid-line (59%). No untouched stem gaps are left, so this tests the lead's form, not its existence.

Scribe's process. Mid-line, `q` stands before `o` mostly after a word ending in `y` (the junction). If q is something
the moving pen adds from the word before, a word written after the pen has jumped a stem comes out as the same word
without its q (qokedy -> okedy). If instead the scribe picks other words after a stem, the q share given the rest of the
word stays at its mid-line level.

Statistic. Families: words `qoX` and `oX` with the same rest X. For each X with at least 5 mid-line tokens, Pq_MID(X) =
mid-line share of qoX. D_K = sum over X of n_K(X) * (Pq_K(X) - Pq_MID(X)) / sum n_K(X), for post-stem words (K = PG) and,
for contrast, line starts (K = LS). Version 2: Pq_MID(X) comes from the mid-line tokens of the pages that hold K tokens;
version 1 took it from the whole text and failed its IT2a negative control (gap pages write q less often for the same X;
t434o_controls_v1.md). Tokens as in T434c (clean P0/P1 lines). 95% CI from 1,000 page bootstraps of the K
tokens (the mid-line reference held fixed).

Falsifier: D_PG near 0. Competing mechanism: post-stem words come from other families; matching on X removes that.

Controls (run first). Negative: PG words replaced by random mid-line words of their page: D CI includes 0. Positive: then
q dropped from half the qo-words among them: D CI upper < 0; its point value is D_half. Naibbe and Timm poured with the
Voynich's gaps (T434c's pour), scored against their own mid-line reference: D CI includes 0, or the stream has too few
families to score.

Decision rule. Supported (q dropped after stems) if D_PG CI upper < D_half / 2 in both ZL and IT2a; refuted if D_PG CI
lower > D_half / 2 in both; otherwise undecided.

Usage: t434o_q_after_stem.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4355


def fam(w):
    if w.startswith("qo"): return w[2:], 1
    if w.startswith("o"): return w[1:], 0
    return None


def ref(toks, kind="PG"):
    """Mid-line q share per rest X, from the pages that hold tokens of the given kind (version 2)."""
    pg = {t[0] for t in toks if t[2] == kind}; c = collections.defaultdict(lambda: [0, 0])
    for t in toks:
        if t[2] == "MID" and t[0] in pg:
            f = fam(t[3])
            if f: c[f[0]][f[1]] += 1
    return {x: v[1] / (v[0] + v[1]) for x, v in c.items() if v[0] + v[1] >= 5}


def dstat(toks, kind, R, rnd):
    by = collections.defaultdict(list)
    for t in toks:
        if t[2] != kind: continue
        f = fam(t[3])
        if f and f[0] in R: by[t[0]].append(f[1] - R[f[0]])
    pages = sorted(by)
    if not pages: return None
    def d(pp):
        xs = [x for p in pp for x in by[p]]; return sum(xs) / len(xs)
    bs = sorted(d([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    return dict(n=sum(len(v) for v in by.values()), pages=len(pages), D=d(pages), lo=bs[25], hi=bs[974])


def plant(toks, rnd, drop):
    mid = collections.defaultdict(list)
    for t in toks:
        if t[2] == "MID": mid[t[0]].append(t[3])
    out = []
    for t in toks:
        if t[2] == "PG":
            w = rnd.choice(mid[t[0]])
            if drop and w.startswith("qo") and rnd.random() < .5: w = w[1:]
            t = (t[0], t[1], "PG", w)
        out.append(t)
    return out


def fmt(r): return f"| {r['pages']} | {r['n']} | {r['D']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |" if r else "| | 0 | too few families |"


HDR = ["| Text | Pages | Matched tokens | D (95% CI) |", "|---|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434o (exploratory): after a stem, is `qoX` written as `oX`?\n",
          "D = share of q in qoX/oX families after a stem (or at a line start) minus the mid-line share for the same rest X. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = C.tokens(L); R = ref(toks); rnd = random.Random(SEED)
        md += [f"### {v}: {len(R)} families with 5+ mid-line tokens\n"] + HDR
        neg = dstat(plant(toks, random.Random(SEED), False), "PG", R, rnd); pos = dstat(plant(toks, random.Random(SEED), True), "PG", R, rnd)
        md += ["| Negative: PG words swapped for mid-line words " + fmt(neg), "| Positive: then q dropped from half the qo-words " + fmt(pos)]
        gen_ok = True
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            tk = C.poured_tokens(L, st); Rg = ref(tk); r = dstat(tk, "PG", Rg, rnd); md.append(f"| {name} poured with the gaps " + fmt(r))
            if r and not (r["lo"] <= 0 <= r["hi"]): gen_ok = False
        ok = neg["lo"] <= 0 <= neg["hi"] and pos["hi"] < 0 and gen_ok; res[(v, "ctrl")] = ok; res[(v, "half")] = pos["D"]
        md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}. D_half {pos['D']:+.3f}; bar D_half / 2 = {pos['D'] / 2:+.3f}.\n")
        if phase == "controls" or not ok: continue
        r = dstat(toks, "PG", R, rnd); res[(v, "V")] = r; rl = dstat(toks, "LS", ref(toks, "LS"), rnd)
        md += HDR + [f"| Voynich {v}, after a stem " + fmt(r), f"| Voynich {v}, line starts " + fmt(rl)]
        for lay in ("A", "B"):
            md.append(f"| Voynich {v}, after a stem, {lay} " + fmt(dstat([t for t in toks if t[1] == lay], "PG", R, rnd)))
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["hi"] < res[(v, "half")] / 2 for v in ("ZL", "IT2a")): verdict = "supported (exploratory): q is dropped after stems"
            elif all(res[(v, "V")]["lo"] > res[(v, "half")] / 2 for v in ("ZL", "IT2a")): verdict = "refuted: q given the rest of the word is unchanged after stems"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434o_controls.md" if phase == "controls" else "t434o.md")).write_text("\n".join(md)); print("\n".join(md))
