"""Bible readers that take only the parsed text of verse elements, and the fixture table.

Usage: t884_reader.py DL WORK OUTDIR
"""
import csv, re, sys, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t848_brevity as T848
import t859_surprisal as T859

READ848, READ859 = T848.bible_words, T859.bible_tokens


def verses(dl, lang):
    root = ET.parse(Path(dl) / f"bible-corpus/bibles/{lang}.xml").getroot()
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] == "seg" and re.fullmatch(r"b\.\w+\.\d+\.\d+", el.get("id", "")):
            v = re.findall(r"[^\W\d_]+", "".join(el.itertext()).lower())
            yield [x.replace("j", "i").replace("v", "u") for x in v] if lang == "Latin" else v


def bible_words(dl, lang):
    return [w for v in verses(dl, lang) for w in v]


def bible_tokens(dl, lang):
    ws, st = [], []
    for v in verses(dl, lang):
        ws += v
        st += [True] + [False] * (len(v) - 1) if v else []
    return ws, st


READERS = (("t848_brevity.bible_words", READ848, bible_words),
           ("t859_surprisal.bible_tokens", lambda dl, lang: READ859(dl, lang)[0], lambda dl, lang: bible_tokens(dl, lang)[0]))
FIXTURE = {"Dutch": ("b.GEN.21.1",), "Italian": ("b.MAT.23.14", "b.MAT.23.15")}


def snippet(dl, lang, ids):
    """The raw file text from the first fixture verse to the end of the last, wrapped as its own Bible file."""
    raw = (Path(dl) / f"bible-corpus/bibles/{lang}.xml").read_text(encoding="utf-8")
    start, last = (re.search(rf"""<seg id=['"]{re.escape(i)}['"]""", raw).start() for i in (ids[0], ids[-1]))
    return f"<root>{raw[start:raw.index('</seg>', last) + 6]}</root>"


def main(dl, work, out):
    rows = [["reader", "language", "verses", "words_as_read", "words_parsed", "markup_on_verses", "markup_words_whole_bible", "words_only_parsed", "counts_markup"]]
    for name, old, new in READERS:
        for lang in T848.NAT:
            ids = FIXTURE.get(lang, ("b.GEN.1.1",))
            mini = work / "fixture" / "bible-corpus/bibles"
            mini.mkdir(parents=True, exist_ok=True)
            (mini / f"{lang}.xml").write_text(snippet(dl, lang, ids), encoding="utf-8")
            a, b = old(work / "fixture", lang), new(work / "fixture", lang)
            A, B = Counter(old(dl, lang)), Counter(new(dl, lang))
            extra, lost = sum((A - B).values()), sum((B - A).values())
            same = old(dl, lang) == new(dl, lang)
            rows.append([name, lang, " ".join(ids), len(a), len(b), " ".join((Counter(a) - Counter(b)).elements()), extra, lost,
                         "no" if same else "yes"])
    with open(out / "fixture.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    for r in rows:
        if r[-1] != "no":
            print(",".join(map(str, r)))


if __name__ == "__main__":
    dl, work, out = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    main(dl, work, out)
