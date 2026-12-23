"""Effect of each step T217 leaves unstated: change one at a time from the reviewed reading."""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1377_judge as j  # noqa: E402
import t1377_recount as core  # noqa: E402


def cells(lines, min_len=2):
    out = {}
    for line in lines:
        for prev, word in zip(line, line[1:]):
            if prev is not None and word is not None and len(word) >= min_len:
                out.setdefault((tuple(word[1:]), prev[-1]), []).append((word[0], tuple(prev)))
    return [v for _, v in sorted(out.items()) if len(v) >= 10 and len({f for f, _ in v}) >= 2]


def run(texts, min_len=2):
    core.cells_of = lambda ls: cells(ls, min_len)
    return {n: core.measure(t) for n, t in texts.items()}


def letters(T):
    return [["".join(w) for w in line] for line in T]


def keep_gaps():
    """A word with an unreadable sign stays as a gap, so no pair spans it."""
    real = re.fullmatch
    out = {"A": [], "B": []}
    lang = {}
    for raw in (core.DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        out[lang[m[1]]].append([tuple(j.GLYPH.findall(w)) if real("[a-z]+", w) else None
                                for w in t.split(".") if w])
    return out


def main():
    v = j.voynich(True)
    latin = j.flat(j.latin(v["B"]))
    base = {"Latin": latin, "A": j.flat(v["A"]), "B": j.flat(v["B"])}
    words = core.latin_words(core.DL / "bible/Latin.xml")
    pliny = core.latin_words(core.DL / "pliny/phi0978.phi001.perseus-lat2.xml")
    deleted = j.voynich(False)
    variants = [
        ("reviewed reading", "bench and gallows groups one glyph; one-glyph words not tokens; "
         "Vulgate wrapped by paragraph width", run(base)),
        ("glyph unit", "each EVA letter a glyph",
         run({"Latin": latin, "A": letters(base["A"]), "B": letters(base["B"])})),
        ("one-glyph words", "kept as tokens with an empty stem", run(base, 1)),
        ("Latin line breaks", "each line takes the word count of the matching B line",
         run(dict(base, Latin=core.cut(words, base["B"])))),
        ("Latin source", "Pliny in place of the Vulgate, same wrap",
         None),
        ("unreadable words", "no pair spans a removed word", run(dict(base, **keep_gaps()))),
        ("braced letters", "deleted in place of kept",
         run({"Latin": j.flat(j.latin(deleted["B"])), "A": j.flat(deleted["A"]),
              "B": j.flat(deleted["B"])})),
    ]
    original = j.latin_words
    j.latin_words = lambda _: pliny
    variants[4] = (*variants[4][:2], run(dict(base, Latin=j.flat(j.latin(v["B"])))))
    j.latin_words = original
    path = core.Path(__file__).resolve().parents[1] / "results/t1377/unstated.csv"
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        head = ["step", "reading"]
        for n in ("Latin", "A", "B"):
            head += [f"{n}_tokens", f"{n}_cells", f"{n}_excess", f"{n}_p"]
        out.writerow(head + ["A_share", "B_share", "calls_hold"])
        for step, reading, res in variants:
            row = [step, reading]
            for n in ("Latin", "A", "B"):
                r = res[n]
                row += [r["tokens"], r["cells"], f"{r['excess']:.4f}", f"{r['p']:.3f}"]
            a, b = (100 * res[n]["excess"] / res["Latin"]["excess"] for n in ("A", "B"))
            lx = res["Latin"]
            holds = lx["excess"] > 0 and lx["p"] < 0.01 and b <= 25 < a < 75
            out.writerow(row + [f"{a:.1f}", f"{b:.1f}", "yes" if holds else "no"])
    print(path.read_text(), end="")


if __name__ == "__main__":
    main()
