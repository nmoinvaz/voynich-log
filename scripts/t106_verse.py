"""T106: rhymed verse (Dante; Latin hymns) as one verse per line: line-edge info and coupling across lines.
Usage: t106_verse.py REPO BIBLES WORK DL"""
import html, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t101_104 import edge_info  # noqa: E402

def words_of(line):
    return [tuple(w) for w in re.findall(r"[^\W\d_]+", line.lower().replace("’", " ").replace("'", " "))]

def verse_pages(verses, per=30):
    pages = []
    for i in range(0, len(verses), per):
        pg = []
        for k, v in enumerate(verses[i:i + per]):
            pg += [("line" if j == 0 and k else "", w) for j, w in enumerate(v)]
        pages.append(pg)
    return pages

def dante(dl):
    t = open(dl / "verse/dante.txt", encoding="utf-8").read()
    t = t[t.index("Nel mezzo del cammin"):t.index("*** END OF")]
    return [words_of(l) for l in t.splitlines() if l.startswith("  ") and "Canto" not in l and words_of(l)]

def hymns(dl):
    t = open(dl / "verse/hymni.html", encoding="latin-1").read()
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I); t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [words_of(l) for l in t.splitlines() if 2 <= len(words_of(l)) <= 10]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    texts = {"Voynich A": mx.voynich_text("A"), "Voynich B": mx.voynich_text("B")}
    for name, vs in (("Dante, Commedia", dante(dl)), ("Latin hymns (Latin Library)", hymns(dl))):
        texts[f"{name}, verse lines"] = verse_pages(vs)
        texts[f"{name}, same words in 8-word cuts"] = mx.cut_text([w for v in vs for w in v])
    print("| Text | Lines | Words per line | First-symbol info | Last-symbol info | Coupling kept across lines |\n|---|---:|---:|---:|---:|---:|")
    for n, pg in texts.items():
        lns = mx.lines(pg); f, l = edge_info(lns); ret, k = mx.retention(pg, {"line"})
        r = "n/a" if ret is None else f"{ret:.0%}"
        print(f"| {n} | {len(lns):,} | {sum(map(len, lns)) / len(lns):.1f} | {f:.1%} | {l:.1%} | {r} ({k:,}) |")
