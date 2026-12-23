"""Print the plain text of one Lull source page around given words."""
import html.parser
import os
import re
import sys


class Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        if tag in ("p", "tr", "br", "div", "li", "h1", "h2", "h3"):
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


p = Text()
path = os.path.expanduser("~/Source/voynich-log/dl/t450_src/") + sys.argv[1]
p.feed(open(path, encoding="utf-8", errors="replace").read())
lines = [re.sub(r"\s+", " ", l).strip() for l in "".join(p.parts).split("\n")]
lines = [l for l in lines if l]
hits = [i for i, l in enumerate(lines) if re.search(sys.argv[2], l)]
shown = sorted({j for i in hits for j in range(i - 1, i + 2) if 0 <= j < len(lines)})
for j in shown:
    print(j, lines[j][:500])
