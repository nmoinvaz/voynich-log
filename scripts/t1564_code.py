"""Stage 2 of the T325 recount: the reviewed code's conventions, one switch each.
Usage: t1564_code.py DL OUT SEED|replay [--off SWITCH] [TEXT:LANG ...]"""
import collections
import html
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1564_blind as blind
import t1564_core as core

SWITCHES = ("rosettes", "tilde", "paragraph", "uppercase", "hplace", "lineclass", "vplace",
            "rankfrom", "rankkey", "selfpair", "singletons", "lencap", "nwcap", "latinfold",
            "latinstart", "latinletters", "planted", "negative", "linestyle")
on = dict.fromkeys(SWITCHES, True)


def load(path):
    lang, section, rows = {}, {}, []
    for raw in open(path, encoding="utf-8"):
        page = r"f\d+[rv]\d?" if on["rosettes"] else r"f\w+"
        h = re.match(rf"<({page})>\s*<!(.*)>", raw)
        if h:
            head = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            lang[h[1]], section[h[1]] = head.get("L"), head.get("I")
            continue
        m = re.match(rf"<({page})\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if not on["tilde"]:
            t = t.replace("<~>", ".")
        start, end = "<%>" in t or (on["paragraph"] and m[2] == "@"), "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        if not on["uppercase"]:
            t = t.lower()
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            rows.append((lang.get(m[1]), m[1], section.get(m[1]), words, start, end))
    return rows


def build(rows, language):
    lines, n_para, page = [], -1, None
    para_open = False
    for lg, pg, sec, words, start, end in rows:
        if lg != language:
            continue
        if start or not para_open or pg != page:
            n_para, page, para_open = n_para + 1, pg, True
        lines.append({"para": n_para, "section": sec, "words": words})
        if end and not on["paragraph"]:
            para_open = False
    return lines


def latin_words(path):
    if not on["latinfold"]:
        return core.pliny(path)
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">',
                     Path(path).read_text(encoding="utf-8"))
    out = []
    for n, body in zip(parts[1::2], parts[2::2]):
        if 20 <= int(n) <= 27:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body,
                       flags=re.S)
            t = re.sub(r"<[^>]+>", " ", t)
            out += re.findall(r"[a-z]+", html.unescape(t).lower().replace("j", "i").replace("v", "u"))
    return out


def latin(lines, words, language):
    i = 60000 if language == "B" and on["latinstart"] else 0
    out = []
    for ln in lines:
        out.append([words[(i + k) % len(words)] for k in range(len(ln["words"]))])
        i += len(ln["words"])
    return core.with_words(lines, out)


def posclass(k, n):
    if k == 0:
        return "first"
    if k == n - 1:
        return "last"
    if on["hplace"]:
        return "second" if k == 1 else "mid"
    return "middle"


def lineclass(li, n):
    return "pfirst" if li == 0 else "plast" if li == n - 1 and on["lineclass"] else "other"


def negative(lines, rnd):
    new = [list(ln["words"]) for ln in lines]
    groups = collections.defaultdict(list)
    j = 0
    for para in core.paragraphs(lines):
        for li, ln in enumerate(para):
            for k in range(len(ln["words"])):
                key = (ln["para"], posclass(k, len(ln["words"])), lineclass(li, len(para)))
                groups[key].append((j, k))
            j += 1
    for slots in groups.values():
        values = [lines[j]["words"][k] for j, k in slots]
        rnd.shuffle(values)
        for (j, k), w in zip(slots, values):
            new[j][k] = w
    return core.with_words(lines, new)


def linestyle(lines, rnd):
    out = []
    for ln in lines:
        words = list(ln["words"])
        if len(words) > 2:
            mid = words[1:-1]
            rnd.shuffle(mid)
            words = words[:1] + mid + words[-1:]
        out.append(words)
    return core.with_words(lines, out)


def planted(lines, rnd):
    common = collections.Counter(w[-1] for ln in lines for w in ln["words"]).most_common(6)
    finals = [glyph for glyph, _ in common]
    out = []
    for para in core.paragraphs(lines):
        new = [list(ln["words"]) for ln in para]
        for words in new:
            for k in range(1, len(words)):
                if len(words[k]) >= 2 and rnd.random() < 0.25:
                    words[k] = words[k][:-1] + (words[k - 1][-1],)
        for up, down in zip(new, new[1:]):
            a, b = up[-1], down[-1]
            if a[-1] == b[-1] and rnd.random() < 0.6:
                down[-1] = b[:-1] + (rnd.choice([x for x in finals if x != b[-1]]),)
        out.extend(core.with_words(para, new))
    return out


