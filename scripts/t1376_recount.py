"""T1376: independent recount of T158 (first-line word length). Standard library only."""
import json
import os
import random
import re
import sys
from fractions import Fraction

CONV = {
    "braces": "keep",     # keep | delete: letters inside {...}
    "glyph": "token",     # token | char
    "pages": "strict",    # strict | all
    "words": "az",        # az | loose
    "latin_words": 60000,  # words read from the Latin text before filtering to whole paragraphs
    "latin_filter": "az",
    "null": "any",        # any | later  (later: pseudo-first line drawn among lines 2+)
    "draws": 1000,
    "seed": "",
    "minlines": "2",      # 1 | 2: drop one-line paragraphs
    "at_start": "1",      # 1: a locus marker @ also starts a paragraph
    "at_words": "drop",   # keep | drop: words holding @NNN; units
    "gap": "gap",        # join | gap: <-> between words
    "latin_rule": "exclusive",  # floor | exclusive: paragraphs = len(range(0, n - 40, 40))
    "latin": "letters",        # ws | letters: Latin words split at every non-letter, NFC
    "rng": "own",         # own | randrange9: replay of random.Random(9).randrange
}

HDR = re.compile(r"^<(f[^>.,\s]*)>\s*<!(.*)>")
LOC = re.compile(r"^<(f[^>.,\s]*)\.(\d+)[^,>]*,([^>]*)>\s*(.*)$")
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|[a-z]")
GOOD = re.compile(r"^(?:[a-z]|@\d+;)+$")


def lower_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def glyphs(word, conv):
    if conv["glyph"] == "token":
        return len(TOK.findall(word))
    return len(re.findall(r"@\d+;|.", word))


