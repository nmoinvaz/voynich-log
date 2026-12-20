"""Does the absence of marks mean 'recite on one pitch'? Exploratory, rule fixed before running
(2026-12-17).

Chant books leave recited syllables without notes; only movement is notated, mostly at the start
(intonation) and end (cadence) of a phrase. If Voynich marks were melodic signs, unmarked words would
be recitation, and two things follow:
  S1 runs: unmarked words cluster. Ratio of neighboring pairs in the same state (both marked or
  both unmarked) to the number expected if words were shuffled within their line.
  S2 edges: the marked share at the first and last word of a line over the marked share inside it.
Control, chant (Cantus Volpiano, first 600,000 sung words' worth of chants): a sung word is
unmarked when all its notes equal the previous note (pure recitation); a phrase is the stretch
between barlines.
Voynich: lines of paragraph text (ZL), Currier A and B. Mark classes, all scored: i, e, i or e,
gallows (k t p f and their benched forms), benches (ch sh and benched gallows).
Rule: a class fits only if, in both A and B, S1 >= 1 + half of chant's excess over 1 and S2 > 1.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402

GALLOWS = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
BENCH = {"ch", "sh", "cth", "ckh", "cph", "cfh"}
CLASSES = {"i": lambda t: "i" in t, "e": lambda t: "e" in t, "i or e": lambda t: "i" in t or "e" in t,
           "gallows": lambda t: bool(GALLOWS & set(t)), "bench": lambda t: bool(BENCH & set(t))}


def voynich_lines():
    lang, out = {}, {"A": [], "B": []}
    for raw in open(rs.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        words = [w for w in t.split(".") if w]
        if len(words) >= 3 and all(re.fullmatch(r"[a-z]+", w) for w in words):
            out[lang[m[1]]].append([sc.TOK.findall(w) for w in words])
    return out


def chant_phrases(limit=600_000):
    phrases, n = [], 0
    for r in ds.chants():
        v = r["volpiano"]
        if not v:
            continue
        v = re.sub(r"[^9a-sA-S34567-]|[iI]", "", v.replace("1", "", 1))
        prev = None
        for ph in re.split(r"[34567]+", v):
            states = []
            for word in re.split(r"-{3,}", ph):
                notes = [c.lower() for c in word if c != "-"]
                if not notes:
                    continue
                states.append(not (prev is not None and all(x == prev for x in notes)))
                prev = notes[-1]
            if len(states) >= 3:
                phrases.append(states); n += len(states)
        if n >= limit:
            break
    return phrases


def scores(lines):
    """lines: lists of booleans (True = marked)."""
    obs = exp = 0.0
    edge_m = edge_n = mid_m = mid_n = 0
    for s in lines:
        n, m = len(s), sum(s)
        u = n - m
        obs += sum(a == b for a, b in zip(s, s[1:]))
        exp += (n - 1) * (m * (m - 1) + u * (u - 1)) / (n * (n - 1))
        edge_m += s[0] + s[-1]; edge_n += 2
        mid_m += sum(s[1:-1]); mid_n += n - 2
    share = (edge_m + mid_m) / (edge_n + mid_n)
    return obs / exp, (edge_m / edge_n) / (mid_m / mid_n) if mid_m else float("inf"), share


if __name__ == "__main__":
    ch = chant_phrases()
    c1, c2, cs = scores(ch)
    bar = 1 + (c1 - 1) / 2
    print(f"Chant control: {len(ch):,} phrases, marked share {cs:.0%}, runs S1 {c1:.2f}, edges S2 {c2:.2f}")
    print(f"Bar: S1 >= {bar:.2f} and S2 > 1, in both A and B\n")
    print("| Mark class | A: marked share | A: runs S1 | A: edges S2 | B: marked share | B: runs S1 | B: edges S2 | Fits |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    vl = voynich_lines()
    for name, f in CLASSES.items():
        res = {L: scores([[f(w) for w in line] for line in vl[L]]) for L in "AB"}
        fits = all(res[L][0] >= bar and res[L][1] > 1 for L in "AB")
        print(f"| {name} | " + " | ".join(f"{res[L][2]:.0%} | {res[L][0]:.2f} | {res[L][1]:.2f}" for L in "AB")
              + f" | {'yes' if fits else 'no'} |")
    print(f"\nVoynich lines: A {len(vl['A']):,}, B {len(vl['B']):,}")
