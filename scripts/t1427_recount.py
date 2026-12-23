"""Blind recount of T086: share of words starting with a gallows by place in the line."""
import csv
import hashlib
import re
import sys
from pathlib import Path

SOURCE = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
PAGE = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")
LINE = re.compile(r"^<(f[^.>]+\.\d+),.(\w+)[^>]*>\s*(.*)$")


def words(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text).strip()
    return [w for w in re.split(r"[.,]", text) if w]


def count(path):
    tally = {(lang, place): [0, 0] for lang in "AB" for place in ("paragraph", "line", "mid")}
    lang = None
    for row in path.read_text(encoding="utf-8").splitlines():
        if row.startswith("#"):
            continue
        page = PAGE.match(row)
        if page:
            found = re.search(r"\$L=(\w)", page[2])
            lang = found[1] if found else None
            continue
        line = LINE.match(row)
        if not line or lang not in ("A", "B") or not line[2].startswith("P"):
            continue
        for i, word in enumerate(words(line[3])):
            place = "mid" if i else "paragraph" if "<%>" in line[3] else "line"
            cell = tally[lang, place]
            cell[0] += word[0] in "ptkf"
            cell[1] += 1
    return tally


def main():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA256:
        sys.exit("ZL3b file differs from the planned one")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["language", "place", "gallows", "words", "share", "percent"])
    for (lang, place), (hits, total) in count(SOURCE).items():
        out.writerow([lang, place, hits, total, f"{hits / total:.6f}", format(hits / total, ".0%")])


if __name__ == "__main__":
    main()
