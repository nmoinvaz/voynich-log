"""Share of the Dioscorides words that come from footnotes (exploratory). Usage: t1399_notes.py XML"""
import re, sys, unicodedata
raw = open(sys.argv[1], encoding="utf-8").read()
def plain(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))
flags = []
for ch in re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)[2:]:
    got = []
    for i, part in enumerate(re.split(r"(<note\b[^>]*>.*?</note>)", ch, flags=re.S)):
        got += [i % 2] * len(re.findall("[α-ως]+", plain(re.sub(r"<[^>]*>", " ", part))))
    if len(got) > 5: flags += got
print(f"words {len(flags)}, footnote words among the first 60000: {sum(flags[:60000])}")
