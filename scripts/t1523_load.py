"""T1523 loaders and slot parse, written from the T395 docstring and plan.md."""
import re
from pathlib import Path

HOME = Path.home()
IVTFF = HOME / "Source/voynich-log/dl/ivtff"
BIBLE = HOME / "Source/voynich-log/dl/bible"
TIMM = HOME / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"

UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CORE = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
MANTLE = {"ch", "sh", "e"}
SLOTS = ("crust prefix", "mantle prefix", "core", "mantle suffix", "crust suffix")
PAGE = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*(<!.*>)?")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[^,>]*,([^>;]*)[^>]*>\s*(.*)$")

# the plan's loader, then its switches
DEFAULT = {"gap": " ", "comma": " ", "brace": "keep", "loci": "all", "fros": True, "odd": "drop"}
SWITCHES = {"gap": "", "comma": "", "brace": "delete", "loci": "P", "fros": False, "odd": "strip"}
# the reviewed code's loader: paragraph loci, <~> deleted without a split, no fRos
REVIEWED = dict(DEFAULT, loci="P", fros=False, tilde="")


def units(word):
    return UNIT.findall(word)


def clean(text, opt):
    text = text.replace("<->", opt["gap"]).replace("<~>", opt.get("tilde", opt["gap"]))
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["brace"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = text.replace(".", " ").replace(",", opt["comma"])
    out = []
    for word in text.split():
        if opt["odd"] == "strip":
            word = re.sub(r"[^a-z]", "", word)
        if re.fullmatch(r"[a-z]+", word):
            out.append(word)
    return out


def voynich(name, opt):
    """[(language, page, words)] for every page with a Currier language."""
    lang, pages, order = {}, {}, []
    for line in (IVTFF / name).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            continue
        head = PAGE.match(line)
        if head:
            found = re.search(r"\$L=(\w)", head.group(2) or "")
            lang[head.group(1)] = found.group(1) if found else None
            continue
        locus = LOCUS.match(line)
        if not locus:
            continue
        page, kind, text = locus.groups()
        if opt["loci"] == "P" and "P" not in kind:
            continue
        if not opt["fros"] and page == "fRos":
            continue
        if page not in pages:
            pages[page] = []
            order.append(page)
        pages[page].extend(clean(text, opt))
    return [(lang.get(p), p, pages[p]) for p in order if lang.get(p) and pages[p]]


def timm(per_page=29, comments=True):
    """comments=True counts the file's # property lines as text lines, as the plan did."""
    lines = [ln.split() for ln in TIMM.read_text().splitlines() if ln.split() and (comments or not ln.startswith("#"))]
    pages = []
    for i in range(0, len(lines), per_page):
        words = [w for ln in lines[i:i + per_page] for w in ln if re.fullmatch(r"[a-z]+", w)]
        pages.append((None, f"t{i // per_page:04d}", words))
    return pages


def bible(language):
    """chapters as pages; words are lowercase letter runs inside verses."""
    import xml.etree.ElementTree as ET
    chapters, order = {}, []
    for seg in ET.parse(BIBLE / f"{language}.xml").getroot().iter():
        if seg.tag.split("}")[-1] != "seg" or seg.get("type") != "verse":
            continue
        key = seg.get("id", "").rsplit(".", 1)[0]
        if key not in chapters:
            chapters[key] = []
            order.append(key)
        chapters[key].extend(re.findall(r"[^\W\d_]+", "".join(seg.itertext()).lower()))
    return [(None, key, chapters[key]) for key in order]


def bible_reviewed(language, limit=60000):
    """(chapter, word): first chapters up to `limit` words, accents stripped to a-z."""
    import unicodedata
    import xml.etree.ElementTree as ET
    out = []
    for chapter in ET.parse(BIBLE / f"{language}.xml").getroot().iter():
        if chapter.get("type") != "chapter":
            continue
        for seg in chapter.iter():
            if seg.get("type") == "verse" and seg.text:
                for word in seg.text.split():
                    plain = re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", word.lower()))
                    if plain:
                        out.append((chapter.get("id"), plain))
        if len(out) > limit:
            break
    return out


def slots(word):
    """five slot strings, or None when the word does not conform."""
    seq = units(word)
    kinds = "".join("K" if u in CORE else "M" if u in MANTLE else "C" for u in seq)
    cores = kinds.count("K")
    if cores > 1:
        return None
    if cores == 1:
        m = re.fullmatch(r"(C*)(M*)(K)(M*)(C*)", kinds)
        if not m:
            return None
        cut = [m.span(i) for i in range(1, 6)]
    else:
        m = re.fullmatch(r"(C*)(M*)(C*)", kinds)
        if not m:
            return None
        if m.group(2):
            cut = [m.span(1), (0, 0), (0, 0), m.span(2), m.span(3)]
        else:
            cut = [(0, 0)] * 4 + [(0, len(seq))]
    return tuple("".join(seq[a:b]) for a, b in cut)
