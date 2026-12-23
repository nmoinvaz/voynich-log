"""T1489 final pass: conventions taken from the reviewed code (read after the blind pass)."""
import re

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")


def zl(path, brace="keep"):
    """pages in folio order (number, id): id -> (lang, header attrs, list of glyph tuples)."""
    attrs, words = {}, {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            attrs[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", HDR.match(raw)[2]))
            attrs[h[1]]["lang"] = h[2]
            continue
        m = LOC.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if brace == "keep":
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        else:
            t = re.sub(r"\{[^}]*\}", "", t)
        t = t.replace(",", ".")
        w = [tuple(TOK.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        words.setdefault(m[1], [])
        words[m[1]] += w
    ids = sorted((p for p in words if p in attrs), key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    return [(p, attrs[p]["lang"], attrs[p], words[p]) for p in ids]


def pliny(path, books=range(20, 28)):
    import html
    s = open(path, encoding="utf-8").read()
    out = []
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    for n, body in zip(parts[1::2], parts[2::2]):
        if int(n) in books:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
            t = re.sub(r"<[^>]+>", " ", t)
            out += re.findall(r"[a-z]+", html.unescape(t).lower().replace("j", "i").replace("v", "u"))
    return [tuple(w) for w in out]


def timm(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.startswith("#"):
            out += [tuple(TOK.findall("".join(TOK.findall(w)))) for w in line.split()]
    return out


def cut(stream, sizes):
    out, i = [], 0
    for n in sizes:
        out.append(stream[i:i + n])
        i += n
    return out
