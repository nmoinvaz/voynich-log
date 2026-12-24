"""T1621: eligible pages and leading gallows. No oddness score is computed.
Usage: t1621_describe.py REPO DL OUT.txt"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1621_lib as lib  # noqa: E402

repo, dl, out = (Path(a).resolve() for a in sys.argv[1:4])
with lib.argv(repo, dl / "bible", "", dl):
    import t153_odd  # noqa: E402

FILES = {name: repo / f"voynich_20261028/data/{name}-n.txt" for name in ("IT2a", "ZL3b")}
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
heads = {}
for raw in open(FILES["ZL3b"], encoding="utf-8"):
    if h := HEADER.match(raw):
        heads[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))


def starts(path):
    s = set()
    for raw in open(path, encoding="utf-8"):
        if (m := t153_odd.LINE.match(raw)) and ("<%>" in raw or m[3] == "@"):
            s.add((m[1], m[2]))
    return s


def pages(name, cross):
    """(lang, paragraph-head words, title first; None where not clean) per herbal page."""
    mine = t153_odd.raw_words(FILES[name])
    other = t153_odd.raw_words(FILES["ZL3b" if name == "IT2a" else "IT2a"])
    begin = starts(FILES[name]); by_page = {}
    for k, ws in mine.items():
        if ws and heads.get(k[0], {}).get("I") == "H" and heads[k[0]].get("L") in ("A", "B"):
            by_page.setdefault(k[0], []).append((int(k[1]), k, ws))
    for page, lines in by_page.items():
        head = []
        for i, (_, k, ws) in enumerate(sorted(lines)):
            if i and k not in begin:
                continue
            word, flags = ws[0]; o = other.get(k)
            agrees = o is not None and len(o) == len(ws) and o[0][0] == word
            head.append(word if not flags and (agrees or not cross) else None)
        yield heads[page]["L"], head


text = ["| File | Clean | Language | Herbal pages | With 2+ paragraphs | Eligible | Title words starting k t p f "
        "| Later openers starting k t p f |", "|---|---|---|---:|---:|---:|---:|---:|"]
for name in FILES:
    for cross, clean in ((True, "six flags"), (False, "own marks only")):
        ps = list(pages(name, cross))
        for lang in ("A", "B", "A and B"):
            sel = [h for L, h in ps if lang in (L, "A and B")]
            el = [(h[0], [w for w in h[1:] if w]) for h in sel if h[0] and any(h[1:])]
            t = sum(a[0] in lib.GALLOWS for a, _ in el); later = [w for _, ws in el for w in ws]
            o = sum(w[0] in lib.GALLOWS for w in later)
            text.append(f"| {name} | {clean} | {lang} | {len(sel)} | {sum(len(h) > 1 for h in sel)} | {len(el)} | "
                        f"{t}/{len(el)} ({t / max(len(el), 1):.1%}) | {o}/{len(later)} ({o / max(len(later), 1):.1%}) |")
out.write_text("\n".join(text) + "\n", encoding="utf-8"); print("\n".join(text))
