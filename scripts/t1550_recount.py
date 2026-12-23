"""T1550: recount of line-start repeats in chant staff lines and Voynich A/B.

Usage: t1550_recount.py DL
"""
import csv, json, random, re, sys
from collections import Counter
from pathlib import Path

DRAWS, SEED = 200, 1550
NOTES = {c: c.lower() for c in "89abcdefghjklmnopqrsABCDEFGHJKLMNOPQRS"} | {")": "8", "(": "9"}


def cantus(dl):
    csv.field_size_limit(10**8)
    units = []
    with open(dl / "cantus/csv/chant.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["volpiano"]:
                continue
            firsts = [next((NOTES[c] for c in s if c in NOTES), None) for s in re.split("7+", r["volpiano"])]
            firsts = [x for x in firsts if x]
            if len(firsts) >= 2:
                units.append(firsts)
    return units


def first_glyph(line, delete_braces):
    line = re.sub(r"<![^>]*>", "", line)
    line = re.sub(r"<[^>]*>", ".", line)
    if delete_braces:
        line = re.sub(r"\{[^}]*\}", "", line)
    else:
        line = re.sub(r"[{}]", "", line)
    line = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", line)
    for w in re.split(r"[.,\s]+", line):
        m = re.match(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.", w)
        if m:
            return m.group()


def voynich(dl, delete_braces):
    pages, lang = {}, {}
    for raw in open(dl / "ivtff/ZL3b-n.txt", encoding="latin-1"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            v = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = v.group(1) if v else None
            continue
        m = re.match(r"<(f\w+)\.\w+,[@+*=&~/!]P\w?(?:;\w)?>\s+(.*)", raw)
        if m:
            g = first_glyph(m.group(2), delete_braces)
            if g:
                pages.setdefault(m.group(1), []).append(g)
    return {L: [ls for p, ls in pages.items() if lang[p] == L and len(ls) >= 2] for L in "AB"}


def same(ls):
    return sum(a == b for a, b in zip(ls, ls[1:]))


def measure(units):
    pairs = sum(len(u) - 1 for u in units)
    hits = sum(same(u) for u in units)
    rnd = random.Random(SEED)
    work = [list(u) for u in units]
    totals = []
    for _ in range(DRAWS):
        t = 0
        for u in work:
            rnd.shuffle(u)
            t += same(u)
        totals.append(t)
    mean = sum(totals) / DRAWS
    var = sum((t - mean) ** 2 for t in totals) / (DRAWS - 1)
    exact = sum(sum(c * (c - 1) for c in Counter(u).values()) / len(u) for u in units)
    low = sum(t <= hits for t in totals)
    return {"units": len(units), "pairs": pairs, "same": hits, "real": hits / pairs,
            "shuffled": mean / pairs, "shuffled_sd": var**0.5 / pairs, "ratio": hits / mean,
            "p": (1 + low) / (DRAWS + 1), "low": low, "draws": DRAWS, "exact": exact / pairs}


if __name__ == "__main__":
    dl = Path(sys.argv[1])
    out = {"cantus": measure(cantus(dl))}
    for key, deleted in (("braces_kept", False), ("braces_deleted", True)):
        out[key] = {L: measure(u) for L, u in voynich(dl, deleted).items()}
    print(json.dumps(out, indent=1))
