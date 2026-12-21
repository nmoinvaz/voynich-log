"""T441a: can a newly designed script for a spoken language lock signs to word ends as the Voynich does, with a word-sized vocabulary?

Scribe's process tested: one person designs signs for a language never written before (Mesrop's Armenian, Sejong's Hangul 1443 with
initial, medial and final slots, Sequoyah's Cherokee syllabary 1821, missionary alphabets) and writes running text in it. T402 put
79 alphabetic texts on the end lock and none reached the Voynich; it left out every non-alphabetic script. This fills that gap.
Measures (both key-free):
  MF  = T402's end lock: mean P(word-final | last symbol) over words of 2+ symbols, in windows of 150 such words (200 windows).
  TPK = distinct units in a window of 10,000 consecutive units (mean of 20 windows): how many different "words" the text uses.
Panel: Korean words (eojeol) in jamo, two ways: as designed (the 1446 Hunminjeongeum writes finals with the initial letters, so a
final consonant is the same letter as the initial) and as Unicode positional jamo (final consonants their own signs); Korean
syllable blocks as units, both ways; Cherokee words in syllabary signs; Vietnamese syllables (de Rhodes' alphabet, tone marks kept
as their own symbols); Esperanto (a designed language and spelling); Coptic and Armenian (adapted alphabets).
Competing mechanisms: a cipher of a written natural language (T402: 0 of 79 alphabets reach) and Timm's generator (MF .710).
Falsifier: if no designed script reaches the Voynich (rule below), a designed script for a spoken language does not explain the
end lock; if one does, the end lock no longer argues against a new script.
Rule, fixed before running. V = the lower of the ZL A and ZL B MF; T = the lower of the ZL A and ZL B TPK.
  Sanity control (phase "controls"): Korean blocks with positional finals must have MF >= Korean blocks as designed + .03, and
  Korean words with positional finals MF >= Korean words as designed + .03 (the measure sees final-only signs). If either fails:
  control-failed, the Voynich is not scored.
  A text "reaches" if MF >= V and TPK >= .75 T. Verdict "a designed script reaches" if any panel text reaches; "none reaches" if
  none does. IT2a must give the same verdict with its own V and T; else undecided.
Usage: t441a_designed_scripts.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import random, statistics, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t402_end_lock import mf  # noqa: E402

N, REPS, SEED, TOKW, TREPS = 150, 200, 441, 10000, 20


def windows(ws, rnd):
    ws = [w for w in ws if len(w) >= 2]
    return statistics.mean(mf(ws[i:i + N]) for i in (rnd.randrange(len(ws) - N) for _ in range(REPS)))


def tpk(units, rnd):
    if len(units) < TOKW: return None
    return statistics.mean(len(set(units[i:i + TOKW])) for i in (rnd.randrange(len(units) - TOKW + 1) for _ in range(TREPS)))


def jamo(ch, positional):
    """One Hangul syllable as letters. As designed: finals are the initial letters; double finals are two letters."""
    out = []
    for j in unicodedata.normalize("NFD", ch):
        nm = unicodedata.name(j, "")
        if not nm.startswith("HANGUL"): continue
        role, letter = nm.split()[1], nm.split()[2]
        if positional: out.append(role[:4] + ":" + letter)
        else: out += letter.split("-")
    return tuple(out)


def korean(bib, positional, blocks):
    out = []
    for w in bible_u(bib, "Korean"):
        syl = [jamo(c, positional) for c in w if "\uac00" <= c <= "\ud7a3"]
        if not syl: continue
        if blocks: out += [s for s in syl if s]
        else: out.append(tuple(x for s in syl for x in s))
    return out


def vietnamese(bib):
    out = []
    for w in bible_u(bib, "Vietnamese"):
        t = tuple(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c)[0] in "LM")
        if t: out.append(t)
    return out


def plain(bib, name): return [x for x in (norm(w) for w in bible_u(bib, name)) if x]


def measure(ws, rnd): return windows(ws, rnd), tpk(ws, rnd)


if __name__ == "__main__":
    repo, bib, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]), sys.argv[6]
    rnd = random.Random(SEED)
    panel = {"Korean words, as designed": korean(bib, False, False), "Korean words, positional final jamo": korean(bib, True, False),
             "Korean syllable blocks, as designed": korean(bib, False, True), "Korean syllable blocks, positional final jamo": korean(bib, True, True),
             "Cherokee words, syllabary": plain(bib, "Cherokee-NT"), "Vietnamese syllables, tones as symbols": vietnamese(bib),
             "Esperanto": plain(bib, "Esperanto"), "Coptic NT": plain(bib, "Coptic-NT"), "Armenian (part)": plain(bib, "Armenian-PART")}
    res = {k: measure(v, rnd) for k, v in panel.items()}
    s1 = res["Korean syllable blocks, positional final jamo"][0] - res["Korean syllable blocks, as designed"][0]
    s2 = res["Korean words, positional final jamo"][0] - res["Korean words, as designed"][0]
    ok = s1 >= .03 and s2 >= .03
    fmt = lambda x: "-" if x is None else f"{x:,.0f}"
    md = ["## T441a: designed scripts on the end lock and vocabulary size\n",
          f"MF = end lock (T402), windows of {N} words of 2+ symbols, {REPS} windows. TPK = distinct units per {TOKW:,} consecutive units "
          f"({TREPS} windows).\n", "| Text | Units | Symbols per unit | MF | TPK |", "|---|---:|---:|---:|---:|"]
    for k, v in panel.items():
        md.append(f"| {k} | {len(v):,} | {statistics.mean(map(len, v)):.2f} | {res[k][0]:.3f} | {fmt(res[k][1])} |")
    md.append(f"\nSanity: positional finals raise MF by {s1:+.3f} (blocks) and {s2:+.3f} (words); bar +.03 each: {'pass' if ok else 'FAIL'}.\n")
    if phase == "score" and ok:
        voy = {}
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]; voy[(k, lg)] = (len(ws), measure(ws, rnd))
        md += ["| Voynich | Units | MF | TPK |", "|---|---:|---:|---:|"]
        md += [f"| {k} {lg} | {n:,} | {m:.3f} | {fmt(t)} |" for (k, lg), (n, (m, t)) in voy.items()]
        verdicts = {}
        for k in ("ZL", "IT2a"):
            V = min(voy[(k, "A")][1][0], voy[(k, "B")][1][0]); T = min(x for x in (voy[(k, "A")][1][1], voy[(k, "B")][1][1]) if x)
            reach = [n for n, (m, t) in res.items() if m >= V and t is not None and t >= .75 * T]
            verdicts[k] = "a designed script reaches" if reach else "none reaches"
            md.append(f"\n{k}: V = {V:.3f}, T = {T:,.0f} (bar .75 T = {.75 * T:,.0f}). Reaching: {', '.join(reach) or 'none'}. {verdicts[k]}.")
        md.append(f"\nVerdict: {verdicts['ZL'] if verdicts['ZL'] == verdicts['IT2a'] else 'undecided (ZL and IT2a differ)'}.")
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
