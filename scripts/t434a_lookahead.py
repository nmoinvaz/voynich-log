"""T434a: does the line break know the next word?

Scribe's process. A copyist writing out a text that already exists (an exemplar, a draft, or a cipher text worked out in
advance) fills each line greedily: he writes the next word if it fits and otherwise carries it to the next line. A long
next word is more often carried, so the room left at the end of line k grows with the length of the first word of line
k+1 (about half a character per character). A scribe who decides to end the line from the room left and only then picks
the next word (composing at the pen, or choosing a spelling once the new line is started) leaves no such link.

Statistic. Pairs of consecutive lines k, k+1 inside one paragraph, both normal left-justified (P0), both clean (no
unreadable token), neither broken by a drawing gap, both with at least two words. y = length of line k in EVA characters
(one unit per space); x1, x2 = length + 1 of the first and second words of line k+1; c = length of line k+1; z = length + 1
of the last word of line k. Variables are demeaned within page; OLS y ~ x1 + x2 + c + z. G = beta(x2) - beta(x1). Greedy filling gives G near +0.5; the second word of
line k+1 is the within-line control for width shared by neighboring lines. 95% CI from 1,000 page-cluster bootstraps.

Falsifier. G near 0 (CI upper bound under half the greedy controls' G): the breaks do not depend on the next word.
Competing mechanisms. (1) Line widths that drift with the drawing contour, with shorter words in tight places: handled by
the x2 contrast and c. (2) Lines holding a fixed count of units rather than a width (verse-like): also gives G near 0;
told apart by the descriptive elasticity of words per line on mean word length (width filling near -1, count filling 0).
(3) A scribe who squeezes a slightly long word in: weakens G but keeps it positive. (4) Word lengths correlated across
the break (a long last word of line k followed by a short word): z blocks it. Version 1 lacked z and its IT2a negative
control failed (threshold pours of Italian and German gave G +.15 / +.21, CI excluding 0; t434a_controls_v1.md), so z was
added before any Voynich number was computed.

Positive control (run first). Latin, Italian and German Bibles, Naibbe's and Timm's generated text poured greedily into
the Voynich's own lines: line k gets width (its Voynich length + U(0, mean word length + 1)) scaled by the source's mean
word length, so the pour keeps the page contour and the Voynich's width noise. Each of the 5 must give G with CI lower
bound > 0. Negative control: the same pours with a threshold break (the line ends once the room left falls under a random
threshold, whatever the next word): CI must include 0 in at least 4 of 5.

Decision rule (fixed before any Voynich number). G_ctrl = median G of the 5 greedy pours on the same transcription's
pairs. Supported (the breaks know the next word: the text existed before the line was laid out) if G >= 0.5 G_ctrl and
CI lower bound > 0 in both ZL and IT2a. Refuted (the breaks ignore the next word) if CI upper bound < 0.5 G_ctrl in both.
Otherwise undecided. Specificity: Timm's generated text in its own lines (29-line pages) is scored the same way; Naibbe's
file has no physical lines (36-word rows), so its own rows are descriptive only.

Usage: t434a_lookahead.py REPO BIBLES WORK DL OUT_DIR
"""
import math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402

NBOOT, SEED = 1000, 434


def eligible(L):
    return [i for i in range(len(L) - 1)
            if L[i]["page"] == L[i + 1]["page"] and not L[i]["pend"] and not L[i + 1]["pstart"]
            and L[i]["clean"] and L[i + 1]["clean"] and not L[i]["gap"] and not L[i + 1]["gap"]
            and L[i]["ltype"] == "P0" and L[i + 1]["ltype"] == "P0" and len(L[i]["words"]) >= 2 and len(L[i + 1]["words"]) >= 2]


def rows_from(lines_words, pages, idx):
    """(page, y, x1, x2, c) for pairs (i, i+1) of the given word lines."""
    out = []
    for i in idx:
        a, b = lines_words[i], lines_words[i + 1]
        if len(a) < 2 or len(b) < 2: continue
        out.append((pages[i], T.width(a), len(b[0]) + 1, len(b[1]) + 1, T.width(b), len(a[-1]) + 1))
    return out


def page_mats(rows, cols=(1, 2, 3, 4)):
    """Per page: X'X and X'y of within-page demeaned rows; regressors are the row fields cols (x1, x2, c, z by default)."""
    by = {}
    for r in rows: by.setdefault(r[0], []).append(r[1:])
    mats = []
    for pg, rs in by.items():
        if len(rs) < 2: continue
        n = len(rs); m = len(rs[0]); mu = [sum(r[j] for r in rs) / n for j in range(m)]
        d = [[r[j] - mu[j] for j in range(m)] for r in rs]
        xx = [[sum(v[a] * v[b] for v in d) for b in cols] for a in cols]
        xy = [sum(v[a] * v[0] for v in d) for a in cols]
        mats.append((xx, xy))
    return mats


