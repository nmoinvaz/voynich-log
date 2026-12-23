"""T1036: independent recount of T847 (equal-count word alignment). Standard library only."""
import json
import re
import sys

DEFAULT = {
    "break_gap": True,      # <-> and <~> split words
    "break_comma": True,    # ',' splits words like '.'
    "alt": "first",         # [a:b] reading: first or last
    "brace": "keep",        # {xy}: keep content, drop braces / unreadable
    "apos_unreadable": True,
    "strip_h": True,        # remove <@H=n> tags
    "tok": r"cth|ckh|cph|cfh|ch|sh|[a-z]",
    "section": "zl",        # ZL page $L
    "need_open": True,      # T653 needs readable first slot
    "ws": "keep",           # whitespace inside a line: keep (makes the word unreadable) or drop
}

LOCRE = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([@+*=&-])(P\w)>\s*(.*)$")
PAGERE = re.compile(r"^<(f\d+[rv]\d*)>\s*<!(.*)>")


def lower_priority():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def load_gc_table(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["GC"]


def read_file(path):
    """Return (lines, lang): lines[(page, n)] = raw text; lang[page] = $L value or None."""
    lines, lang = {}, {}
    with open(path, encoding="latin-1", newline="") as fh:
        for raw in fh:
            raw = raw.rstrip("\r\n")
            if raw.startswith("#"):
                continue
            m = PAGERE.match(raw)
            if m:
                lm = re.search(r"\$L=(\S)", m.group(2))
                lang[m.group(1)] = lm.group(1) if lm else None
                continue
            m = LOCRE.match(raw)
            if m:
                lines[(m.group(1), int(m.group(2)))] = m.group(5)
    return lines, lang


def words(text, cv):
    """Split a native text into raw word strings (before conversion)."""
    t = re.sub(r"<!.*?>", "", text)
    if cv["strip_h"]:
        t = re.sub(r"<@H=\d+>", "", t)
    t = t.replace("<%>", "").replace("<$>", "")
    if cv["break_gap"]:
        t = t.replace("<->", ".").replace("<~>", ".")
    else:
        t = t.replace("<->", "").replace("<~>", "")

    def alt(m):
        parts = m.group(1).split(":")
        return parts[0] if cv["alt"] == "first" else parts[-1]
    t = re.sub(r"\[([^\]]*)\]", alt, t)
    if cv["ws"] == "drop":
        t = re.sub(r"\s+", "", t)
    seps = r"[.,]" if cv["break_comma"] else r"\."
    return [w for w in re.split(seps, t) if w != ""]


def render_eva(word, cv):
    """EVA string for a ZL or IT word, or None if unreadable."""
    if "{" in word:
        if cv["brace"] == "unreadable":
            return None
        word = word.replace("{", "").replace("}", "")
    if cv["apos_unreadable"] and "'" in word:
        return None
    if re.fullmatch(r"[a-z]+", word):
        return word
    return None


def render_gc(word, table):
    out = []
    for ch in word:
        v = table.get(ch)
        if v is None or v == "?" or v == "":
            return None
        out.append(v)
    s = "".join(out)
    return s if re.fullmatch(r"[a-z]+", s) else None


def read_words(path, kind, cv, table=None):
    """{(page, n): [eva or None, ...]} for paragraph-text lines; and the page language map."""
    lines, lang = read_file(path)
    out = {}
    for key, text in lines.items():
        ws = words(text, cv)
        if kind == "gc":
            out[key] = [render_gc(w, table) for w in ws]
        else:
            out[key] = [render_eva(w, cv) for w in ws]
    return out, lang


def glyphs(word, cv):
    return re.findall(cv["tok"], word)


def spans(ws, cv):
    """Half-open glyph spans of each word; the stream is the glyph tuple of the whole line."""
    out, stream, pos = [], [], 0
    for w in ws:
        g = glyphs(w, cv)
        out.append((pos, pos + len(g)))
        stream.extend(g)
        pos += len(g)
    return out, tuple(stream)


def build_samples(zl, it, gc, lang, cv):
    """Return {'T653': [keys], 'T709': [keys]}; each key has a section."""
    s709, s653 = [], []
    for key in sorted(zl):
        if key not in it or key not in gc:
            continue
        sec = lang.get(key[0])
        if sec not in ("A", "B"):
            continue
        a, b, c = zl[key], it[key], gc[key]
        if not (len(a) == len(b) == len(c) > 0):
            continue
        s709.append((key, sec))
        ok = [x is not None and y is not None and z is not None for x, y, z in zip(a, b, c)]
        if (ok[0] or not cv["need_open"]) and any(ok[1:]):
            s653.append((key, sec))
    return {"T653": s653, "T709": s709}


def compare_pair(keys, zl, other, cv):
    """Count lost lines by reason and the span differences for one sample and pair."""
    r = dict(parent=len(keys), zl_only=0, other_only=0, both=0, stream=0, eligible=0,
             affected=0, slots=0, diff=0, starts=0)
    cases = []
    for key, _sec in keys:
        a, b = zl[key], other[key]
        ua, ub = None in a, None in b
        if ua and ub:
            r["both"] += 1
            continue
        if ua:
            r["zl_only"] += 1
            continue
        if ub:
            r["other_only"] += 1
            continue
        sa, ga = spans(a, cv)
        sb, gb = spans(b, cv)
        if ga != gb:
            r["stream"] += 1
            continue
        r["eligible"] += 1
        r["slots"] += len(sa)
        d = [i for i in range(len(sa)) if sa[i] != sb[i]]
        r["diff"] += len(d)
        r["starts"] += sum(1 for i in range(len(sa)) if sa[i][0] != sb[i][0])
        if d:
            r["affected"] += 1
            cases.append((key, d))
    return r, cases
