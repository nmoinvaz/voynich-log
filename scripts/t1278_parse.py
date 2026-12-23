"""T1278: independent parse of IVTFF files into junction pairs. Standard library only."""
import re, sys

GLYPH_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
LOCUS_RE = re.compile(r"^<(f[0-9a-z]+)\.(\d+)[a-z]*,([^>]*)>\s*(.*)$")
PAGE_RE = re.compile(r"^<(f[0-9a-z]+)>\s+<!(.*)>")
OPT = dict(comma="space", gap_tilde=False, ql="drop")


def clean_word(w):
    w = re.sub(r"<![^>]*>", "", w)
    w = w.replace("'", "")
    w = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", w)
    w = w.replace("{", "").replace("}", "")
    return w


def readable(w):
    return bool(w)


def glyphs(w):
    return GLYPH_RE.findall(w)


def parse_file(path, comma="space", gap_tilde=False):
    """Return list of pages: dict(page, lang, lines=[(page, lineno, locus, words, par_end)]).
    words is a list of tokens; a token '<->' marks a gap."""
    pages = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if raw.startswith("#") or not raw.strip():
                continue
            m = PAGE_RE.match(raw)
            if m:
                lang = re.search(r"\$L=(\S+)", m.group(2))
                cur = dict(page=m.group(1), lang=lang.group(1) if lang else "", lines=[])
                pages.append(cur)
                continue
            m = LOCUS_RE.match(raw)
            if not m or cur is None:
                continue
            page, ln, loc, text = m.groups()
            if not loc.split(",")[-1].startswith("") or "P" not in loc[1:2]:
                continue
            par_end = "<$>" in text
            par_start = "<%>" in text
            text = text.replace("<%>", "").replace("<$>", "")
            text = re.sub(r"<!([^>]*)>", "", text)
            text = text.replace("<->", " <-> ")
            text = text.replace("<~>", " <~> " if gap_tilde else " <~> ")
            text = re.sub(r"@\d+;", "@", text)
            sep = "," if comma == "space" else ""
            if comma == "space":
                text = text.replace(",", ".")
            else:
                text = text.replace(",", "")
            toks = []
            for chunk in text.split():
                if chunk in ("<->", "<~>"):
                    toks.append(chunk)
                    continue
                for w in chunk.split("."):
                    if w == "":
                        continue
                    toks.append(w)
            # a gap mark glued to words: split already by spaces added
            toks = [t if t in ("<->", "<~>") else clean_word(t) for t in toks]
            toks = [t for t in toks if t != ""]
            cur["lines"].append((page, int(ln), loc, toks, par_end, par_start))
    return pages


def pairs_from(pages, langs, kinds=("lb", "stem", "inline"), gap_tilde=False):
    """Return dict kind -> list of (page, lastglyph, firstglyph, locator)."""
    out = {k: [] for k in kinds}
    for pg in pages:
        if pg["lang"] not in langs:
            continue
        lines = pg["lines"]
        for i, (page, ln, loc, toks, pend, pstart) in enumerate(lines):
            # in-line and stem
            for a, b in zip(toks, toks[1:]):
                gaps = ("<->", "<~>") if gap_tilde else ("<->",)
                if a in ("<->", "<~>") or b in ("<->", "<~>"):
                    continue
            for j in range(len(toks) - 1):
                a, b = toks[j], toks[j + 1]
                if a in ("<->", "<~>") or b in ("<->", "<~>"):
                    continue
                if readable(a) and readable(b):
                    out.get("inline", []).append((page, glyphs(a)[-1], glyphs(b)[0], f"{page}.{ln}:{j}")) if "inline" in out else None
            for j in range(1, len(toks) - 1):
                if toks[j] == "<->" or (gap_tilde and toks[j] == "<~>"):
                    a, b = toks[j - 1], toks[j + 1]
                    if a in ("<->", "<~>") or b in ("<->", "<~>"):
                        continue
                    if readable(a) and readable(b) and "stem" in out:
                        out["stem"].append((page, glyphs(a)[-1], glyphs(b)[0], f"{page}.{ln}:{j}"))
            if "lb" in out and not pend and i + 1 < len(lines) and not (lines[i + 1][5] or lines[i + 1][2][:1] == "@"):
                nxt = lines[i + 1]
                lt = [t for t in toks if t not in ("<->", "<~>")]
                nt = [t for t in nxt[3] if t not in ("<->", "<~>")]
                if lt and nt and readable(lt[-1]) and readable(nt[0]):
                    out["lb"].append((page, glyphs(lt[-1])[-1], glyphs(nt[0])[0], f"{page}.{ln}>{nxt[1]}"))
    return out


def unmarked(prs):
    return [p for p in prs if p[1] != "m" and p[2] not in ("d", "s", "t", "y")]