def clean(text, conv):
    start = "<%>" in text
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    if conv["gap"] == "gap":
        text = text.replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    if conv["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    return start, text


def words_of(text, conv):
    out = []
    for w in re.split(r"[.,\s]+", text):
        if not w:
            continue
        if conv["words"] == "az" and not GOOD.match(w):
            continue
        if conv["at_words"] == "drop" and "@" in w:
            continue
        out.append(w)
    return out


def read_zl(path, conv):
    """-> {'A': [paragraph], 'B': [...]}; paragraph = list of lines; line = list of glyph counts."""
    paras = {"A": [], "B": []}
    lang = None
    page_ok = False
    page_new = False
    pending = False
    cur = None
    p_loci = 0
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            m = HDR.match(raw)
            if m:
                name = m.group(1)
                lm = re.search(r"\$L=(\w)", m.group(2))
                lang = lm.group(1) if lm else None
                page_ok = bool(re.match(r"^f\d+[rv]\d?$", name)) or conv["pages"] == "all"
                page_new = True
                pending = False
                cur = None
                continue
            m = LOC.match(raw)
            if not m or not page_ok or lang not in paras:
                continue
            marker_type = m.group(3)
            if len(marker_type) < 2 or marker_type[1] != "P":
                continue
            p_loci += 1
            start, text = clean(m.group(4), conv)
            if start or page_new or (conv["at_start"] == "1" and marker_type[0] == "@"):
                pending = True
            page_new = False
            ws = words_of(text, conv)
            if not ws:
                continue
            if pending or cur is None:
                cur = []
                paras[lang].append(cur)
                pending = False
            cur.append([glyphs(w, conv) for w in ws])
    assert p_loci > 0
    return paras


def stats(paras):
    """per paragraph: list of (words, glyph sum) per line, first word of each line excluded"""
    out = []
    for para in paras:
        out.append([(len(l) - 1, sum(l[1:])) for l in para])
    return out


def observed(st):
    nf = sf = nr = sr = 0
    for lines in st:
        n, s = lines[0]
        nf += n
        sf += s
        for n, s in lines[1:]:
            nr += n
            sr += s
    return nf, Fraction(sf, nf), nr, Fraction(sr, nr)


def pad_first(st, pad):
    return [[(lines[0][0], lines[0][1] + pad * lines[0][0])] + lines[1:] for lines in st]


def null(st, row, conv):
    rng = random.Random(9 if conv["rng"] == "randrange9" else "t1376:" + row + conv["seed"])
    tn = sum(n for lines in st for n, s in lines)
    ts = sum(s for lines in st for n, s in lines)
    ob = observed(st)
    obs = float(ob[1] - ob[3])
    hits = 0
    vals = []
    for _ in range(conv["draws"]):
        nf = sf = 0
        for lines in st:
            L = len(lines)
            if conv["rng"] == "randrange9":
                k = rng.randrange(L)
            elif conv["null"] == "later" and L > 1:
                k = 1 + int(rng.random() * (L - 1))
            else:
                k = int(rng.random() * L)
            n, s = lines[k]
            nf += n
            sf += s
        stat = sf / nf - (ts - sf) / (tn - nf)
        vals.append(stat)
        if stat >= obs - 1e-12:
            hits += 1
    mean = sum(vals) / len(vals)
    sd = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    return hits, (hits + 1) / (conv["draws"] + 1), mean, sd


def read_latin(path, conv):
    import html
    text = open(path, encoding="utf-8").read()
    segs = re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", text, flags=re.S)
    words = []
    for s in segs:
        if conv["latin"] == "letters":
            import unicodedata
            cur = []
            for ch in unicodedata.normalize("NFC", html.unescape(s).lower()):
                if unicodedata.category(ch)[0] in "LM":
                    cur.append(ch)
                elif cur:
                    words.append("".join(cur)); cur = []
            if cur:
                words.append("".join(cur))
        else:
            words.extend(html.unescape(s).lower().split())
    words = words[: conv["latin_words"]]
    if conv["latin_filter"] == "az":
        words = [w for w in words if re.match(r"^[a-z]+$", w)]
    npara = len(words) // 40 if conv["latin_rule"] == "floor" else len(range(0, len(words) - 40, 40))
    paras = []
    for i in range(npara):
        chunk = words[i * 40:(i + 1) * 40]
        paras.append([[len(w) for w in chunk[j * 8:(j + 1) * 8]] for j in range(5)])
    return paras, len(words)


def row(name, st, conv, pad=0):
    st = pad_first(st, pad) if pad else st
    nf, mf, nr, mr = observed(st)
    hits, p, nmean, nsd = null(st, name, conv)
    return {
        "row": name, "paragraphs": len(st), "first_n": nf, "first_mean": float(mf),
        "rest_n": nr, "rest_mean": float(mr), "diff": float(mf - mr),
        "hits": hits, "p": p, "null_mean": nmean, "null_sd": nsd,
        "first_mean_2dp": "%.2f" % float(mf), "rest_mean_2dp": "%.2f" % float(mr),
        "diff_2dp": "%.2f" % float(mf - mr),
    }


def run(dl, conv):
    rows = []
    zl = read_zl(os.path.join(dl, "ivtff", "ZL3b-n.txt"), conv)
    for lang, label in (("A", "Voynich A"), ("B", "Voynich B")):
        paras = [p for p in zl[lang] if len(p) >= int(conv["minlines"])]
        rows.append(row(label, stats(paras), conv))
    lat, nw = read_latin(os.path.join(dl, "bible", "Latin.xml"), conv)
    rows.insert(0, row("Latin, first line padded (control)", stats(lat), conv, pad=1))
    return rows


def main(argv):
    lower_priority()
    dl, out = argv[1], argv[2]
    conv = dict(CONV)
    i = 3
    while i < len(argv):
        if argv[i] == "--set":
            k, v = argv[i + 1].split("=")
            conv[k] = int(v) if k in ("latin_words", "draws") else v
            i += 2
        else:
            raise SystemExit("bad arg " + argv[i])
    rows = run(dl, conv)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as fh:
        json.dump({"conv": conv, "rows": rows}, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for r in rows:
        print(r["row"], r["first_n"], r["first_mean_2dp"], r["rest_n"], r["rest_mean_2dp"],
              r["diff_2dp"], "diff=%.16g" % r["diff"], "hits=%d p=%.6f" % (r["hits"], r["p"]),
              "paras=%d" % r["paragraphs"])


if __name__ == "__main__":
    main(sys.argv)
