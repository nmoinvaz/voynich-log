"""T441e: does a real Renaissance invented language, written as running text, lock word ends as the Voynich does?

Scribe's process tested: Dee and Kelley's Enochian (1584) is the one invented language of the period that survives as running
text, 19 "Keys" dictated word by word (Bowern & Lindemann 2021: made-up roots in English-like morphology and syntax). If an
inventor composing running text in his own language produces the Voynich's end lock, the lock no longer argues for a cipher.
Text: the Geoffrey James corrected Keys 1-19 (upper case, Y as I, U as V), from a 1992 lexicon file (research.md).
Measures: MF = T402's end lock (windows of 150 words of 2+ letters, 200 windows); MF_type over word types (T441c2).
Controls (phase "controls"): sanity of the sample size, with Latin and English Bible text cut to the same number of words:
Latin with word-final s written as its own symbol must rise by >= .03 over plain Latin (T402's sanity at this size), and the
English stretch must sit within .10 of T441c's English value (.419 at size A).
Rule, fixed before running: Enochian "reaches the Voynich" if MF >= V = .777 (T402, the lower ZL value); otherwise it "falls
short". Type level, descriptive: against the Voynich label types (.539-.547, T441c2).
Usage: t441e_enochian.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t402_end_lock import mf  # noqa: E402
from t441a_designed_scripts import windows  # noqa: E402

KEYS = "t441_enochian_keys/keys.md"
V, SEED = .777, 4415


def enochian(dl):
    L = (Path(dl) / KEYS).read_text(encoding="utf-8", errors="replace").splitlines()
    a = next(i for i, s in enumerate(L) if "The Corrected Enochian Keys" in s) + 2; b = next(i for i in range(a, len(L)) if L[i].startswith("====="))
    return [w.lower() for s in L[a:b] for w in re.findall(r"[A-Z]+", s)]


if __name__ == "__main__":
    bib, dl, outp, phase = Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    rnd = random.Random(SEED); en = enochian(dl); n = len(en)
    lat = [tuple(w) for w in norm(bible_u(bib, "Latin"))[:n]]; lat_s = [w[:-1] + ("S",) if w[-1] == "s" else w for w in lat]
    eng = [tuple(w) for w in bible_u(bib, "English")[:n]]
    m_lat, m_lats, m_eng = windows(lat, rnd), windows(lat_s, rnd), windows(eng, rnd)
    ok = m_lats - m_lat >= .03 and abs(m_eng - .419) <= .10
    md = ["## T441e: end lock of Enochian running text (Keys 1-19)\n", f"Enochian words: {n:,}, types {len(set(en)):,}.\n",
          "| Text | Words | MF | MF_type |", "|---|---:|---:|---:|",
          f"| Latin Bible, first {n:,} words | {n:,} | {m_lat:.3f} | {mf(sorted(set(lat))):.3f} |",
          f"| Same, final s as its own symbol | {n:,} | {m_lats:.3f} | - |", f"| English Bible (KJV), first {n:,} words | {n:,} | {m_eng:.3f} | {mf(sorted(set(eng))):.3f} |",
          "", f"Sanity: final-s lift {m_lats - m_lat:+.3f} (bar +.03); English {m_eng:.3f} vs .419 (within .10): {'pass' if ok else 'FAIL'}.\n"]
    if phase == "score" and ok:
        e = [tuple(w) for w in en]; m = windows(e, rnd); mt = mf(sorted(set(w for w in e if len(w) >= 2)))
        md += ["| Enochian | Words | MF | MF_type |", "|---|---:|---:|---:|", f"| Keys 1-19 | {n:,} | {m:.3f} | {mt:.3f} |",
               f"\nVerdict: Enochian {'reaches' if m >= V else 'falls short of'} the Voynich's end lock (V = {V}); type level {mt:.3f} against .539-.547 for Voynich label types."]
    elif phase == "score":
        md.append("Verdict: control-failed; Enochian was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
