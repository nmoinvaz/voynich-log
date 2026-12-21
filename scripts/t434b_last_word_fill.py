"""T434b: is a line's last word chosen to fill the room left?

Scribe's process. T434a found that where a Voynich line breaks does not depend on the next word, unlike greedy filling of a
fixed text. Two ways a scribe gets that. (a) Threshold: he ends the line once little room is left and writes each word
as it comes, so the last word's length has nothing to do with the room before it. (b) Fit: when the next unit's usual
spelling will not fit, he picks a spelling of it that does (the homophone choice of STRUCTURE's model, "prefer spellings
that still fit at the line end"), so the last word fills the room: the later it starts, the shorter it is.

Statistic. Lines k that are not paragraph-final, P0, clean, without a drawing gap, with at least 3 words. z = length of
the last word (EVA characters); p = where it starts (line length minus z); w = mean length of the neighboring lines k-1
and k+1 that are full lines of the same paragraph (not paragraph-final, clean, no gap), as the width proxy; lines without
such a neighbor are dropped. Within-page OLS z ~ p + w; F = -beta(p). Threshold gives F near 0, fit gives F well above
greedy. 95% CI from 1,000 page-cluster bootstraps.

Falsifier. F at the threshold pours' level: the last word does not track the room. Competing mechanisms: (1) truncation
under greedy filling (a word that starts late must be short to fit at all) gives a moderate F; T434a already places the
Voynich away from greedy. (2) Width drift inside a page (drawings) attenuates F toward 0 in every model; the pours keep the
Voynich's own contour, so they carry the same attenuation.

Controls (run first). Latin, Italian, German Bibles, Naibbe and Timm poured into the Voynich's lines as in T434a, three
break rules: greedy, threshold, and fit (when the next word does not fit, the scribe writes instead the longest of 5
spellings that fits, drawn by frequency from the source's words with the same first letter, and the unit is used up; if
none fits, he breaks).

Version 1 of the rule took the bar from all five streams; its controls passed, but F scales with the spread of word
lengths (Bibles: SD 2.6 characters; Voynich 1.8, Naibbe 1.6, Timm 1.6), so the Bible pours pushed the bar above the
Voynich-like fit pours (t434b_controls_v1.md). Version 2, fixed before any Voynich number: the references are the two
Voynich-like streams, Naibbe and Timm; the Bibles are reported for context. Controls pass if both fit pours' CI lower
bounds exceed both threshold pours' CI upper bounds, on the transcription's own line set.

Decision rule. M = midpoint of the mean threshold F and the mean fit F of Naibbe and Timm. Supported
(the last word fills the room) if the Voynich's CI lower bound > M in both ZL and IT2a; refuted (it does not track the
room) if the CI upper bound < M in both; otherwise undecided. Specificity: Timm's own 29-line pages and the human
handwritten gibberish (Gaskell and Bowern 2022) are scored the same way (descriptive; no pour, so no width matching).
Also reported: T434a's G on the fit pours (a fit scribe should give G near 0, as the Voynich does) and the line-final
shortening (last word mean length over mid-line mean length minus 1).

Usage: t434b_last_word_fill.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434a2_lookahead_checks as A2  # noqa: E402

NBOOT, SEED, K = 1000, 4342, 5


def full_line(l): return not l["pend"] and l["clean"] and not l["gap"] and l["ltype"] == "P0"


def targets(L):
    """(i, [neighbor indices]) for lines k with >= 3 words and at least one full neighbor in the same paragraph."""
    out = []
    for i, l in enumerate(L):
        if not full_line(l) or len(l["words"]) < 3: continue
        nb = []
        if i > 0 and L[i - 1]["page"] == l["page"] and not l["pstart"] and full_line(L[i - 1]): nb.append(i - 1)
        if i + 1 < len(L) and L[i + 1]["page"] == l["page"] and not L[i + 1]["pstart"] and full_line(L[i + 1]): nb.append(i + 1)
        if nb: out.append((i, nb))
    return out


def rows(words, pages, tg):
    out = []
    for i, nb in tg:
        ws = words[i]
        if len(ws) < 3 or any(len(words[j]) < 1 for j in nb): continue
        z = len(ws[-1]); p = T.width(ws) - z
        out.append((pages[i], z, p, sum(T.width(words[j]) for j in nb) / len(nb)))
    return out


def fstat(rs, rnd):
    mats = A.page_mats(rs, cols=(1, 2)); b = A.fit(mats); bs = []
    for _ in range(NBOOT):
        s = A.fit([mats[rnd.randrange(len(mats))] for _ in mats])
        if s: bs.append(-s[0])
    bs.sort()
    return dict(n=len(rs), F=-b[0], lo=bs[int(.025 * len(bs))], hi=bs[int(.975 * len(bs)) - 1])


def shortening(words, idx):
    last = [len(words[i][-1]) for i in idx if len(words[i]) >= 3]; mid = [len(w) for i in idx if len(words[i]) >= 3 for w in words[i][1:-1]]
    return statistics.mean(last) / statistics.mean(mid) - 1


def fit_pour(L, stream, rnd):
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1); freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rnd.uniform(0, mv + 1)) * f; cur, ln = [], -1
        while True:
            w = stream[j % len(stream)]
            if not cur or ln + 1 + len(w) <= W: cur.append(w); ln += 1 + len(w); j += 1; continue
            room = W - ln - 1; pool = by[w[0]]
            cand = rnd.choices([x for x, _ in pool], [c for _, c in pool], k=K)
            fits = [x for x in cand if len(x) <= room]
            if not fits: break
            x = max(fits, key=len); cur.append(x); ln += 1 + len(x); j += 1
        out.append(cur)
    return out


def fmt(s): return f"{s['F']:+.3f} ({s['lo']:+.3f} to {s['hi']:+.3f})"


if __name__ == "__main__":
    repo, bibles, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    streams = {"Latin": T.bible_words(bibles, "Latin"), "Italian": T.bible_words(bibles, "Italian"), "German": T.bible_words(bibles, "German"),
               "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
    md = ["## T434b: is a line's last word chosen to fill the room left?\n",
          "F = -beta(start position of the last word) in a within-page OLS of the last word's length on its start and on the mean length "
          "of the neighboring full lines. Threshold breaking gives F near 0; fitting the last word to the room gives F well above greedy. "
          "G is T434a's lookahead statistic on the same pour. 95% CIs from 1,000 page-cluster bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); tg = targets(L); pages = [l["page"] for l in L]; idx = [i for i, _ in tg]; pidx = A.eligible(L); rnd = random.Random(SEED)
        md += [f"### {v}: {len(tg)} lines with a full neighbor\n", "| Text | Break rule | Lines | F (95% CI) | Line-final shortening | G (T434a) |", "|---|---|---:|---|---:|---|"]
        Fs = collections.defaultdict(list)
        for name, st in streams.items():
            for mode in ("greedy", "threshold", "fit"):
                r2 = random.Random(SEED + len(name))
                pw = fit_pour(L, st, r2) if mode == "fit" else A.pour(L, st, r2, mode)
                s = fstat(rows(pw, pages, tg), rnd); g = A.gstat(A.rows_from(pw, pages, pidx), rnd); Fs[mode].append(s); res[(v, name, mode)] = s
                md.append(f"| {name} poured | {mode} | {s['n']} | {fmt(s)} | {shortening(pw, idx):+.1%} | {A.fmt(g)} |")
        gen = {m: [res[(v, n, m)] for n in ("Naibbe", "Timm")] for m in ("greedy", "threshold", "fit")}
        ft, ff = statistics.mean(s["F"] for s in gen["threshold"]), statistics.mean(s["F"] for s in gen["fit"]); M = (ft + ff) / 2
        ok = min(s["lo"] for s in gen["fit"]) > max(t["hi"] for t in gen["threshold"]); res[(v, "ctrl")] = (ok, M)
        md.append(f"\nControls ({v}, Naibbe and Timm): fit CI lower bounds {', '.join('%+.3f' % s['lo'] for s in gen['fit'])} vs threshold CI upper bounds "
                  f"{', '.join('%+.3f' % s['hi'] for s in gen['threshold'])}: {'pass' if ok else 'FAIL'}. Mean F: greedy {statistics.mean(s['F'] for s in gen['greedy']):+.3f}, "
                  f"threshold {ft:+.3f}, fit {ff:+.3f}; bar M {M:+.3f}.\n")
        if phase == "controls" or not ok: continue
        words = [l["words"] for l in L]; s = fstat(rows(words, pages, tg), rnd); res[(v, "V")] = s
        md += ["| Voynich | Subset | Lines | F (95% CI) | Line-final shortening | |", "|---|---|---:|---|---:|---|",
               f"| Voynich {v} | all | {s['n']} | {fmt(s)} | {shortening(words, idx):+.1%} | |"]
        for nm, fl in (("A", lambda l: l["lang"] == "A"), ("B", lambda l: l["lang"] == "B"), ("quire T", lambda l: l["quire"] == "T")):
            sub = [(i, nb) for i, nb in tg if fl(L[i])]; s2 = fstat(rows(words, pages, sub), rnd)
            md.append(f"| Voynich {v} | {nm} | {s2['n']} | {fmt(s2)} | {shortening(words, [i for i, _ in sub]):+.1%} | |")
        md.append("")
    if phase != "controls":
        rnd = random.Random(SEED)
        tl = T.timm_lines(repo); tp = [i // 29 for i in range(len(tl))]
        ttg = [(i, [j for j in (i - 1, i + 1) if 0 <= j < len(tl) and tp[j] == tp[i] and tl[j]]) for i in range(len(tl)) if len(tl[i]) >= 3]
        ttg = [(i, nb) for i, nb in ttg if nb]; st = fstat(rows(tl, tp, ttg), rnd)
        gl, gp, _ = A2.gibberish(dl)
        gtg = [(i, [j for j in (i - 1, i + 1) if 0 <= j < len(gl) and gp[j] == gp[i] and gl[j]]) for i in range(len(gl)) if len(gl[i]) >= 3]
        gtg = [(i, nb) for i, nb in gtg if nb]; sg = fstat(rows(gl, gp, gtg), rnd)
        md += ["### Texts in their own lines (descriptive)\n", "| Text | Lines | F (95% CI) | Line-final shortening |", "|---|---:|---|---:|",
               f"| Timm, own 29-line pages | {st['n']} | {fmt(st)} | {shortening(tl, [i for i, _ in ttg]):+.1%} |",
               f"| Human handwritten gibberish | {sg['n']} | {fmt(sg)} | {shortening(gl, [i for i, _ in gtg]):+.1%} |", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")][0] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "supported: the last word fills the room"
            elif all(res[(v, "V")]["hi"] < res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "refuted: the last word does not track the room"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434b_controls.md" if phase == "controls" else "t434b.md")).write_text("\n".join(md)); print("\n".join(md))
