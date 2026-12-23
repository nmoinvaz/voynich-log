"""T1597 blind pass: T123 counts and kept shares under the plan's B1-B9."""
import collections
import csv
import ctypes
import json
import math
import random
import sys

GENRES = ("genre_h", "genre_a", "genre_r")


def below_normal():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def text_words(text):
    words, barred = [], []
    bar = False
    for tok in text.split():
        if tok == "|":
            bar = True
            continue
        w = "".join(c for c in tok.lower() if "a" <= c <= "z")
        if not w:
            continue
        words.append(w)
        barred.append(bar)
        bar = False
    return words, barred


def melody_words(vol):
    return sum(1 for g in vol.split("---") if g.strip("-") and g.strip("-") not in ("1", "3", "4"))


def mutual_info(pairs):
    n = len(pairs)
    joint = collections.Counter(pairs)
    left = collections.Counter(a for a, _ in pairs)
    right = collections.Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def excess(pairs, shuffles=5):
    xs = [a for a, _ in pairs]
    ys = [b for _, b in pairs]
    base = 0.0
    for s in range(shuffles):
        z = ys[:]
        random.Random(s).shuffle(z)
        base += mutual_info(list(zip(xs, z)))
    return mutual_info(pairs) - base / shuffles


def main():
    below_normal()
    csv.field_size_limit(10 ** 7)
    across = collections.defaultdict(list)
    within = collections.defaultdict(list)
    aligned = collections.Counter()
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            text, vol = r["full_text_manuscript"], r["volpiano"]
            if not (text and vol):
                continue
            words, barred = text_words(text)
            if not words or len(words) != melody_words(vol):
                continue
            g = r["genre_id"]
            for key in (g, "all") if g in GENRES else ("all",):
                aligned[key] += 1
                for i in range(1, len(words)):
                    pair = (words[i - 1][-1], words[i][0])
                    (across if barred[i] else within)[key].append(pair)
    out = {}
    for key in GENRES + ("all",):
        a, w = across[key], within[key]
        sample = random.Random(1).sample(w, len(a)) if len(a) <= len(w) else w
        row = {"chants": aligned[key], "across": len(a), "within": len(w)}
        if a:
            ea, ew = excess(a), excess(sample)
            row.update(excess_across=ea, excess_within=ew, kept=100 * ea / ew if ew else None)
        out[key] = row
    print(json.dumps(out, indent=1, sort_keys=True))


main()
