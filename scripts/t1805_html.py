"""Plain text of a saved HTML page. Usage: t1805_html.py FILE... (prints to stdout)"""
import sys
from html.parser import HTMLParser


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        self.skip += tag in ("script", "style")
        if tag in ("p", "div", "br", "h1", "h2", "h3", "h4", "tr", "li"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        self.skip -= tag in ("script", "style")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        p = Text()
        p.feed(open(path, encoding="utf-8", errors="replace").read())
        print("".join(p.out))
