"""T442 shared IVTFF reader for any transcription alphabet, and the EVA rendering of the native ones.

read(path) -> (meta, loci): meta = page -> header variables; loci = list of dicts in file order:
  page, num, loc (locator char), ltype (P0, Pt, Lc, ...), raw (text after the locus id), toks (list of unit tuples),
  seps (separator before each token: '.', ',', '-' for <-> or <~>, '' for the first), pstart, pend.
Units: '@nnn;' high-ascii codes and '?' are single units; every other character is one unit. Alternative readings
[a:b] resolve to a, ligature braces {..} are dropped (contents kept), comments <!..> and tags <@..> removed, as the
EVA loaders of t434_load and t328_gap_junction do.

render(path, table, out): write an IVTFF copy of a native file with each token's units replaced by their EVA strings
from table; units missing from the table become '?' (unreadable), so the token is not plain a-z and every loader
drops it, as ZL's high-ascii codes are dropped. Markup (<%>, <$>, <->, '.', ',', headers) is kept as it stands.
"""
import re
from pathlib import Path

HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
UNIT = re.compile(r"@\d{3};|.")


def clean_text(t):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"<!.*?>|<@[^>]*>", "", t)
    return re.sub(r"\{([^}]*)\}", r"\1", t)


def tokens(t):
    """(tokens as unit tuples, separators, pstart mark, pend mark) of a locus text."""
    pst, pen = "<%>" in t, "<$>" in t
    t = clean_text(t).replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", "\x01").replace("<~>", "\x01")
    t = re.sub(r"<[^>]*>", "", t)
    toks, seps, cur, sep = [], [], "", ""
    for ch in t + ".":
        if ch in ".,\x01":
            if cur: toks.append(tuple(UNIT.findall(cur))); seps.append(sep); sep = ""
            kind = {"\x01": "-", ".": ".", ",": ","}[ch]
            sep = kind if not sep or kind == "-" else sep
            cur = ""
        elif not ch.isspace():
            cur += ch
    return toks, seps, pst, pen


def read(path):
    meta, loci = {}, []
    for raw in open(path, encoding="utf-8"):
        h = HEAD.match(raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = LOCUS.match(raw.rstrip("\n"))
        if not m: continue
        toks, seps, pst, pen = tokens(m[5])
        loci.append(dict(page=m[1], num=int(m[2]), loc=m[3], ltype=m[4], raw=m[5], toks=toks, seps=seps,
                         pstart=pst or m[3] == "@", pend=pen))
    return meta, loci


def eva_word(units, table):
    return "".join(table.get(u, "?") for u in units)


def render(path, table, out):
    """IVTFF copy with native units replaced by EVA strings; markup and headers kept."""
    lines = []
    for raw in open(path, encoding="utf-8"):
        m = LOCUS.match(raw.rstrip("\n"))
        if not m: lines.append(raw.rstrip("\n")); continue
        t = m[5]; pieces = re.split(r"(<[^>]*>|[.,])", t); o = []
        for p in pieces:
            if not p or p.startswith("<") or p in ".,": o.append(p); continue
            p = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", p); p = re.sub(r"\{([^}]*)\}", r"\1", p)
            o.append("".join(table.get(u, "?") for u in UNIT.findall(p) if not u.isspace()))
        lines.append(raw[:m.start(5)] + "".join(o))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
