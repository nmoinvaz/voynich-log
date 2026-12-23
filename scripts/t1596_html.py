"""Print the sentences of the cached pages that speak of the LZ files. Text only."""
import html
import pathlib
import re
import sys

folder = pathlib.Path(sys.argv[1]) / "t748_zl"
for path in sorted(folder.glob("*.html")):
    text = path.read_text(encoding="latin-1")
    text = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", text)).split())
    for sentence in re.split(r"(?<=\.) ", text):
        if re.search(r"(?i)publi|released", sentence) and re.search(r"(?i)\bLZ\b|Landini", sentence):
            print(path.name, "|", sentence[:300])
