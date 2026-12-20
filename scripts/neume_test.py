"""Is each Voynich glyph a neume (one sign for a group of notes) and each word a sung word?

Chant (Cantus volpiano) is cut into neumes; a neume becomes a sign by its shape (the up/down/same
steps inside it, as the written neume shows), since a script without a staff loses absolute pitch.
Primary comparison, fixed before running: neume shapes per sung word vs Voynich glyphs per word,
with Latin letters per word as the alternative. Six key-free fingerprints. Per fingerprint, Voynich
counts for the side it is closer to (log scale for counts and lengths); a fingerprint is dropped if
neumes and Latin differ by less than Voynich A and B differ from each other.
Verdict per Currier language: neume favored if at least 4 are usable and min(5, usable) lean neume, disfavored if <= 1 does, else undecided. Other neume codings are exploratory.
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402

PITCH = "9abcdefghjklmnopqrs"
CAP = 300_000


def sign(a, b):
    return "U" if b > a else "D" if b < a else "S"


def neume_words(rows, coding, unit="word"):
    out, prev = [], None
    for r in rows:
        v = r["volpiano"]
        if not v:
            continue
        v = re.sub(r"[34567]", "---", v.replace("1", "", 1))
        v = re.sub(r"[^9a-sA-S-]|[iI]", "", v).lower()
        for word in re.split(r"-{3,}", v):
            sylls = [s.strip("-") for s in word.split("--") if s.strip("-")]
            groups = [[n for n in s.split("-") if n] for s in sylls]
            if unit == "word":
                groups = [[n for g in groups for n in g]]
            for g in groups:
                toks = []
                for n in g:
                    p = [PITCH.index(c) for c in n]
                    shape = "".join(sign(a, b) for a, b in zip(p, p[1:])) or "."
                    if coding == "shape":
                        toks.append(shape)
                    elif coding == "shape+entry":
                        toks.append((sign(prev, p[0]) if prev is not None else "S") + ":" + shape)
                    else:
                        toks.append(n)
                    prev = p[-1]
                if toks:
                    out.append(toks)
        if len(out) >= CAP:
            break
    return out


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def prints(words):
    n_, m, _, _, _, h2, place, _ = sc.fingerprint(words)
    c = Counter(s for w in words for s in w); n = sum(c.values())
    keep = {s for s, v in c.items() if v / n >= 0.005}
    t = Counter((a, b) for w in words for a, b in zip(w, w[1:]) if a != b and a in keep and b in keep)
    both = sum(2 * min(t[a, b], t[b, a]) for a, b in t if a < b)
    return {"signs >=0.1%": sum(v / n >= 0.001 for v in c.values()),
            "top-5 share": sum(v for _, v in c.most_common(5)) / n,
            "signs per word": m, "next-sign bits": h2, "place info": place,
            "two-way pairs": both / (sum(t.values()) or 1)}


LOG = {"signs >=0.1%", "signs per word"}


def dist(a, b, k):
    return abs(math.log(a / b)) if k in LOG else abs(a - b)


def fmt(k, v):
    return f"{v:.0f}" if k == "signs >=0.1%" else f"{v:.2f}" if k in ("signs per word", "next-sign bits") else f"{v:.0%}"


if __name__ == "__main__":
    vy = rs.voynich_by_language(); rows = ds.chants()
    ref = {"Voynich A": prints([sc.TOK.findall(w) for w in vy["A"]]),
           "Voynich B": prints([sc.TOK.findall(w) for w in vy["B"]]),
           "Latin letters": prints([list(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")[:60_000]]),
           "Neume shapes / sung word (primary)": prints(neume_words(rows, "shape")),
           "Neume shapes / syllable": prints(neume_words(rows, "shape", "syllable")),
           "Neume shape+entry step / sung word": prints(neume_words(rows, "shape+entry")),
           "Neume with pitches / sung word": prints(neume_words(rows, "pitch")),
           "Chant pitches / sung word": prints(sc.melody_words(rows, "word")[:CAP])}
    keys = list(ref["Voynich A"])
    print("| Text | " + " | ".join(keys) + " |\n|---|" + "---:|" * len(keys))
    for name, f in ref.items():
        print(f"| {name} | " + " | ".join(fmt(k, f[k]) for k in keys) + " |")
    neu, lat = ref["Neume shapes / sung word (primary)"], ref["Latin letters"]
    print()
    for L in ("Voynich A", "Voynich B"):
        usable = [k for k in keys if dist(neu[k], lat[k], k) > dist(ref["Voynich A"][k], ref["Voynich B"][k], k)]
        lean = [k for k in usable if dist(ref[L][k], neu[k], k) < dist(ref[L][k], lat[k], k)]
        verdict = ("neume favored" if len(usable) >= 4 and len(lean) >= min(5, len(usable)) else
                   "neume disfavored" if len(lean) <= 1 else "undecided")
        print(f"{L}: usable {len(usable)} of {len(keys)} (dropped: {', '.join(k for k in keys if k not in usable) or 'none'}); "
              f"lean neume: {', '.join(lean) or 'none'}; verdict: {verdict}")
