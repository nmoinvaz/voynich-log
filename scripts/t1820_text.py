"""T1820: the window's texts: Bible words per letter model, control passages, manuscript parts and Timm lines.
Plan: results/t1820/plan.md."""
import collections, csv, functools, html, random, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
import t1808_lm as M  # noqa: E402
import t1809_decode as D  # noqa: E402
import t381_clean_decode as C  # noqa: E402
sys.argv = argv

BIBLE = dict(latin="Latin", herbal="Latin", italian="Italian", german="German", czech="Czech", french="French",
             spanish="Spanish", greek="Greek", hebrew="Hebrew", coptic="Coptic-NT")
MODELS = tuple(BIBLE)
TEXTS = ("asis", "mr", "kt")
PARTS = ("A", "B")
SKIP, PASSAGE = 30000, 56000
LATIN = set("abcdefghijklmnopqrstuvwxyz")
OWN = dict(greek={chr(c) for c in range(0x3b1, 0x3ca)}, hebrew={chr(c) for c in range(0x5d0, 0x5eb)},
           coptic={chr(c) for c in (*range(0x2c80, 0x2d00), *range(0x3e2, 0x3f0))})
BASE = str.maketrans("ςךםןףץ", "σכמנפצ")  # final forms to their letters
SEG = r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>"""


@functools.lru_cache(maxsize=None)
def bible(bibles, model):
    """(kept words, the index of each book's first word) of a model's Bible, in at most 23 letters."""
    name = BIBLE[model]
    raw = (Path(bibles) / f"{name}.xml").read_text(encoding="utf-8")
    seen, words, books = [], [], {}
    own = OWN.get(model, LATIN)
    for book, seg in re.findall(SEG, raw, flags=re.S):
        books.setdefault(book, len(words))
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            seen.append(w)
            w = clean(w).translate(BASE)
            if w and own.issuperset(w):
                words.append(w)
    assert seen == bible_u(Path(bibles), name), "verses are not read as bible_u reads them"
    count = collections.Counter(c for w in words for c in w)
    if len(count) > 23:
        rank = sorted(count, key=lambda c: (-count[c], c))
        merged = str.maketrans({c: rank[22] for c in rank[23:]})
        words = [w.translate(merged) for w in words]
    return tuple(words), books


def span(words, start):
    """The end of the passage that starts at this word and holds PASSAGE letters."""
    n = 0
    for i in range(start, len(words)):
        n += len(words[i])
        if n >= PASSAGE:
            return i + 1
    raise ValueError("the passage runs past the Bible")


def fold(words, model):
    return [w.translate(M.FOLD) for w in words] if model == "herbal" else list(words)


def passage(bibles, model):
    """The control passage's words."""
    words, books = bible(str(bibles), model)
    start = books["HEB" if model == "herbal" else "ROM"]
    return fold(words[start:span(words, start)], model)


def training(bibles, model):
    """The Bible's training words: all after the first SKIP, without the control passages."""
    words, books = bible(str(bibles), model)
    heads = ("ROM", "HEB") if BIBLE[model] == "Latin" else ("ROM",)
    held = set()
    for book in heads:
        held.update(range(books[book], span(words, books[book])))
    return fold([w for i, w in enumerate(words) if i >= SKIP and i not in held], model)


def vocabulary(bibles, dl, model):
    """The words the lexicon and the space model are built from."""
    out = training(bibles, model)
    if model == "herbal":
        out += [w.translate(M.FOLD) for s in M.SOURCES for c in M.split(str(dl), s)[0] for w in c]
    return out


def letter_text(bibles, dl, model):
    """The solver's training letters."""
    return M.domain_letters(str(dl), True) if model == "herbal" else "".join(training(bibles, model))


# manuscript and stand-in lines: (lines of glyph-tuple words, one paragraph-first flag per line)

def first_lines(dl):
    text = (Path(dl) / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8")
    return {m[1] for m in re.finditer(r"(?m)^<(f\w+\.\w+),[^>]*>.*<%>", text)}


def consensus(dl):
    with open(Path(dl) / "t1802_consensus/consensus.tsv", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)


def folio(locus):
    return int(re.match(r"f(\d+)", locus)[1])


def reserved(dl):
    folios = sorted({folio(r["locus"]) for r in consensus(dl)})
    return sorted(random.Random("1820-reserved").sample(folios, round(.2 * len(folios))))


def manuscript(dl, part, held):
    """The part's readable words, a line per locus, without the folios in held. Also the words per reserved folio."""
    lines, open_word, locus, left = [], [], None, collections.Counter()
    head = first_lines(dl)
    firsts = []
    for r in consensus(dl):
        if r["language"] != part:
            continue
        if r["locus"] != locus:
            assert not open_word, "a locus did not end with an 'end' space"
            locus = r["locus"]
            lines.append([])
            firsts.append(locus in head)
        open_word += D.UNITS.findall(r["consensus"])
        if r["space"] not in ("all", "end"):
            continue
        if open_word and D.readable(open_word):
            if folio(locus) in held:
                left[folio(locus)] += 1
            else:
                lines[-1].append(tuple(open_word))
        open_word = []
    keep = [i for i, ln in enumerate(lines) if ln]
    return [lines[i] for i in keep], [firsts[i] for i in keep], left


def transform(lines, firsts, text):
    if text == "asis":
        return [list(ln) for ln in lines]
    return [C.clean_words(ln, first, "kt" if text == "kt" else "clean") for ln, first in zip(lines, firsts)]


def cut(lines, n):
    out = []
    for ln in lines:
        if n <= 0:
            break
        out.append(ln[:n])
        n -= len(out[-1])
    return out


def timm(path):
    """A Timm text's lines of glyph words."""
    out = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        words = [tuple(D.GLYPH.findall(w)) for w in ln.split()]
        assert [("".join(w)) for w in words] == ln.split(), "a Timm word holds something other than glyphs"
        out.append(words)
    return out
