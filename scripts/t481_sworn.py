"""T481. Check the Royal transcription, then repeat the two T389 panel cells."""
import hashlib
import html
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

DIGEST = "43f9c0dc9123091c5037bcedcb7cbd17269fecd1a12ff949c47409c8df85ad62"


class Royal(HTMLParser):
    """Keep the first outer cell, including tables of names inside that cell."""

    def __init__(self):
        super().__init__()
        self.depth = self.column = self.folios = 0
        self.keep = False
        self.cells = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.depth += 1
        if self.depth == 1:
            if tag == "tr":
                self.column = 0
            if tag == "td":
                self.column += 1
                self.keep = (self.column == 1 and "colspan" not in attrs
                             and attrs.get("class", "").lower() != "note")
                if self.keep:
                    self.cells.append([])
        if self.keep:
            if attrs.get("class") == "pg":
                self.folios += 1
            if tag in ("br", "p", "td", "tr", "div", "h3", "h4"):
                self.cells[-1].append(" ")

    def handle_data(self, data):
        if self.keep:
            self.cells[-1].append(data)

    def handle_endtag(self, tag):
        if self.depth == 1 and tag in ("td", "tr", "table"):
            self.keep = False
        if tag == "table":
            self.depth -= 1

    def words(self):
        text = " ".join("".join(c) for c in self.cells)
        text = re.sub(r"\[[^\]]*\]", " ", text)
        text = re.sub(r"-[ \t]*(?:\||\n)\s*", "", text)
        return re.findall("[a-zþ]+", text.casefold().replace("þe", "the"))


def source_words(source):
    """Independent count by source lines, collapsing nested tables before splitting rows."""
    outer = {453, 7058, 7735, 8401, 9965}
    raw = "\n".join(line for i, line in enumerate(source.split("\n"), 1)
                    if 453 <= i <= 11869 and i not in outer)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"<TABLE>.*?</TABLE>", lambda m: re.sub("<[^>]+>", " ", m[0]),
                 raw, flags=re.S | re.I)
    chunks = []
    for row in re.split(r"<tr\b[^>]*>", raw, flags=re.I)[1:]:
        first = re.search(r"<td([^>]*)>(.*?)(?=</?td[ >]|$)", row, re.I | re.S)
        if first and not re.search("colspan|note", first[1], re.I):
            chunks.append(first[2])
    text = re.sub(r"<(?:br|p|div|h[34])\b[^>]*>", " ", " ".join(chunks), flags=re.I)
    text = html.unescape(re.sub(r"<[^>]*>", "", text)).casefold()
    text = re.sub(r"\[.*?\]", " ", text, flags=re.S).replace("þe", "the")
    text = re.sub(r"-[ \t]*(?:[|]|\n)\s*", "", text)
    return re.sub("[^a-zþ]+", " ", text).split()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked(path, mutate):
    sample = Royal()
    sample.feed("""<table><tr><td><span>W</span>hen get-|
        her [edit] &thorn;<sup>e</sup><table><tr><td>one</td><td>two</td></tr></table>
        </td><td>parallel</td><td class=note>note</td></tr></table>""")
    require(sample.words() == "when gether the one two".split(), "artificial row")
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == DIGEST, "source digest")
    source = data.decode("latin-1")
    royal = Royal()
    start = source.rindex("<TABLE>", 0, source.index("id=f1r>"))
    royal.feed(source[start:source.index("<TD COLSPAN=2>", start)])
    require(royal.folios == 140, f"folio markers {royal.folios}")
    opening = Royal()
    opening.cells = royal.cells[:1]
    first = opening.words()
    require(len(first) == 75 and first.count("to") == 8 and first.count("the") == 5,
            f"manual opening count {len(first)}, {Counter(first).most_common(3)}")
    words = royal.words()
    require(words[:3] == ["when", "wycked", "sprites"] and
            words[-3:] == ["iust", "desyres", "requestes"], "Royal endpoints")
    if mutate:
        words.append("navigation")
    reference = source_words(source)
    print("Royal", len(words), Counter(words).most_common(10), file=sys.stderr, flush=True)
    print("Source", len(reference), Counter(reference).most_common(10), file=sys.stderr, flush=True)
    require(len(words) == len(reference) and Counter(words).most_common(10) ==
            Counter(reference).most_common(10), "source counts")
    require(words == reference, "source word order")
    return words


if __name__ == "__main__":
    repo, bible, scripts, dl = map(Path, sys.argv[1:5])
    words = checked(dl / "magic/juratus.htm", "--mutate=chrome" in sys.argv)
    if "--check" not in sys.argv:
        sys.path.insert(0, str(scripts.resolve()))
        import t389_panel as panel

        panel.setup(repo, bible, dl)
        X = panel.poured([tuple(w) for w in words])
        print(json.dumps(dict(size=panel.size(X), item2=panel.item2(X), item7=panel.item7(X)),
                         indent=2, allow_nan=False))
