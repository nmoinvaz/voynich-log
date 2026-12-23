"""Recount of T072: cross-space information at clear and uncertain spaces in ZL3b."""
import argparse
import math
import random
import re
from collections import Counter
from pathlib import Path

D = 2000
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[^,>]+,.([A-Z])[a-z0-9]>\s*(.*)$")
PAGE = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*<!(.*)>")


def mi(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def load(path, braces="keep", types="P", compound=True, gap="end", strict=False, numbered=False, tags=False):
    """Return {language: (clear pairs, uncertain pairs, within-word glyph pairs)}."""
    glyph = GLYPH if compound else re.compile(r"@\d+;|.")
    out = {k: ([], [], []) for k in "AB"}
    lang = None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            continue
        page = PAGE.match(line)
        if page:
            found = re.search(r"\$L=([AB])", page[2])
            lang = found[1] if found else None
            continue
        locus = LOCUS.match(line)
        if not locus or lang is None or (types and locus[2] not in types):
            continue
        if numbered and not re.fullmatch(r"f\d+[rv]\d?", locus[1]):
            continue
        if gap == "end":
            text = re.sub(r"<[-~]>", "|", locus[3])
        else:
            text = locus[3].replace("<->", ".").replace("<~>", "")
        text = re.sub(r"<[^>]*>" if tags else r"<![^>]*>|<[%$]>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
        if not strict:
            text = text.replace("'", "")
        text = text.replace(" ", "")
        clear, unsure, within = out[lang]
        for chunk in text.split("|"):
            parts = re.split(r"([.,])", chunk)
            words = [glyph.findall(w) if readable(w, strict) else None for w in parts[::2]]
            for w in words:
                if w:
                    within.extend(zip(w, w[1:]))
            for left, mark, right in zip(words, parts[1::2], words[1:]):
                if left and right:
                    (clear if mark == "." else unsure).append((left[-1], right[0]))
    return out


def readable(word, strict):
    if strict:
        return re.fullmatch(r"[a-z]+", word) is not None
    return bool(word) and "?" not in word


def draws(pairs, n, seed, count=D):
    rng = random.Random(seed)
    observed, excess = [], []
    for _ in range(count):
        sample = rng.sample(pairs, n) if len(pairs) > n else pairs
        firsts = [b for _, b in sample]
        rng.shuffle(firsts)
        seen = mi(sample)
        observed.append(seen)
        excess.append(seen - mi(list(zip([a for a, _ in sample], firsts))))
    return observed, excess


def variance(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / (len(values) - 1)


def measure(data, seed=1417, count=D):
    out = {}
    for lang, (clear, unsure, within) in data.items():
        n = min(len(clear), len(unsure))
        base = mi(within)
        res = {"clear_total": len(clear), "uncertain_total": len(unsure), "n": n, "within": base}
        for i, (name, pairs) in enumerate((("clear", clear), ("uncertain", unsure))):
            observed, excess = draws(pairs, n, seed + 10 * i + (lang == "B"), count)
            vs = variance(observed) if len(pairs) > n else 0.0
            vp = max(variance(excess) - vs, 0.0)
            mean = sum(excess) / count
            res[name] = {"excess": mean, "R": mean / base, "vs": vs, "vp": vp,
                         "se": math.sqrt((vs + vp) / count)}
        res["ratio"] = res["uncertain"]["R"] / res["clear"]["R"]
        out[lang] = res
    return out


def show(tag, result):
    for lang, r in result.items():
        print(f"{tag} {lang}: clear {r['clear_total']} uncertain {r['uncertain_total']} n {r['n']} "
              f"within {r['within']:.4f} ratio {r['ratio']:.3f}")
        for name in ("clear", "uncertain"):
            g = r[name]
            print(f"  {name}: excess {g['excess']:+.4f} R {g['R']:.4f} se {g['se']:.5f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    args = ap.parse_args()
    for braces in ("keep", "delete"):
        show(braces, measure(load(args.ivtff, braces)))
