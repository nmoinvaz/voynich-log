"""T1808: herbal, medical and recipe Latin letter models in the form lm_from writes. Plan: results/t1808/plan.md.

A decode run calls lm_from(domain_letters(dl, fold)). fold writes v as u.
Usage: t1808_lm.py DL BIBLES OUTDIR   build the domain and Bible tables at orders 3 to 5, both spellings, and print their sha256"""
import array, functools, hashlib, html, json, random, re, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
import t420_naibbe_oracle as O  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
sys.argv = argv

ORDERS = (3, 4, 5)
FOLD = str.maketrans("jv", "iu")
SOURCES = ("pliny28-32", "celsus", "apicius", "regimen", "cato", "columella10-12", "walahfrid")
FILES = {
    "pliny28-32": ["pliny/phi0978.phi001.perseus-lat2.xml"],
    "celsus": ["t1808_corpus/celsus/phi0836.phi002.perseus-lat6.xml"],
    "apicius": [f"apicius/apicius{i}.shtml" for i in range(1, 6)],
    "cato": ["t1808_corpus/cato/cato.agri.html"],
    "columella10-12": [f"t1808_corpus/columella/columella.rr{i}.shtml" for i in (10, 11, 12)],
    "walahfrid": ["t1808_corpus/walahfrid/hortulus.wiki"],
    "macer": ["t1808_corpus/macer/macer.wiki"],
}
ROMAN_HEAD = r"(?i)(?=<p[^>]*>\s*<b>\s*[IVXL]+\s*\.)"


def files(dl, source):
    if source == "regimen": return sorted((Path(dl) / "regimen").glob("_P*.HTM"))
    return [Path(dl) / f for f in FILES[source]]


def words(text):
    """Cleaned a-z words; upper-case roman numerals and words with other letters are dropped."""
    out = []
    for w in re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", text)):
        if w.isupper() and set(w) <= set("IVXLCDM"): continue
        w = clean(w.lower())
        if w and all("a" <= c <= "z" for c in w): out.append(w)
    return out


def untag(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def tei(path):
    s = path.read_text(encoding="utf-8")
    s = s[s.index("<body"):]
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    for tag in ("note", "bibl", "head", "del"):
        s = re.sub(rf"<{tag}\b[^>]*/>", " ", s)
        s = re.sub(rf"<{tag}\b.*?</{tag}>", " ", s, flags=re.S)
    return re.sub(r"</?(hi|add|supplied)\b[^>]*>", "", s)


def tei_chapters(s):
    return [untag(x) for x in re.split(r'(?=<div\b[^>]*subtype="chapter")', s)]


def library(path):
    s = path.read_text(encoding="cp1252", errors="replace")
    s = s[s.lower().index("<body"):]
    s = re.sub(r"(?is)<p class=\"?pagehead\"?>.*?</p>", " ", s)
    s = re.sub(r'(?is)<div class="footer">.*', " ", s)
    s = re.sub(r"(?is)<table\b.*?</table>", lambda m: " " if "The Latin Library" in m.group() else m.group(), s)
    return re.sub(r"(?s)<!--.*?-->", " ", s)


def wiki_sections(path):
    """Verse blocks under each == heading ==, headings included."""
    out = []
    for part in re.split(r"(?m)^(?===[^=])", path.read_text(encoding="utf-8"))[1:]:
        head = part.split("\n", 1)[0].strip("= ")
        poems = re.findall(r"(?s)<poem>(.*?)</poem>", part)
        if not poems: continue
        s = " ".join(poems)
        s = re.sub(r"(?s)<ref[^>]*/>|<ref.*?</ref>|\{\{.*?\}\}|\d+\.\d+[A-D]?\|", " ", s)
        s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
        out.append(untag(head + " " + s.replace("''", "")))
    return out


@functools.cache
def chapters(dl, source):
    """The source's chapters in file order, each a tuple of words."""
    fs = files(dl, source)
    if source == "celsus":
        raw = tei_chapters(tei(fs[0]))
    elif source == "pliny28-32":
        s = tei(fs[0])
        at = lambda n: s.index(f'<div type="textpart" subtype="book" n="{n}">')
        raw = tei_chapters(s[at(28):at(33)])
    elif source in ("walahfrid", "macer"):
        raw = wiki_sections(fs[0])
    elif source == "regimen":
        raw = []
        for f in fs:
            s = f.read_text(encoding="latin-1")
            s = s[s.index("<h2"):]
            s = s[:s.index("</TD></TR></TABLE>")]
            s = re.sub(r"\A(<h2[^>]*>)\s*(<A[^>]*>)?\d+(</A>)?\s*-", r"\1", s)
            raw.append(untag(s))
    elif source == "cato":
        raw = [untag(x) for x in re.split(r"(?i)(?=<p>\s*\[\d+\])", library(fs[0]))]
    else:  # apicius, columella
        raw = []
        for f in fs:
            s = library(f)
            raw += [untag(x) for x in ([s] if f.name.endswith("rr10.shtml") else re.split(ROMAN_HEAD, s))]
    return tuple(w for w in (tuple(words(x)) for x in raw) if w)


def split(dl, source):
    """(training chapters, held-out chapters): shuffled chapters are held out until they hold a tenth of the letters."""
    ch = chapters(dl, source)
    order = list(range(len(ch)))
    random.Random(f"1808-heldout-{source}").shuffle(order)
    total, got, held = sum(len(w) for c in ch for w in c), 0, []
    for i in order:
        if got >= total / 10: break
        held.append(i)
        got += sum(map(len, ch[i]))
    return [c for i, c in enumerate(ch) if i not in set(held)], [ch[i] for i in held]


def letters(chs, fold):
    s = "".join(w for c in chs for w in c)
    return s.translate(FOLD) if fold else s


def domain_letters(dl, fold):
    return letters([c for s in SOURCES for c in split(str(dl), s)[0]], fold)


def held_letters(dl, fold):
    """The held-out tenth of the sources, and all of Macer."""
    return letters([c for s in SOURCES for c in split(str(dl), s)[1]], fold), letters(chapters(str(dl), "macer"), fold)


def bible(bib, part, fold):
    s = O.bible_letters(Path(bib), "Latin", part)
    return s.translate(FOLD) if fold else s


def model(text, order):
    O.S.ORDER = order
    lm = O.lm_from(text)
    assert getattr(lm, "order", 3) == order
    return lm


def build(dl, bib, out):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ("domain", "bible"):
        for spelling in ("folded", "literal"):
            fold = spelling == "folded"
            text = domain_letters(dl, fold) if name == "domain" else bible(bib, "tail", fold)
            for order in ORDERS:
                lm = model(text, order)
                stem = f"{name}_{spelling}_o{order}"
                (out / f"{stem}.lp").write_bytes(array.array("d", lm.lp).tobytes())
                (out / f"{stem}.json").write_text(json.dumps(dict(order=order, al="".join(lm.al), freq=lm.freq, pf=lm.pf, letters=len(text))) + "\n")
                for f in (f"{stem}.json", f"{stem}.lp"):
                    rows.append(f"{hashlib.sha256((out / f).read_bytes()).hexdigest()}  {f}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    dl, bib, out = (Path(a).resolve() for a in sys.argv[1:4])
    print(build(str(dl), bib, out), end="")