def solve(A, b):
    n = len(b); M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12: return None
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for j in range(c, n + 1): M[r][j] -= f * M[c][j]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(mats):
    k = len(mats[0][1])
    A = [[sum(m[0][a][b] for m in mats) for b in range(k)] for a in range(k)]
    b = [sum(m[1][a] for m in mats) for a in range(k)]
    return solve(A, b)


def gstat(rows, rnd, cols=(1, 2, 3, 4)):
    mats = page_mats(rows, cols); beta = fit(mats); g = beta[1] - beta[0]; bs = []
    for _ in range(NBOOT):
        s = fit([mats[rnd.randrange(len(mats))] for _ in mats])
        if s: bs.append(s[1] - s[0])
    bs.sort()
    return dict(n=len(rows), pages=len(mats), G=g, lo=bs[int(.025 * len(bs))], hi=bs[int(.975 * len(bs)) - 1], b1=beta[0], b2=beta[1])


def elasticity(lines_words, pages, idx):
    """Within-page slope of log(words per line) on log(mean word length + 1), lines k of the pairs."""
    by = {}
    for i in idx:
        ws = lines_words[i]
        if len(ws) < 2: continue
        by.setdefault(pages[i], []).append((math.log(sum(len(w) + 1 for w in ws) / len(ws)), math.log(len(ws))))
    sxx = sxy = 0.0
    for rs in by.values():
        if len(rs) < 2: continue
        mx = sum(r[0] for r in rs) / len(rs); my = sum(r[1] for r in rs) / len(rs)
        sxx += sum((r[0] - mx) ** 2 for r in rs); sxy += sum((r[0] - mx) * (r[1] - my) for r in rs)
    return sxy / sxx if sxx else float("nan")


def pour(L, stream, rnd, mode):
    """Fill every Voynich line slot in order from the stream. mode greedy: write the next word if it fits; threshold: end
    the line once the room left is under a random threshold, writing the next word whatever its length."""
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1); out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rnd.uniform(0, mv + 1)) * f; cur, ln = [], -1
        thr = rnd.uniform(0, 2 * (ms + 1))
        while True:
            w = stream[j % len(stream)]
            if mode == "greedy":
                if cur and ln + 1 + len(w) > W: break
            else:
                if cur and W - ln < thr: break
            cur.append(w); ln += 1 + len(w); j += 1
        out.append(cur)
    return out


