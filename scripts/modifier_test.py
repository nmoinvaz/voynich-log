"""Which Voynich glyphs behave like modifiers (marks attached to a letter)? Rule fixed before running.

A modifier (Hindi vowel sign, Hebrew vowel point) can't begin a word. Feature: share of a symbol's
occurrences that start a word. The cutoff is fitted on Hindi, where Unicode marks the modifiers
(categories Mn, Mc), checked on Hebrew (morphhb, held out), then applied to the Voynich, both
as plain EVA letters (so the h of ch/sh can show up) and with benches as single glyphs.
Also shown: share at word end, to tell modifiers from end-of-word letter forms (like Hebrew finals).
"""
import html
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402

MIN_SHARE = 0.003


def features(words):
    tot, start, end = Counter(), Counter(), Counter()
    for w in words:
        for i, s in enumerate(w):
            tot[s] += 1; start[s] += i == 0; end[s] += i == len(w) - 1
    n = sum(tot.values())
    return {s: (start[s] / v, end[s] / v, v / n) for s, v in tot.items() if v / n >= MIN_SHARE}


def hindi():
    raw = (rs.BIBLES / "Hindi.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        for w in re.findall(r"[\w\u0900-\u097F]+", html.unescape(seg)):
            chars = [c for c in w if unicodedata.category(c)[0] in "LM"]
            if chars:
                words.append(chars)
    return words[:80_000]


def hebrew(zpath):
    words = []
    with zipfile.ZipFile(zpath) as z:
        for name in z.namelist():
            if name.endswith(("/Gen.xml", "/Exod.xml")):
                for w in re.findall(r"<w [^>]*>([^<]*)</w>", z.read(name).decode("utf-8")):
                    chars = [c for c in w.replace("/", "") if unicodedata.category(c) in ("Lo", "Mn", "Mc")]
                    if chars:
                        words.append(chars)
    return words


def truth(s):
    return unicodedata.category(s) in ("Mn", "Mc")


def fit_cutoff(feat):
    best = (0, 0)
    for cut in [x / 1000 for x in range(1, 300)]:
        acc = sum((f[0] < cut) == truth(s) for s, f in feat.items()) / len(feat)
        best = max(best, (acc, -cut))
    return -best[1], best[0]


def score(feat, cut):
    tp = sum(f[0] < cut and truth(s) for s, f in feat.items())
    fp = [s for s, f in feat.items() if f[0] < cut and not truth(s)]
    fn = sum(f[0] >= cut and truth(s) for s, f in feat.items())
    return tp, fp, fn


if __name__ == "__main__":
    hi = features(hindi())
    cut, acc = fit_cutoff(hi)
    tp, fp, fn = score(hi, cut)
    print(f"Hindi (fit): cutoff = starts a word in under {cut:.1%} of uses; accuracy {acc:.0%}; "
          f"marks found {tp}, missed {fn}; letters wrongly flagged: {' '.join(fp) or 'none'}")
    he = features(hebrew(Path(sys.argv[4]) / "oshb" / "oshb.zip"))
    tp, fp, fn = score(he, cut)
    acc = sum((f[0] < cut) == truth(s) for s, f in he.items()) / len(he)
    print(f"Hebrew (held out): accuracy {acc:.0%}; marks found {tp}, missed {fn}; "
          f"letters wrongly flagged: {' '.join(unicodedata.name(s).split()[-2] + ' ' + unicodedata.name(s).split()[-1] for s in fp) or 'none'}")
    vy = rs.voynich_by_language()
    for label, tok in (("EVA letters", list), ("benches as one glyph", sc.TOK.findall)):
        print(f"\nVoynich, {label}:\n| Glyph | Share of text | Starts a word | Ends a word | Modifier? |\n|---|---:|---:|---:|---|")
        feat = {L: features([tok(w) for w in vy[L]]) for L in "AB"}
        syms = sorted(set(feat["A"]) | set(feat["B"]), key=lambda s: -sum(feat[L].get(s, (0, 0, 0))[2] for L in "AB"))
        for s in syms:
            f = [feat[L].get(s) for L in "AB"]
            flag = all(x and x[0] < cut for x in f)
            kind = ("yes, inside words only" if all(x[1] < cut for x in f) else "yes, or end-of-word form") if flag else "no"
            cells = " | ".join(" / ".join(f"{x[i]:.0%}" if x else "-" for x in f) for i in (2, 0, 1))
            print(f"| {s} | {cells} | {kind} |")
