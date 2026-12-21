"""T439d: is the word before a drawing gap sized to the room left before the drawing, as a line's last word is?

Scribe's process. At the margin the scribe sizes the line's last word to the room left (T434b, F .22 / .18). If the
drawing stood on the page before the text (drawing first), a stem or leaf inside the line is a margin too, and the word
before it should be sized to the room before it the same way. If the text came first and the drawing was set into a
space left for it, the scribe could stop wherever he liked and nothing forces a fit. T434e saw word ends before a stem
look like line ends in A, not in B, and T439c2 (exploratory) saw the word before a stem start like a line-final word;
neither measured the fit. This test's statistic was not looked at before its rule was fixed.

Statistic. Lines (clean, P0/P1) with a drawing gap; the left segment = the words before the first gap, at least 2 words.
z = length of its last word (EVA characters); p = where that word starts (segment width minus z); w = mean left-segment
width of the line above and below on the same page that also have a left segment, as the proxy for where the drawing
stands (a stem runs down the page). Within-page OLS z ~ p + w; F = -beta(p), T434b's statistic. 95% CI from 1,000
page-cluster bootstraps.

Falsifier of the fit: F at the threshold pours' level. Competing mechanisms: (1) text written first, gap left at will
(no fit, F near threshold); (2) truncation under greedy filling gives a moderate F; (3) drawings that curve from line
to line weaken the width proxy and pull F toward 0; the pours keep the Voynich's own segment widths, so they carry it too.

Controls (run first). The transcription's own words (shuffled), Naibbe and Timm poured into the Voynich's left segments
(width + U(0, mean word length + 1), scaled to the stream) with T434b's break rules: greedy, threshold (break once the
room left is under a random threshold) and fit (when the next word does not fit, the longest of 5 same-first-letter
spellings that fits). Version 1 passed if every fit pour's CI lower bound exceeded every threshold pour's CI upper
bound; ZL passed, IT2a failed (Naibbe fit lower .050 vs own-word threshold upper .053; t439d_controls_v1.md). Version 2,
fixed before any Voynich number: F scales with the spread of word lengths (T434b v1), and the shuffled own words are the
stream with the Voynich's spread, whose fit pour reproduces the Voynich's line-end F (T434j). So the reference is the
own-word stream; Naibbe and Timm are reported for context. Pass if the own-word fit pour's CI lower bound exceeds its
threshold pour's CI upper bound.

Decision rule (fixed before any Voynich number). M = midpoint of the own-word threshold F and the own-word fit F. Supported (the word before a drawing is sized to the room before it) if the Voynich's F CI lower > M in both
ZL and IT2a; refuted (no fit before a drawing) if CI upper < M in both; otherwise undecided. A, B, herbal pages and
quire M reported as descriptive subsets.

Usage: t439d_fit_before_stem.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402

SEED = 4395


def segments(L):
    """Left segments: list of dicts (words, page, lang, quire, ill) and targets [(k, [neighbor k])]."""
    segs, at = [], {}
    for i, l in enumerate(L):
        if not l["clean"] or l["ltype"] not in ("P0", "P1") or not any(l["gapb"]): continue
        g = l["gapb"].index(True); left = l["words"][:g]
        if left: at[i] = len(segs); segs.append(dict(words=left, page=l["page"], lang=l["lang"], quire=l["quire"], ill=l["ill"]))
    tg = []
    for i, k in at.items():
        if len(segs[k]["words"]) < 2: continue
        nb = [at[j] for j in (i - 1, i + 1) if j in at and L[j]["page"] == L[i]["page"]]
        if nb: tg.append((k, nb))
    return segs, tg


def fmt(s): return f"{s['F']:+.3f} ({s['lo']:+.3f} to {s['hi']:+.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    outd.mkdir(parents=True, exist_ok=True)
    md = ["## T439d: is the word before a drawing gap sized to the room before it?\n",
          "F = -beta(start position of the left segment's last word) in a within-page OLS of its length on its start and on the mean "
          "left-segment width of the neighboring lines (T434b's statistic on the words before a drawing gap). 95% CIs from 1,000 page-cluster bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); segs, tg = segments(L); pages = [s["page"] for s in segs]; rnd = random.Random(SEED)
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}: {len(tg)} left segments with a neighbor, on {len({pages[k] for k, _ in tg})} pages\n",
               "| Text | Break rule | Segments | F (95% CI) |", "|---|---|---:|---|"]
        Fs = collections.defaultdict(list)
        for name, st in streams.items():
            for mode in ("greedy", "threshold", "fit"):
                r2 = random.Random(SEED + len(name))
                pw = B.fit_pour(segs, st, r2) if mode == "fit" else A.pour(segs, st, r2, mode)
                s = B.fstat(B.rows(pw, pages, tg), rnd); Fs[mode].append(s)
                md.append(f"| {name} poured | {mode} | {s['n']} | {fmt(s)} |")
        ot, of = Fs["threshold"][0], Fs["fit"][0]; M = (ot["F"] + of["F"]) / 2
        ok = of["lo"] > ot["hi"]; res[(v, "ctrl")] = (ok, M)
        md.append(f"\nControls ({v}, version 2, own words): fit CI lower {of['lo']:+.3f} vs threshold CI upper {ot['hi']:+.3f}: "
                  f"{'pass' if ok else 'FAIL'}. Own-word F: greedy {Fs['greedy'][0]['F']:+.3f}, threshold {ot['F']:+.3f}, fit {of['F']:+.3f}; bar M {M:+.3f}.\n")
        if phase == "controls" or not ok: continue
        words = [s["words"] for s in segs]; s = B.fstat(B.rows(words, pages, tg), rnd); res[(v, "V")] = s
        md += ["| Voynich | Subset | Segments | F (95% CI) |", "|---|---|---:|---|", f"| Voynich {v} | all | {s['n']} | {fmt(s)} |"]
        for nm, fl in (("A", lambda g: g["lang"] == "A"), ("B", lambda g: g["lang"] == "B"), ("herbal pages", lambda g: g["ill"] == "H"),
                       ("quire M", lambda g: g["quire"] == "M"), ("B outside quire M", lambda g: g["lang"] == "B" and g["quire"] != "M")):
            sub = [(k, nb) for k, nb in tg if fl(segs[k])]
            try: s2 = B.fstat(B.rows(words, pages, sub), rnd); md.append(f"| Voynich {v} | {nm} | {s2['n']} | {fmt(s2)} |")
            except (TypeError, IndexError, ZeroDivisionError): md.append(f"| Voynich {v} | {nm} | {len(sub)} | too few |")
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")][0] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "supported: the word before a drawing is sized to the room"
            elif all(res[(v, "V")]["hi"] < res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "refuted: no fit before a drawing"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t439d_controls.md" if phase == "controls" else "t439d.md")).write_text("\n".join(md)); print("\n".join(md))
