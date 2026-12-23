"""Independent recount of T651: q above ch in GC2a.  usage: t1198_recount.py DL OUT [--set key=value]"""
import itertools
import json
import os
import re
import sys
from fractions import Fraction
from math import factorial, prod

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "GC": "GC2a-n.txt"}
# Judged conventions, the reviewed code's. FIRST holds the values used before reading it.
CONV = {"pages": "AB", "read": "az", "alt": "first", "tilde": "join", "roles": "surviving",
        "folio": "rv", "start": "mark+at", "end": "ignore", "lost_start": "merge", "agree": "retained"}
FIRST = {"folio": "any", "tilde": "split", "start": "mark", "end": "close", "lost_start": "keep", "agree": "all"}
PAIRS = (("q", "ch"), ("o", "q"), ("d", "q"))
LOCUS = re.compile(r"<(f[^.>]+)\.(\d+),(.)(..)[^>]*>\s*(.*)")
GLYPH = re.compile(r"ch|sh|cth|ckh|cph|cfh|.")


def below_normal():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
            raise OSError("could not lower priority")


def gc_table():
    path = os.path.join(os.path.dirname(__file__), "..", "results", "t442", "t442b_tables.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["GC"]


def words_of(text, conv):
    text = text.replace("<->", ".")
    if conv["tilde"] == "split":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    pick = 1 if conv["alt"] == "first" else 2
    text = re.sub(r"\[([^:\]]*):([^:\]]*)[^\]]*\]", lambda m: m.group(pick), text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def render(word, table, conv):
    """EVA form of a word, or None if unreadable."""
    if table is None:
        if conv["read"] == "apostrophe":
            word = word.replace("'", "")
        if conv["read"] == "noq":
            return None if "?" in word or "@" in word else word
        return word if re.fullmatch(r"[a-z]+", word) else None
    if "@" in word:
        return None
    out = [table.get(c, "?") for c in word]
    return None if any("?" in u for u in out) else "".join(out)


def load(dl, name, conv):
    """Paragraphs as lists of lines; a line is (page, locus, file line, first glyph, promoted)."""
    table = gc_table() if name == "GC" else None
    paras, current, lang, page_seen, pending = [], None, None, None, False
    with open(os.path.join(dl, "ivtff", FILES[name]), encoding="latin-1") as fh:
        for number, raw in enumerate(fh, 1):
            if raw.startswith("#"):
                continue
            head = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", raw)
            if head:
                page_seen, current, pending = head.group(1), None, False
                found = re.search(r"\$L=(\w)", head.group(2) or "")
                lang = found.group(1) if found else None
                continue
            m = LOCUS.match(raw)
            if not m or not m.group(4).startswith("P"):
                continue
            page, locus, text = m.group(1), int(m.group(2)), m.group(5)
            assert page == page_seen, (name, number)
            if conv["pages"] == "AB" and lang not in ("A", "B"):
                continue
            if conv["folio"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            start = "<%>" in text or (conv["start"] == "mark+at" and m.group(3) == "@")
            opening, promoted = None, False
            for position, word in enumerate(words_of(text, conv)):
                eva = render(word, table, conv)
                if eva:
                    opening, promoted = GLYPH.match(eva).group(), position > 0
                    break
            if opening is None and conv["lost_start"] == "merge":
                start = False
            if start or pending or (current is None and conv["end"] == "ignore" and opening):
                pending = False
                current = []
                paras.append(current)
            if current is not None:
                current.append((page, locus, number, opening, promoted))
                if "<$>" in text and conv["end"] == "close":
                    current = None
    return [p for p in paras if any(line[3] for line in p)]


def classes(opening, pair):
    return opening if opening in pair else "-"


def sequences(paras, pair, conv):
    """Per paragraph: the class of each readable line and the indices that may move."""
    out = []
    for para in paras:
        if conv["roles"] == "surviving":
            seq = [classes(line[3], pair) for line in para if line[3]]
            movable = list(range(2, len(seq) - 1))
        else:
            keep = [i for i, line in enumerate(para) if line[3]]
            seq = [classes(para[i][3], pair) for i in keep]
            movable = [j for j, i in enumerate(keep) if 2 <= i < len(para) - 1]
        out.append((seq, movable))
    return out


def joint(seq, movable, above, below):
    """Distinct orders of the movable classes, counted by (forward, reverse)."""
    kinds = sorted({seq[i] for i in movable})
    start = tuple(sum(seq[i] == k for i in movable) for k in kinds)
    movable = set(movable)
    states = {(start, None, 0, 0): 1}
    for i in range(len(seq)):
        nxt = {}
        for (left, prev, f, r), count in states.items():
            if i in movable:
                choices = [(k, left[:j] + (left[j] - 1,) + left[j + 1:])
                           for j, k in enumerate(kinds) if left[j]]
            else:
                choices = [(seq[i], left)]
            for k, rest in choices:
                key = (rest, k, f + (prev == above and k == below), r + (prev == below and k == above))
                nxt[key] = nxt.get(key, 0) + count
        states = nxt
    dist = {}
    for (_, _, f, r), count in states.items():
        dist[f, r] = dist.get((f, r), 0) + count
    return dist


def convolve(polys):
    total = {0: 1}
    for poly in polys:
        nxt = {}
        for a, x in total.items():
            for b, y in poly.items():
                nxt[a + b] = nxt.get(a + b, 0) + x * y
        total = nxt
    return total


def tail(polys, observed):
    total = convolve(polys)
    return Fraction(sum(v for k, v in total.items() if k >= observed), sum(total.values()))


def neighbors(seq, above, below, lag):
    pairs = list(zip(seq, seq[lag:]))
    return (sum(a == above and b == below for a, b in pairs),
            sum(a == below and b == above for a, b in pairs), len(pairs))


def measure(paras, pair, conv):
    above, below = pair
    seqs = sequences(paras, pair, conv)
    row = {"paragraphs": len(paras), "above": above, "below": below}
    for lag in (1, 2, 3):
        f, r, n = (sum(x) for x in zip(*(neighbors(s, above, below, lag) for s, _ in seqs)))
        if lag == 1:
            row["F"], row["R"] = f, r
        row[f"D{lag}"], row[f"pairs{lag}"], row[f"rate{lag}"] = f - r, n, f"{(f - r) / n:.7f}"
    forward, oriented = [], []
    for seq, movable in seqs:
        dist = joint(seq, movable, above, below)
        assert not movable or sum(dist.values()) == factorial(len(movable)) // prod(
            factorial(sum(seq[i] == k for i in movable)) for k in {seq[i] for i in movable})
        f, r, _ = neighbors(seq, above, below, 1)
        free, held = {}, {}
        for (a, b), count in dist.items():
            free[a] = free.get(a, 0) + count
            if a + b == f + r:
                held[a] = held.get(a, 0) + count
        forward.append(free)
        oriented.append(held)
    for key, polys in (("p_forward", forward), ("p_orientation", oriented)):
        row[key] = f"{float(tail(polys, row['F'])):.8g}"
    return row


def lines_by_key(paras):
    return {(line[0], line[1]): line for para in paras for line in para}


def agreement(loaded, unpaged, conv):
    """ZL paragraphs on whose lines all three readings have the same q, ch or other class."""
    others = [lines_by_key(unpaged[n]) for n in ("IT", "GC")]
    kept, tally, dropped = [], {"all": 0, "missing": 0, "different": 0}, []
    for para in loaded["ZL"]:
        tally["all"] += 1
        missing = different = None
        for line in para:
            if conv["agree"] == "retained" and not line[3]:
                continue
            found = [line] + [o.get((line[0], line[1])) for o in others]
            if any(x is None or x[3] is None for x in found):
                missing = missing or line
            elif len({classes(x[3], ("q", "ch")) for x in found}) > 1:
                different = different or line
        if missing:
            tally["missing"] += 1
            dropped.append(("missing", missing[0], missing[1], missing[2]))
        elif different:
            tally["different"] += 1
            dropped.append(("different", different[0], different[1], different[2]))
        else:
            kept.append(para)
    tally["dropped"], tally["kept"] = tally["missing"] + tally["different"], len(kept)
    return kept, tally, dropped


def promotions(paras, conv):
    counts = {"neither": 0, "upper": 0, "lower": 0, "both": 0}
    for para in paras:
        lines = [line for line in para if line[3]]
        for a, b in zip(lines, lines[1:]):
            if a[3] == "q" and b[3] == "ch":
                key = "both" if a[4] and b[4] else "upper" if a[4] else "lower" if b[4] else "neither"
                counts[key] += 1
    return counts


def forward_cases(paras, name):
    """Each q-above-ch adjacency, by file and line of the upper line."""
    out = []
    for para in paras:
        lines = [line for line in para if line[3]]
        out += [f"{FILES[name]}:{a[2]}" for a, b in zip(lines, lines[1:]) if a[3] == "q" and b[3] == "ch"]
    return out


def recount(dl, conv):
    loaded = {n: load(dl, n, conv) for n in FILES}
    every = {n: load(dl, n, dict(conv, pages="all")) for n in FILES}
    kept, tally, dropped = agreement(loaded, every, conv)
    rows = {}
    for label, paras in (("ZL3b", loaded["ZL"]), ("GC2a", loaded["GC"]), ("ZL-agree", kept)):
        for pair in PAIRS:
            rows[f"{label} {pair[0]}>{pair[1]}"] = measure(paras, pair, conv)
    return {"convention": conv, "rows": rows, "agreement": tally,
            "promotions": promotions(loaded["GC"], conv),
            "dropped": dropped, "gc_forward": forward_cases(loaded["GC"], "GC")}


def brute_check():
    """The counting recursion against enumeration of every permutation."""
    tried = 0
    for n in range(1, 8):
        for seq in itertools.product("qc-", repeat=n):
            movable = list(range(2, n - 1))
            seen = set()
            for order in itertools.permutations(seq[i] for i in movable):
                full = list(seq)
                for i, k in zip(movable, order):
                    full[i] = k
                seen.add(tuple(full))
            want = {}
            for full in seen:
                f, r, _ = neighbors(full, "q", "c", 1)
                want[f, r] = want.get((f, r), 0) + 1
            assert joint(list(seq), movable, "q", "c") == want, seq
            tried += 1
    return tried


def main(argv):
    below_normal()
    conv = dict(CONV)
    for item in argv[2:]:
        if item != "--set":
            key, value = item.split("=")
            assert key in conv, key
            conv[key] = value
    dl, out = argv[0], argv[1]
    result = recount(dl, conv)
    result["brute_force_sequences"] = brute_check()
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "counts.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for label, row in result["rows"].items():
        print(label, {k: row[k] for k in ("paragraphs", "F", "R", "D1", "D2", "D3", "p_forward", "p_orientation")})
    print(result["agreement"], result["promotions"])


if __name__ == "__main__":
    main(sys.argv[1:])
