"""T762: run a T413d/T418 script unedited, with T328's line loader swapped for another reading of the words.

Usage: t762_rerun.py REPO BIBLES DL READING SCRIPT OUT.md
       t762_rerun.py REPO BIBLES DL check
READING: unpatched, logged, rare, written or written-pf."""
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO, BIBLES, DL = (Path(a).resolve() for a in sys.argv[1:4])
ARGS = sys.argv[4:]
sys.argv = [sys.argv[0], str(REPO), str(BIBLES), str(HERE), str(DL)]

import t328_gap_junction as t328  # noqa: E402
import t760_heads as t760  # noqa: E402
import vx  # noqa: E402

ORIGINAL = t328.lines
FILES = ("ZL3b-n", "IT2a-n")
CODE = re.compile(r"@(\d+);")
UNIT = re.compile(r"\{[^}]*\}|@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]|\?")


def units(word):
    """Glyph units of a word as written; a rare-glyph code or a braced group holding one is one unit."""
    text = re.sub(r"\{([^}@]*)\}", r"\1", word).replace("'", "")
    found = UNIT.findall(text)
    assert "".join(found) == text, f"unread characters in {word!r}"
    return found


def ornate_as_pf(glyph):
    code = CODE.search(glyph)
    if code and int(code[1]) in t760.RARE:
        return "cfh" if glyph.startswith("{") else "f"
    return glyph


def read(word, reading):
    """The word's glyph units, or None when this reading drops it."""
    plain = re.sub(r"\{([^}]*)\}", r"\1", word)
    if re.fullmatch(r"[a-z]+", plain):
        return vx.glyphs(plain)
    if reading == "logged" or (reading == "rare" and not (CODE.search(plain) and re.fullmatch(r"[a-z]*", CODE.sub("", plain)))):
        return None
    glyphs = units(word)
    return [ornate_as_pf(g) for g in glyphs] if reading == "written-pf" else glyphs


def loader(reading):
    """T328's lines() with its word filter replaced by read()."""
    def lines(path):
        lang, out = {}, []
        for raw in open(path, encoding="utf-8"):
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
            if not m:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
            start, end = "<%>" in t or m[3] == "@", "<$>" in t
            t = re.sub(r"<[^>]*>", "", t).replace(",", ".")
            ws, gaps, g = [], [], False
            for x in t.split("."):
                x = x.strip()
                if x == "GAP":
                    g = True
                    continue
                glyphs = read(x, reading) if x else None
                if glyphs:
                    ws.append(glyphs)
                    gaps.append(g and bool(ws[:-1]))
                    g = False
            if ws and lang.get(m[1]):
                out.append((lang[m[1]], m[1], ws, gaps, start, end))
        return out
    return lines


def check():
    """The swapped loader must give T328's lines, and its head words must be T760's."""
    data = REPO / "voynich_20261028/data"
    print("| Transcription | Lines | Same as T328 | `<%>` heads | Same first word as T760 |")
    print("|---|---:|---|---:|---|")
    for name in FILES:
        path = data / f"{name}.txt"
        old, new = ORIGINAL(path), loader("logged")(path)
        assert old == new, f"{name}: the logged filter differs from T328"
        written = loader("written")(path)
        heads = [(r[1], r[2]) for r in t760.marked(path) if r[4]]
        marked = {m[1] for m in re.finditer(r"^<(f\d+[rv]\d?\.\d+),[^>]*>.*<%>", path.read_text(encoding="utf-8"), re.M)}
        first = [(l[1], l[2][0]) for l in written if l[4]]
        wanted = [(page, units(word)) for page, word in heads]
        missing = [w for w in wanted if w not in first]
        assert len(heads) <= len(marked) and not missing, f"{name}: heads differ, {missing[:5]}"
        print(f"| {name} | {len(old)} | yes | {len(wanted)} | yes |")
    print("\n| Transcription | Reading | Lines | Words | Head lines | Words in head lines |")
    print("|---|---|---:|---:|---:|---:|")
    for name in FILES:
        for reading in ("logged", "rare", "written"):
            got = loader(reading)(data / f"{name}.txt")
            start = [l for l in got if l[4]]
            print(f"| {name} | {reading} | {len(got)} | {sum(len(l[2]) for l in got)} | {len(start)} | "
                  f"{sum(len(l[2]) for l in start)} |")


def main():
    if ARGS == ["check"]:
        return check()
    reading, script, out = ARGS
    assert reading in ("unpatched", "logged", "rare", "written", "written-pf")
    if reading != "unpatched":
        t328.lines = loader(reading)
    sys.argv = [script, str(REPO), str(BIBLES), str(HERE), str(DL), str(Path(out).resolve())]
    runpy.run_path(str(HERE / f"{script}.py"), run_name="__main__")


if __name__ == "__main__":
    main()
