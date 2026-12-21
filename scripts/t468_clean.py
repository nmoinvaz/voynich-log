"""T468: cut each downloaded source to Latin words only.

Usage: t468_clean.py DL OUT.md   reads DL/t468_*/, writes DL/t468_*/clean.txt and the cleaning report."""
import collections, hashlib, html, json, re, sys, unicodedata
from pathlib import Path

# function words of four living languages that are not also Latin words
STOP = set("""the of and to is that it for with he was on are his they be this have from or had by but not what all were
we when your can said there each which she how their if will shall thou thy thee ye unto hath der und ist nicht mit von
zu dem ein eine auch sich auf für als wie oder aber les une du dans pour pas avec elle nous vous il gli della che sono
nel questo alla""".split())
MARKUP = re.compile(r"[<>{}|=]|\b(href|blockquote|nbsp|span|noinclude|pagequality|stylesheet)\b")


def fold(t):
    """Latin spelled out in a-z: ligatures, long s, ampersand, nasal strokes; u for v, i for j."""
    t = unicodedata.normalize("NFD", t.lower().replace("æ", "ae").replace("œ", "oe").replace("ſ", "s").replace("&", " et "))
    t = re.sub(r"([aeiou])[\u0303\u0304]", r"\1m", t).replace("e\u0328", "ae")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.replace("j", "i").replace("v", "u")


def latin_words(t):
    """Runs of letters; a run with any letter outside a-z (Greek, Hebrew) is dropped whole."""
    return [w for w in re.findall(r"[^\W\d_]+", fold(t)) if re.fullmatch("[a-z]+", w)]


def drop_templates(s, name):
    """Remove {{name|...}} with whatever is nested in it."""
    while (i := s.find("{{" + name)) >= 0:
        depth, j = 0, i
        while j < len(s):
            if s.startswith("{{", j): depth += 1; j += 2
            elif s.startswith("}}", j):
                depth -= 1; j += 2
                if not depth: break
            else: j += 1
        s = s[:i] + " " + s[j:]
    return s


def agrippa(d):
    exp = {k: html.unescape(re.sub(r"<[^>]*>", "", v)) for k, v in json.load(open(d / "templates.json")).items()}
    pages = {}
    for f in d.glob("batch_*.json"):
        for p in json.load(open(f))["query"]["pages"].values():
            if "revisions" in p: pages[int(p["title"].rsplit("/", 1)[1])] = p["revisions"][0]["slots"]["main"]["*"]
    # text pages only: chapter sections start at page 17 (front matter and tables of contents come before)
    s = "".join(pages[n] for n in sorted(pages) if n >= 17)
    s = re.sub(r"<br[^>]*>|</br>", " ", s)
    s = re.sub(r"<noinclude>.*?</noinclude>|<!--.*?-->|<sup>.*?</sup>|<section[^>]*>", " ", s, flags=re.S)
    s = re.sub(r"\{\|.*?\|\}", " ", s, flags=re.S)  # tables of letters and numbers
    s = re.sub(r"\{\{([^|{}]+)\}\}", lambda m: exp.get(m[1], " "), s)
    for name in ("marginalia", "dextra|", "graeca|"): s = drop_templates(s, name)
    s = re.sub(r"\{\{erratum\|[^|{}]*\|([^{}]*)\}\}", r"\1", s)
    # word split over a page: first half is dropped, second half carries the whole word
    s = re.sub(r"\{\{pt\|[^|{}]*-\|\}\}", " ", s)
    s = re.sub(r"\{\{pt\|[^|{}]*\|([^{}]*)\}\}", r"\1", s)
    for _ in range(4): s = re.sub(r"\{\{[^{}|]*\|(?:[^{}|]*\|)*([^{}|]*)\}\}", r"\1", s)
    s = re.sub(r"\{\{[^{}]*\}\}|<[^>]*>|\[\[[^\]|]*\||\]\]|'{2,}", "", s)
    s = re.sub(r"-\n(?=\w)", "", s)
    return latin_words(html.unescape(s))


def cells(path):
    raw = path.read_bytes()
    try: s = raw.decode("utf-8")
    except UnicodeDecodeError: s = raw.decode("latin-1")
    s = re.sub(r"<!--.*?-->|<sup[^>]*>.*?</sup>|<em class=\"?pg[^>]*>.*?</em>", " ", s, flags=re.S | re.I)
    return re.findall(r"<td([^>]*)>(.*?)</td>", s, flags=re.S | re.I)


def peterson(path, first_heading):
    """The Latin column of a parallel Latin and English page: table cells with no English function words,
    from the cell holding the Latin title on. Footnotes and bracketed editor marks are dropped."""
    out, on = [], False
    for attr, c in cells(path):
        t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", c)).split())
        on = on or first_heading in t
        if not on or "NOTE" in attr or re.match(r"\d+\. ", t): continue
        t = re.sub(r"\[[^\]]*\]", " ", t)
        t = re.sub(r"(\w)- (\w)", r"\1\2", t)
        ws = latin_words(t)
        if not ws or sum(w in STOP for w in ws) > .02 * len(ws): continue
        if len(ws) < 4 and not re.search(r"\b(et|in|de|hora\w*|angeli|nomen|nomina|oratio|incipit)\b", fold(t)): continue
        out += ws
    return out


def ocr(path):
    s = path.read_text(encoding="utf-8", errors="replace")
    s = re.sub(r"Digitized by.*", " ", s)
    lines = []
    for ln in s.split("\n"):
        t = ln.strip()
        letters = [c for c in t if c.isalpha()]
        if letters and len(t) < 50 and sum(c.isupper() for c in letters) > .6 * len(letters): continue  # running heads
        lines.append(t)
    s = re.sub(r"[-\u00ac] *\n+(?=[a-z])", "", "\n".join(lines))
    return latin_words(s)


def check(ws):
    share = sum(w in STOP for w in ws) / len(ws)
    bad = sum(bool(MARKUP.search(w)) for w in ws)
    return share, bad


SOURCES = {
    "agrippa": (lambda d: agrippa(d), "all.wiki"),
    "heptameron": (lambda d: peterson(d / "heptamer.htm", "EPTAMERON"), "heptamer.htm"),
    "notoria": (lambda d: peterson(d / "notoria.htm", "Ars Notoria Quam Creator"), "notoria.htm"),
    "exorcism": (lambda d: ocr(d / "locatellus_djvu.txt"), "locatellus_djvu.txt"),
}

if __name__ == "__main__":
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    lines = ["| Text | Words | Types | Living-language function words | Markup tokens | Passes | sha256 of source |",
             "|---|---:|---:|---:|---:|---|---|"]
    for name, (f, src) in SOURCES.items():
        d = dl / f"t468_{name}"
        ws = f(d); share, bad = check(ws)
        (d / "clean.txt").write_text("\n".join(" ".join(ws[i:i + 12]) for i in range(0, len(ws), 12)) + "\n")
        sha = hashlib.sha256((d / src).read_bytes()).hexdigest()
        lines.append(f"| {name} | {len(ws):,} | {len(set(ws)):,} | {share:.2%} | {bad} | {'yes' if share <= .05 and not bad else 'NO'} | `{sha}` |")
        print(name, ws[:40], ws[-40:], collections.Counter(w for w in ws if w in STOP).most_common(8))
    (dl / "t468_grimoire").mkdir(exist_ok=True)
    (dl / "t468_grimoire/clean.txt").write_text("".join((dl / f"t468_{n}/clean.txt").read_text() for n in ("heptameron", "notoria")))
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
