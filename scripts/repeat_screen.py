"""Key-free brute force over candidate languages, fixed before any result was seen (2026-12-17).

If each Voynich word stands for one plaintext unit (a whole word, a letter, a random 1-2 letter
chunk as in Naibbe, or a fixed 2- or 3-letter chunk), the same Voynich word comes twice in a row
only when the same plaintext unit does. No key changes that. Homophones only lower it.
Measure: same-unit rate at lag 1 and lag 2, divided by the rate after shuffling each
300-unit page. Units: up to 60,000 per text.
Pass rule: lag1 >= 0.85 * Voynich lag1 and lag2 >= 0.85 * Voynich lag2, using the lower of
Currier A and B. Survivors would go to the S68 solver; failures leave that pairing excluded.
"""
import html
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

REPO, BIBLES = Path(sys.argv[1]), Path(sys.argv[2])
LIMIT, PAGE = 60000, 300


def ratios(units, lags=(1, 2)):
    obs, exp = Counter(), Counter()
    for i in range(0, len(units) - PAGE + 1, PAGE):
        s = units[i:i + PAGE]; c = Counter(s); n = len(s)
        p = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        for k in lags:
            obs[k] += sum(s[j] == s[j + k] for j in range(n - k)); exp[k] += p * (n - k)
    return tuple(obs[k] / exp[k] if exp[k] else float("nan") for k in lags)


def graphemes(word):
    out = []
    for ch in word:
        if out and unicodedata.category(ch).startswith("M"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def bible_words(path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        t = html.unescape(seg).casefold()
        words.extend(w for w in re.findall(r"[^\W\d_]+", t))
        if len(words) > 4 * LIMIT:
            break
    return words


def schemes(words, seed=11):
    rng = random.Random(seed)
    g = [x for w in words for x in graphemes(w)]
    c12, i = [], 0
    while i < len(g):
        k = 1 if rng.random() < 0.5 or i + 1 == len(g) else 2
        c12.append("".join(g[i:i + k])); i += k
    return {"word": words[:LIMIT], "letter": g[:LIMIT], "chunk 1-2": c12[:LIMIT],
            "chunk 2": ["".join(g[j:j + 2]) for j in range(0, len(g) - 1, 2)][:LIMIT],
            "chunk 3": ["".join(g[j:j + 3]) for j in range(0, len(g) - 2, 3)][:LIMIT]}


def voynich_by_language():
    """Paragraph words of ZL, split by the Currier language in each page header."""
    lang, out = {}, {"A": [], "B": []}
    for raw in open(REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        out[lang[m[1]]].extend(w for w in t.split(".") if re.fullmatch(r"[a-z]+", w))
    return out


if __name__ == "__main__":
    vy = voynich_by_language()
    ref = {f"Voynich {L}": ratios(u) for L, u in vy.items()}
    timm = [w for l in open(REPO / "voynich_phase6/data/timm_generated_text.txt") for w in l.split()]
    ref["Timm generator (no message)"] = ratios(timm)
    V1 = min(ref["Voynich A"][0], ref["Voynich B"][0]); V2 = min(ref["Voynich A"][1], ref["Voynich B"][1])
    print("| Reference | Units | Lag 1 | Lag 2 |\n|---|---:|---:|---:|")
    for k, (a, b) in ref.items():
        n = len(vy[k[-1]]) if k.startswith("Voynich") else len(timm)
        print(f"| {k} | {n:,} | {a:.2f} | {b:.2f} |")
    print(f"\nPass bar: lag 1 >= {0.85 * V1:.2f} and lag 2 >= {0.85 * V2:.2f}\n")
    rows = []
    for path in sorted(BIBLES.glob("*.xml")):
        words = bible_words(path)
        for scheme, units in schemes(words).items():
            if len(units) < 5 * PAGE:
                continue
            a, b = ratios(units)
            rows.append((a, b, path.stem, scheme, len(units)))
    rows.sort(reverse=True)
    passed = [r for r in rows if r[0] >= 0.85 * V1 and r[1] >= 0.85 * V2]
    print(f"{len(rows)} language x scheme pairs from {len({r[2] for r in rows})} languages; {len(passed)} pass")
    print("\n| Rank | Language | One Voynich word = | Units | Lag 1 | Lag 2 | Pass |\n|---:|---|---|---:|---:|---:|---|")
    for i, (a, b, lang, scheme, n) in enumerate(rows[:25], 1):
        print(f"| {i} | {lang} | {scheme} | {n:,} | {a:.2f} | {b:.2f} | {'yes' if (a, b, lang, scheme, n) in passed else 'no'} |")
    by = {}
    for a, b, lang, scheme, n in rows:
        by.setdefault(scheme, []).append(a)
    print("\n| Scheme | Pairs | Median lag 1 | Max lag 1 |\n|---|---:|---:|---:|")
    for s, v in by.items():
        v.sort(); print(f"| {s} | {len(v)} | {v[len(v) // 2]:.2f} | {v[-1]:.2f} |")
    with open(sys.argv[3] + "/repeat_screen_all.tsv", "w") as f:
        f.write("language\tscheme\tunits\tlag1\tlag2\tpass\n")
        for a, b, lang, scheme, n in rows:
            f.write(f"{lang}\t{scheme}\t{n}\t{a:.4f}\t{b:.4f}\t{(a, b, lang, scheme, n) in passed}\n")
