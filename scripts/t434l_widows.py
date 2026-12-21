"""T434l: does the scribe avoid leaving a paragraph's last word alone on a line?

Scribe's process. A paragraph ends wherever its text runs out, so now and then its last word falls alone on a new line.
A scribe who dislikes that squeezes the word into the line above, which then runs past the usual width. One who writes
as the words come leaves it. The Voynich scribe sizes words to the room at line ends (T434b), so he watches the margin;
the question is whether he also watches the paragraph's end.

Statistic. Paragraphs: P0 lines from a start mark to an end mark on one page, at least 2 lines, every line clean and
without a drawing gap. W = share of paragraphs whose last line holds exactly one word. 95% CI from 1,000 page bootstraps.
Secondary (descriptive): the second-to-last line's width over the mean of the paragraph's other non-final lines, for
paragraphs whose last line has 1-2 words vs more.

Pours (null: no widow control). Each paragraph keeps its Voynich word count N and line widths (+ U(0, mean word length +
1), scaled to the stream); N stream words are poured line by line (greedy, or T434b's fit K=5), lines past the
paragraph's own count taking its median width, and the last line holds what is left. Streams: the transcription's own
words shuffled, Naibbe, Timm. W0 = the mean W of the six pours.

Falsifier for widow avoidance: W at the pours' level. Competing mechanism: paragraph ends set by content that tends to
close with a short phrase; the pours keep the Voynich's own word counts, not its phrasing, so a tendency of the text to
end on longer runs would also lower W. The squeeze check separates them: only squeezing widens the line above.

Controls (run first). Positive: the own-word greedy pour with widow control: a lone last word moves up into the line
above when that line then runs no more than one average word past its width. Its W is Wc; it must have a CI upper bound
below the lowest no-control pour's CI lower bound. Bar = (W0 + Wc) / 2.

Decision rule (fixed before any Voynich number). Supported (widows avoided) if the Voynich's W CI upper < Bar in both ZL
and IT2a. Refuted (lone last words are left) if W CI lower > Bar in both. Otherwise undecided. Specificity: Timm's own
paragraph-final lines (lines under 53 characters) scored for W.

Usage: t434l_widows.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434i_page_end as I  # noqa: E402

NBOOT, SEED, K = 1000, 4352, 5


def paras(L):
    out = []
    for pg, ps in I.paragraphs(L).items():
        for p in ps:
            if len(p) >= 2 and L[p[0]]["pstart"] and L[p[-1]]["pend"] and all(L[i]["clean"] and not L[i]["gap"] for i in p):
                out.append((pg, [L[i]["words"] for i in p]))
    return out


def wstat(ps, rnd):
    by = collections.defaultdict(list)
    for pg, ls in ps: by[pg].append(len(ls[-1]) == 1)
    pages = sorted(by)
    def w(pp):
        n = sum(len(by[p]) for p in pp); return sum(sum(by[p]) for p in pp) / n
    bs = sorted(w([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    return dict(n=sum(len(v) for v in by.values()), W=w(pages), lo=bs[25], hi=bs[974])


def pour(ps, stream, rnd, mode, widow, mv):
    ms = statistics.mean(len(w) for w in stream[:20000]); f = (ms + 1) / (mv + 1); j = 0; out = []
    freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    for pg, ls in ps:
        N = sum(len(l) for l in ls); S = [(T.width(l) + rnd.uniform(0, mv + 1)) * f for l in ls]
        med = statistics.median(S[:-1]) if len(S) > 1 else S[0]; lines, k, left = [], 0, N
        while left > 0:
            Wk = S[k] if k < len(S) - 1 else med; cur, ln = [], -1
            while left > 0:
                w = stream[j % len(stream)]
                if not cur or ln + 1 + len(w) <= Wk: cur.append(w); ln += 1 + len(w); j += 1; left -= 1; continue
                if mode == "fit":
                    room = Wk - ln - 1; pool = by[w[0]]
                    fits = [x for x in rnd.choices([x for x, _ in pool], [c for _, c in pool], k=K) if len(x) <= room]
                    if fits: x = max(fits, key=len); cur.append(x); ln += 1 + len(x); j += 1; left -= 1; continue
                break
            lines.append(cur); k += 1
        if widow and len(lines) >= 2 and len(lines[-1]) == 1:
            Wp = S[len(lines) - 2] if len(lines) - 2 < len(S) - 1 else med
            if T.width(lines[-2]) + 1 + len(lines[-1][0]) <= Wp + ms + 1: lines[-2] = lines[-2] + lines[-1]; lines.pop()
        out.append((pg, lines))
    return out


def squeeze(ps):
    a, b = [], []
    for pg, ls in ps:
        if len(ls) < 4: continue
        ref = statistics.mean(T.width(l) for l in ls[:-2]); r = T.width(ls[-2]) / ref
        (a if len(ls[-1]) <= 2 else b).append(r)
    return (statistics.mean(a) if a else float("nan"), len(a), statistics.mean(b) if b else float("nan"), len(b))


def fmt(r): return f"| {r['n']} | {r['W']:.3f} ({r['lo']:.3f} to {r['hi']:.3f}) |"


HDR = ["| Text | Paragraphs | W, lone last word (95% CI) |", "|---|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434l: does the scribe avoid leaving a paragraph's last word alone on a line?\n",
          "W = share of paragraphs whose last line holds one word. Pours keep each paragraph's word count and line widths. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); ps = paras(L); rnd = random.Random(SEED)
        mv = statistics.mean(len(w) for l in L for w in l["words"])
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}: {len(ps)} paragraphs\n"] + HDR; nc = []
        for name, st in streams.items():
            for mode in ("greedy", "fit"):
                r = wstat(pour(ps, st, random.Random(SEED + len(name)), mode, False, mv), rnd); nc.append(r)
                md.append(f"| {name} poured, {mode} " + fmt(r))
        wc = wstat(pour(ps, own, random.Random(SEED + len("own words")), "greedy", True, mv), rnd)
        md.append("| own words poured, greedy, widow pulled up " + fmt(wc))
        W0 = statistics.mean(r["W"] for r in nc); bar = (W0 + wc["W"]) / 2
        ok = wc["hi"] < min(r["lo"] for r in nc); res[(v, "ctrl")] = ok; res[(v, "bar")] = bar
        md.append(f"\nControls ({v}): widow-control CI upper {wc['hi']:.3f} vs lowest no-control CI lower {min(r['lo'] for r in nc):.3f}: "
                  f"{'pass' if ok else 'FAIL'}. W0 {W0:.3f}, Wc {wc['W']:.3f}, bar {bar:.3f}.\n")
        if phase == "controls" or not ok: continue
        r = wstat(ps, rnd); res[(v, "V")] = r; sq = squeeze(ps)
        md += HDR + [f"| Voynich {v} " + fmt(r)]
        for lay in ("A", "B"):
            sub = [(pg, ls) for pg, ls in ps if next(l["lang"] for l in L if l["page"] == pg) == lay]
            md.append(f"| Voynich {v}, {lay} " + fmt(wstat(sub, rnd)))
        psq = squeeze(pour(ps, own, random.Random(SEED + len("own words")), "greedy", False, mv))
        md += ["", f"Squeeze (descriptive): second-to-last line width / mean of earlier lines, paragraphs of 4+ lines. Voynich: last line 1-2 words "
                   f"{sq[0]:.3f} (n {sq[1]}), 3+ words {sq[2]:.3f} (n {sq[3]}). Own-word greedy pour: {psq[0]:.3f} (n {psq[1]}), {psq[2]:.3f} (n {psq[3]}).", ""]
    if phase != "controls":
        tl = T.timm_lines(repo); full = [bool(l) and len(" ".join(l)) >= 53 for l in tl]
        fin = [i for i in range(1, len(tl)) if tl[i] and not full[i] and full[i - 1]]
        tw = sum(len(tl[i]) == 1 for i in fin) / len(fin)
        md += [f"Specificity: Timm's own paragraph-final lines (under 53 characters after a full line): {len(fin)}, W {tw:.3f}.", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["hi"] < res[(v, "bar")] for v in ("ZL", "IT2a")): verdict = "supported: widows avoided"
            elif all(res[(v, "V")]["lo"] > res[(v, "bar")] for v in ("ZL", "IT2a")): verdict = "refuted: lone last words are left"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434l_controls.md" if phase == "controls" else "t434l.md")).write_text("\n".join(md)); print("\n".join(md))
