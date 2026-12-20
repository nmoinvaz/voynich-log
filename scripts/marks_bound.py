"""Any rule that turns (base sign, marks) into one fixed letter is a lookup table.
A lookup table keeps next-unit predictability. Compare the Voynich read as base+marks units
with real alphabetic texts, using a low estimate (plug-in) and a high one (held-out)."""
import math
import re
import sys
from collections import Counter

sys.path.insert(0, sys.argv[2])
import fold                                      # paragraph-text parser from the fold test

R, W = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
N = 80000


def h2_plugin(u):
    big = Counter(zip(u, u[1:])); one = Counter(u[:-1]); n = len(u) - 1
    return -sum(c / n * math.log2(c / one[a]) for (a, b), c in big.items())


def h2_heldout(u, k=0.5):
    cut = int(len(u) * 0.8); tr, te = u[:cut], u[cut:]
    V = len(set(u)); big = Counter(zip(tr, tr[1:])); one = Counter(tr[:-1])
    return -sum(math.log2((big[(a, b)] + k) / (one[a] + k * V)) for a, b in zip(te, te[1:])) / (len(te) - 1)


def voynich_units(mode):
    out = []
    for page in fold.voynich():
        for line in page:
            for w in line:
                if not w:
                    continue
                toks = w                                  # glyph tokens, benches already whole
                out.extend(compose(toks, mode))
    return out[:N]


def compose(t, mode):
    """Group marks with a base sign. i-runs sit before n/r/l/m; e-runs go left or right."""
    units, pend_i, pend_e = [], 0, 0
    for g in t:
        if g == "i" and mode in ("i", "i+e_right", "i+e_left", "roman"):
            pend_i += 1; continue
        if g == "e" and mode in ("e_right", "i+e_right"):
            pend_e += 1; continue
        if g == "e" and mode in ("e_left", "i+e_left", "roman") and units:
            units[-1] = units[-1] + "e"; continue
        units.append(("i" * pend_i) + ("e" * pend_e) + g); pend_i = pend_e = 0
    if pend_i or pend_e:
        units.append("i" * pend_i + "e" * pend_e)
    return units


def letters(path, keep):
    t = open(path, encoding="utf-8").read()
    return [c for c in t if c in keep][:N]


if __name__ == "__main__":
    rows = [("Voynich, plain EVA signs (benches whole)", voynich_units("none")),
            ("Voynich, i-runs as marks on the next sign", voynich_units("i")),
            ("Voynich, e-runs as marks on the next sign", voynich_units("e_right")),
            ("Voynich, e-runs as marks on the previous sign", voynich_units("e_left")),
            ("Voynich, i-runs before + e-runs after (Roman layout)", voynich_units("roman")),
            ("Voynich, i-runs and e-runs both on the next sign", voynich_units("i+e_right")),
            ("Latin (Macer, control plaintext)", letters(W + "plain_lat.txt", set("abcdefghilmnopqrstuxyz"))),
            ("Greek (Dioscorides)", letters(W + "plain_grc.txt", set("αβγδεζηθικλμνξοπρστυφχψω"))),
            ("Hebrew (Psalms)", letters(W + "plain_heb.txt", set("אבגדהוזחטיכלמנסעפצקרשת")))]
    print("| Stream | Units | Types | Next-unit bits, low estimate | High estimate |")
    print("|---|---:|---:|---:|---:|")
    for name, u in rows:
        print(f"| {name} | {len(u):,} | {len(set(u))} | {h2_plugin(u):.2f} | {h2_heldout(u):.2f} |")