def pairings(lines, where):
    out = {p: ([], [], [], []) for p in core.PAIRS}

    def put(p, a, b, key, own):
        for lst, v in zip(out[p], (a, b, key, own)):
            lst.append(v)

    def vkey(sec, li, n):
        return (sec, min(li, 4) if on["vplace"] else li, li == n - 1)

    offset = 0
    for para in core.paragraphs(lines):
        spans = where[offset:offset + len(para)]
        offset += len(para)
        nl = len(para)
        for li, span in enumerate(spans):
            n = len(span)
            for k in (1, 2, 3):
                for i in range(n - k):
                    key = (para[li]["para"], posclass(i + k, n), lineclass(li, nl))
                    put(f"h{k}", span[i], span[i + k], key, range(span[i], span[i] + 1))
        for li in range(nl - 1):
            a, b = spans[li], spans[li + 1]
            sec = para[li]["section"]
            s = vkey(sec, li + 1, nl)
            for p, x, y in (("ss", a[0], b[0]), ("ee", a[-1], b[-1]), ("es", a[-1], b[0])):
                put(p, x, y, s, range(x, x + 1) if on["selfpair"] else a)
            for r in range(1 if on["rankfrom"] else 0, min(len(a), len(b))):
                key = s + ((min(r, 5), r == len(b) - 1) if on["rankkey"] else (r,))
                put("ab", a[r], b[r], key, range(a[r], a[r] + 1) if on["selfpair"] else a)
            if li + 2 < nl:
                put("ss2", a[0], spans[li + 2][0], vkey(sec, li + 2, nl),
                    range(a[0], a[0] + 1) if on["selfpair"] else a)
    return out


def permute(second, strata, own, rnd):
    if on["singletons"]:
        strata = [s for s in strata if len(s) > 1]
    return core.permute(second, strata, own, rnd)


def as_tuples(lines, letters):
    split = tuple if letters else lambda w: tuple(core.GLYPH.findall(w))
    return core.with_words(lines, [[split(w) for w in ln["words"]] for ln in lines])


def make(text, own, words, language, rnd):
    if text == "voynich":
        return as_tuples(own, False)
    if text == "latin":
        return as_tuples(latin(own, words, language), on["latinletters"])
    if text == "planted":
        if not on["planted"]:
            return as_tuples(core.planted(own, rnd), False)
        return planted(as_tuples(own, False), rnd)
    if text == "linestyle":
        if not on["linestyle"]:
            return as_tuples(core.shuffled(own, rnd, True), False)
        return linestyle(as_tuples(own, False), rnd)
    if not on["negative"]:
        return as_tuples(core.shuffled(own, rnd, False), False)
    return negative(as_tuples(own, False), rnd)


def screen(lines, rnd):
    return core.screen(lines, rnd, tok=list, pair=pairings, perm=permute,
                       len_cap=7 if on["lencap"] else 10**9, nw_cap=14 if on["nwcap"] else 10**9)


def main():
    args = sys.argv[1:]
    if "--off" in args:
        i = args.index("--off")
        on[args[i + 1]] = False
        del args[i:i + 2]
    dl, out, seed = Path(args[0]), Path(args[1]), args[2]
    wanted = args[3:] or [f"{t}:{lg}" for t in blind.TEXTS for lg in "AB"]
    out.mkdir(parents=True, exist_ok=True)
    rows = load(dl / "ivtff" / "ZL3b-n.txt")
    words = latin_words(dl / "pliny" / "phi0978.phi001.perseus-lat2.xml")
    for item in wanted:
        text, language = item.split(":")
        own = build(rows, language)
        if seed == "replay":
            base = 7 if language == "A" else 1007
            text_seed = base + int(text[3:]) if text.startswith("neg") else base
            null_seed = base + 13
        else:
            text_seed = f"{seed}:{text}:{language}:text"
            null_seed = f"{seed}:{text}:{language}:null"
        made = make(text, own, words, language, random.Random(text_seed))
        got, cells = screen(made, random.Random(null_seed))
        keep = cells if text == "voynich" else [c for c in cells if c["odd"]]
        doc = {"text": text, "lang": language, "seed": seed, "lines": len(made),
               "tokens": sum(len(ln["words"]) for ln in made),
               "odd": sum(c["odd"] for c in cells), "rows": got, "cells": keep}
        (out / f"{text}_{language}_s{seed}.json").write_text(json.dumps(doc, indent=0) + "\n")
        print(item, "seed", seed, "lines", doc["lines"], "tokens", doc["tokens"],
              "odd", doc["odd"], file=sys.stderr)


if __name__ == "__main__":
    main()