def native_rows(lines, per):
    pages = [i // per for i in range(len(lines))]
    idx = [i for i in range(len(lines) - 1) if pages[i] == pages[i + 1]]
    return rows_from(lines, pages, idx), elasticity(lines, pages, idx)


def fmt(s): return f"{s['G']:+.3f} ({s['lo']:+.3f} to {s['hi']:+.3f})"


if __name__ == "__main__":
    repo, bibles, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[5]); outd.mkdir(parents=True, exist_ok=True)
    phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    streams = {"Latin": T.bible_words(bibles, "Latin"), "Italian": T.bible_words(bibles, "Italian"), "German": T.bible_words(bibles, "German"),
               "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
    md = ["## T434a: does the line break know the next word?\n",
          "G = beta(second word of line k+1) - beta(first word of line k+1) in a within-page OLS of line k's length on both, on line k+1's "
          "length and on line k's last word (EVA characters; Bible letters). Greedy filling of a fixed text gives G near +0.5. 95% CI from 1,000 page-cluster bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); idx = eligible(L); pages = [l["page"] for l in L]; rnd = random.Random(SEED)
        md += [f"### {v}: {len(idx)} eligible line pairs\n", "| Text | Break rule | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |", "|---|---|---:|---|---:|---:|---:|"]
        gs, neg = [], []
        for name, st in streams.items():
            for mode in ("greedy", "threshold"):
                pw = pour(L, st, random.Random(SEED + len(name)), mode); s = gstat(rows_from(pw, pages, idx), rnd)
                e = elasticity(pw, pages, idx); res[(v, name, mode)] = s
                (gs if mode == "greedy" else neg).append(s)
                md.append(f"| {name} poured | {mode} | {s['n']} | {fmt(s)} | {s['b1']:+.3f} | {s['b2']:+.3f} | {e:+.2f} |")
        gctrl = statistics.median(s["G"] for s in gs)
        pos_ok = all(s["lo"] > 0 for s in gs); neg_ok = sum(s["lo"] <= 0 <= s["hi"] for s in neg) >= 4
        res[(v, "ctrl")] = (gctrl, pos_ok, neg_ok)
        md.append(f"\nControls ({v}): greedy CI lower > 0 in {sum(s['lo'] > 0 for s in gs)}/5 ({'pass' if pos_ok else 'FAIL'}); "
                  f"threshold CI includes 0 in {sum(s['lo'] <= 0 <= s['hi'] for s in neg)}/5 ({'pass' if neg_ok else 'FAIL'}); G_ctrl {gctrl:+.3f}, bar {0.5 * gctrl:+.3f}.\n")
        if phase == "controls" or not (pos_ok and neg_ok): continue
        words = [l["words"] for l in L]
        s = gstat(rows_from(words, pages, idx), rnd); res[(v, "V")] = s
        md += ["| Voynich | own lines | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |", "|---|---|---:|---|---:|---:|---:|",
               f"| Voynich {v} | all | {s['n']} | {fmt(s)} | {s['b1']:+.3f} | {s['b2']:+.3f} | {elasticity(words, pages, idx):+.2f} |"]
        for lang in "AB":
            sub = [i for i in idx if L[i]["lang"] == lang]; s2 = gstat(rows_from(words, pages, sub), rnd); res[(v, "V", lang)] = s2
            md.append(f"| Voynich {v} | {lang} | {s2['n']} | {fmt(s2)} | {s2['b1']:+.3f} | {s2['b2']:+.3f} | {elasticity(words, pages, sub):+.2f} |")
        sub = [i for i in idx if L[i]["quire"] == "T"]; s3 = gstat(rows_from(words, pages, sub), rnd)
        md.append(f"| Voynich {v} | quire T (f103-f116, full-width text) | {s3['n']} | {fmt(s3)} | {s3['b1']:+.3f} | {s3['b2']:+.3f} | {elasticity(words, pages, sub):+.2f} |")
        s4 = gstat(rows_from(words, pages, idx), rnd, cols=(1, 2, 3))
        md.append(f"| Voynich {v} | all, without line k's last word (version 1 model) | {s4['n']} | {fmt(s4)} | {s4['b1']:+.3f} | {s4['b2']:+.3f} | |")
        md.append("")
    if phase != "controls":
        rnd = random.Random(SEED)
        tr, te = native_rows([l for l in T.timm_lines(repo)], 29); st = gstat(tr, rnd)
        nr, ne = native_rows([l for l in T.naibbe_lines(repo) if l], 10); sn = gstat(nr, rnd)
        res["timm_native"] = st
        md += ["### Generators in their own lines\n", "| Text | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |", "|---|---:|---|---:|---:|---:|",
               f"| Timm, own 29-line pages | {st['n']} | {fmt(st)} | {st['b1']:+.3f} | {st['b2']:+.3f} | {te:+.2f} |",
               f"| Naibbe, own rows (not physical lines; descriptive) | {sn['n']} | {fmt(sn)} | {sn['b1']:+.3f} | {sn['b2']:+.3f} | {ne:+.2f} |", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")][1] and res[(v, "ctrl")][2] for v in ("ZL", "IT2a")):
            bar = {v: 0.5 * res[(v, "ctrl")][0] for v in ("ZL", "IT2a")}
            if all(res[(v, "V")]["G"] >= bar[v] and res[(v, "V")]["lo"] > 0 for v in ("ZL", "IT2a")): verdict = "supported: the line breaks know the next word"
            elif all(res[(v, "V")]["hi"] < bar[v] for v in ("ZL", "IT2a")): verdict = "refuted: the line breaks ignore the next word"
            else: verdict = "undecided"
            tb = statistics.mean(bar.values())
            spec = ("Timm's own lines also fall under the bar (CI upper %.3f < %.3f): shared with the generator" % (st["hi"], tb) if st["hi"] < tb else
                    "Timm's own lines look ahead (CI lower %.3f > 0, G %.3f >= %.3f): not shared" % (st["lo"], st["G"], tb) if st["lo"] > 0 and st["G"] >= tb else
                    "Timm's own lines can't place it (G %+.3f, CI %+.3f to %+.3f spans 0 and the bar %.3f): specificity against Timm undecided" % (st["G"], st["lo"], st["hi"], tb))
            md.append(f"- Specificity: {spec}.")
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434a_controls.md" if phase == "controls" else "t434a.md")).write_text("\n".join(md)); print("\n".join(md))
