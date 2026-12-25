"""Ordered entry lists of the two books, from the downloads in BOOKS (see results/t1805/SOURCES.md).
Usage: python3.14 -B -s scripts/t1805_books.py BOOKS OUT"""
import csv
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

SKIP = {"hidden", "notenr", "note", "notes-container"}
VOID = {"br", "img", "meta", "link", "input", "hr", "col", "area", "base", "wbr", "source"}


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.stack = [], []

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "div", "br", "h1", "h2", "h3", "h4", "tr", "li"):
            self.out.append("\n")
        if tag not in VOID:
            cls = set((dict(attrs).get("class") or "").split())
            self.stack.append((tag, bool(cls & SKIP) or tag in ("script", "style")))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not any(s for _, s in self.stack):
            self.out.append(data)


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def words(text):
    text = re.sub(r"\(\s*f[^)]*\)", " ", fold(text), flags=re.I)
    return re.findall(r"[^\W\d_]{2,}", text)


def antidotarium(books):
    """Latin recipes of van den Berg's edition: odd printed pages, each opening with two capitals."""
    lines, page = [], 0
    for path in sorted((books / "dbnl").glob("p0*.html")):
        p = Text()
        p.feed(path.read_text(encoding="utf-8", errors="replace"))
        for line in "".join(p.out).splitlines():
            m = re.search(r"\[p\. (\d+)\]", line)
            if m:
                page = int(m.group(1))
            elif page % 2 and not re.search(r"\[pagina \d+\]", line):
                lines.append(line.strip())
    entries, body = [], False
    for line in lines:
        if re.match(r"ET(?![a-zA-Z])", line):  # the closing treatise on weights
            break
        start = re.match(r"([A-Z]{2,})[a-z]", fold(line))
        if start and start.group(1) not in ("AL", "EO"):  # "Alia" and "Eodem modo" continue a recipe
            entries.append([line])
            body = True
        elif re.fullmatch(r"\d+\.", line):  # the next recipe's number and rubric follow
            body = False
        elif body:
            entries[-1].append(line)
    out, carry = [], []
    for e in entries:
        w = carry + words(" ".join(e))
        carry = w if len(w) < 10 else []  # a heading repeated at a page break
        if carry:
            continue
        out.append((len(out) + 1, w[0].lower(), w[0][0].lower(), len(w)))
    return out


LETTERS = "ABCDEFGHIJLMNOPRSTUVZ"


def circa(books):
    """Chapters of Dorveaux's edition: a numbered paragraph under a capital heading, or one giving a degree."""
    raw = (books / "b31364317/b31364317_djvu.txt").read_text(encoding="utf-8")
    paras, last, note, head, started = [], 0, False, False, False
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("GLOSSA") and last > 900:
            break
        m = re.match(r"(\d{1,4})\s*\.\s+(\D.*)", s)
        if m and (last < int(m.group(1)) <= last + 6 or (not started and m.group(1) == "1" and "chau" in s)):
            last, note, started = int(m.group(1)), False, True
            paras.append(dict(number=last, heading=head, text=[m.group(2)]))
            head = False
            continue
        if not started or not s:
            continue
        if re.match(r"[1I]\s*\.\s+\S", s):
            note = True
        elif re.fullmatch(r"[\W_]*\d{1,3}[\W_]*", s):
            note = False
        elif re.fullmatch(r"[A-ZÉÈ][A-ZÉÈ’' ]{3,30}[.\d ]*", s):
            note, head = False, len(re.sub(r"\s", "", s)) > 6 or " " not in s
        elif not note:
            paras[-1]["text"].append(s)
    chapters = []
    for p in paras:
        text = " ".join(p["text"])
        text = re.sub(r"(\w)- +(\w)", r"\1\2", text)
        first = words(text)
        if not first:
            continue
        intro = re.search(r"Ici\s+comen\w+\s+li\s+chapit", text)
        degree = re.search(r"\bde(?:gr|sgr)", text[:220])
        new = not intro and (p["heading"] or degree) and not re.match(r"(Contra|Por|A |As |En |Autre|Item)", text)
        if new or not chapters:
            chapters.append(dict(number=p["number"], title=first[0].lower(), n=len(first)))
        elif not intro:
            chapters[-1]["n"] += len(first)
    # the initial is the letter block: alphabetical, so take the longest non-decreasing run of first letters
    seq = [c["title"][0].upper() for c in chapters]
    rank = [LETTERS.find(x) for x in seq]
    best = [(-10**9, None)] * len(rank)
    for i, r in enumerate(rank):
        score = [(0, None)]
        for j in range(max(0, i - 60), i):
            if rank[j] >= 0 and best[j][0] > -10**9 and r >= rank[j]:
                score.append((best[j][0], j))
        if r >= 0:
            v, j = max(score, key=lambda t: t[0])
            best[i] = (v + 1, j)
    i, keep = max(range(len(best)), key=lambda k: best[k][0]), set()
    while i is not None:
        keep.add(i)
        i = best[i][1]
    out, letter = [], "a"
    for i, c in enumerate(chapters):
        if i in keep:
            letter = c["title"][0]
        out.append((c["number"], c["title"], letter, c["n"]))
    return out


def main(books, out):
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("antidotarium", antidotarium), ("circa", circa)):
        with open(out / f"entries_{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("number", "title", "initial", "words"))
            w.writerows(fn(books))


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]))
