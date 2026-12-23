"""T1499: recount under the reviewed code's conventions, with checks. Usage: t1499_judge.py DL_DIR OUT_DIR

Rebuilt from a reading of t109_112.py, mx.py, t106_verse.py and vx.py; none of them is imported.
"""
import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
import t1499_recount as own  # noqa: E402

TOKEN = r"[^\W\d_]+|[.;:?!,\u00b7\u0387\u037e]"
MARKS = set(".;:?!\u00b7\u0387\u037e")
KINDS = ("sentence", "comma")
TEXTS = ("apicius", "herodotus", "dioscorides", "dante")

CODE = {
    "cap": 60000,        # tokens per file
    "fold": False,       # accents and final sigma kept
    "tagspace": True,    # a tag becomes a space
    "chrome": True,      # Apicius page head and closing link table kept
    "teidrop": False,    # <head> and <sic> text kept
    "page": 300,         # no pair across a 300-word page edge
    "first": False,      # Dante's first verse line skipped
    "headings": True,    # Dante's indented headings and table lines kept
    "cp1252": False,     # cp1252 pages read as UTF-8 with replacement characters
}

REPORTED = {  # words, sentence kept, sentence pairs, comma kept, comma pairs
    "apicius": (7703, 177, 993, 199, 1416),
    "herodotus": (53428, 19, 2844, 19, 3701),
    "dioscorides": (52057, 15, 3201, 17, 4712),
    "dante": (101975, 9, 6170, 20, 8442),
}
VOYNICH = {"A": (-9, 1443), "B": (6, 2385)}


def toks(text, rule):
    text = text.lower()
    if rule["fold"]:
        text = own.fold(text)
    else:
        text = unicodedata.normalize("NFC", text)
    return re.findall(TOKEN, text)


def markup(raw, rule):
    raw = raw[raw.find("<body"):] if "<body" in raw else raw
    raw = re.sub(r"<note.*?</note>", " ", raw, flags=re.S)
    if rule["teidrop"]:
        raw = re.sub(r"(?s)<(head|sic)\b[^>]*(?<!/)>.*?</\1>", " ", raw)
    return html.unescape(re.sub(r"<[^>]+>", " " if rule["tagspace"] else "", raw))


def prose(path, rule):
    raw = path.read_text(encoding="utf-8", errors="replace")
    if rule["cp1252"] and "\ufffd" in raw:
        raw = path.read_text(encoding="cp1252").replace("\u00ad", "")
    if not rule["chrome"]:
        raw = re.sub(r"(?is)<p\s+class=pagehead>.*?</p>|<table.*?</table>", " ", raw)
    return toks(markup(raw, rule), rule)[:rule["cap"]]


def dante_lines(dl, rule):
    text = (dl / "verse/dante.txt").read_text(encoding="utf-8")
    start = text.index("Nel mezzo del cammin")
    if rule["first"]:
        start = text.rindex("\n", 0, start) + 1
    text = text[start:text.index("*** END OF")]
    if not rule["headings"]:
        text = text[:text.index("TAVOLA DEI CARATTERI SPECIALI")]
    text = text.lower().replace("'", " ").replace("\u2019", " ")
    lines = [l for l in text.splitlines() if l.startswith("  ")]
    if not rule["headings"]:
        lines = [l for l in lines if "\u2022" not in l and l.strip() != l.strip().upper()]
    return lines


def stream(dl, name, rule):
    if name == "apicius":
        return sum((prose(dl / f"apicius/apicius{i}.shtml", rule) for i in range(1, 6)), [])
    if name != "dante":
        return prose(dl / name / f"{name}.xml", rule)
    return toks(" ".join(dante_lines(dl, rule)), rule)


def units(tokens):
    out, brk = [], ""
    for t in tokens:
        if t in MARKS:
            brk = "sentence"
        elif t == ",":
            brk = brk or "comma"
        else:
            out.append((brk, t))
            brk = ""
    return out


def split_pairs(pages):
    out = {"": [], "sentence": [], "comma": [], "line": []}
    for p in pages:
        for (_, u0), (b1, u1) in zip(p, p[1:]):
            out[b1].append((u0[-1], u1[0]))
    return out


def paged(tokens, rule):
    u = units(tokens)
    size = rule["page"] or len(u)
    return [u[i:i + size] for i in range(0, len(u), size)]


def pair_excess(pairs):
    """The reviewed statistic: plug-in MI less the mean of 5 shuffles seeded 0 to 4."""
    left = [a for a, _ in pairs]
    base = 0
    for seed in range(5):
        right = [b for _, b in pairs]
        random.Random(seed).shuffle(right)
        base += mi(list(zip(left, right)))
    return mi(pairs) - base / 5


def mi(pairs):
    n = len(pairs)
    a, b, ab = own.Counter(x for x, _ in pairs), own.Counter(y for _, y in pairs), own.Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def measure(cls, none, key):
    """Own 200-draw estimate, the seeded one-draw value, and both standard errors."""
    r = own.kept(cls, none, key)
    seeded = pair_excess(cls) / pair_excess(random.Random(1).sample(none, len(cls)))

    def se(draws, shuffles):
        n, m = r["class_coupling"], r["sample_mean"]
        return math.hypot(r["perm_sd"] / math.sqrt(shuffles) / m,
                          n * r["sample_sd"] / math.sqrt(draws) / m ** 2)

    return {"pairs": len(cls), "kept": 100 * r["kept"], "seeded": 100 * seeded,
            "se_own": 100 * se(own.DRAWS, own.SHUFFLES), "se_target": 100 * se(1, 5)}


def text_row(dl, name, rule, key):
    pages = paged(stream(dl, name, rule), rule)
    pairs = split_pairs(pages)
    row = {"words": sum(map(len, pages))}
    for kind in KINDS:
        row[kind] = measure(pairs[kind], pairs[""], f"{key} {name} {kind}")
    return row


def dante_inside(dl, rule, key):
    pairs = split_pairs([units(toks(l, rule)) for l in dante_lines(dl, rule)])
    return {kind: measure(pairs[kind], pairs[""], f"{key} inside {kind}") for kind in KINDS}


def dante_across(dl, rule):
    """Pairs of the joined stream that straddle a verse-line end."""
    flat = []
    for line in dante_lines(dl, rule):
        first = True
        brk = ""
        for t in toks(line, rule):
            if t in MARKS:
                brk = "sentence"
            elif t == ",":
                brk = brk or "comma"
            else:
                flat.append((brk, t, first))
                brk, first = "", False
        if brk:
            flat.append((brk, None, False))
    words, carry = [], ""
    for brk, word, first in flat:
        if word is None:
            carry = brk
            continue
        if "sentence" in (carry, brk):
            brk = "sentence"
        else:
            brk = brk or carry
        words.append((brk, word, first))
        carry = ""
    size = rule["page"]
    across = {"": [], "sentence": [], "comma": []}
    none = []
    for i in range(0, len(words), size):
        page = words[i:i + size]
        for (_, u0, _), (b1, u1, first) in zip(page, page[1:]):
            if first:
                across[b1].append((u0[-1], u1[0]))
            elif not b1:
                none.append((u0[-1], u1[0]))
    return {kind or "none": measure(v, none, f"across {kind}") for kind, v in across.items()}


def voynich(dl, discard):
    """Lines of each page; a pair runs from a line's last word to the next line's first."""
    lang, pages, last = {}, {"A": [], "B": []}, {}
    brace = r"<[^>]*>|\{[^}]*\}" if discard else r"<[^>]*>"
    for raw in (dl / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(brace, "", t)
        if not discard:
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        words = [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if not words:
            continue
        L = lang[m[1]]
        if last.get(L) != m[1]:
            pages[L].append([])
            last[L] = m[1]
        for k, w in enumerate(words):
            brk = "line" if k == 0 and pages[L][-1] else ""
            pages[L][-1].append((brk, re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w)))
    out = {}
    for L, p in pages.items():
        pairs = split_pairs(p)
        out[L] = measure(pairs["line"], pairs[""], f"voynich {L} {discard}")
    return out


VARIANTS = [
    ("cap", None, "cap of 60,000 tokens (words plus marks) per file", "whole files"),
    ("fold", True, "accents and final sigma kept", "accents removed, final sigma folded"),
    ("tagspace", False, "every tag becomes a space", "tags removed with no space"),
    ("chrome", False, "Apicius page heads and link tables kept", "both removed"),
    ("teidrop", True, "TEI <head> and <sic> text kept", "both dropped"),
    ("page", 0, "no pair across a 300-word page edge", "one unbroken stream"),
    ("first", True, "Dante's first verse line skipped", "kept"),
    ("headings", False, "Dante's indented headings and end table kept", "both removed"),
    ("cp1252", True, "Apicius cp1252 pages read as UTF-8 with replacement characters",
     "read as cp1252, soft hyphens deleted"),
]


def check(rows, name, target, value, tol, deciding, seeded, where):
    ok = abs(target - value) <= tol
    rows.append([name, target, f"{value:.3f}" if isinstance(value, float) else value,
                 f"{tol:.3f}" if tol else 0, "pass" if ok else "fail",
                 "yes" if deciding else "no", seeded, where])


def check_kept(rows, name, target, m, deciding, where):
    tol = 4 * math.hypot(m["se_target"], m["se_own"]) + 0.5
    check(rows, name, target, m["kept"], tol, deciding, f"{m['seeded']:.3f}", where)


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    lines = {name: f"results/t109_112.md:{n}" for name, n in zip(TEXTS, (28, 29, 30, 31))}
    result = {"code": {}, "variants": {}}
    rows = []

    for name in TEXTS:
        r = result["code"][name] = text_row(dl, name, CODE, "code")
        print("code", name, r["words"], *[(r[k]["pairs"], round(r[k]["kept"], 1),
              round(r[k]["seeded"], 1)) for k in KINDS], file=sys.stderr, flush=True)
        words, s_kept, s_pairs, c_kept, c_pairs = REPORTED[name]
        where = lines[name]
        joined = " (verse lines joined)" if name == "dante" else ""
        check(rows, f"{name} words{joined}", words, r["words"], 0, True, "", where)
        for kind, kept, pairs in (("sentence", s_kept, s_pairs), ("comma", c_kept, c_pairs)):
            check(rows, f"{name} {kind} pairs{joined}", pairs, r[kind]["pairs"], 0, True, "", where)
            check_kept(rows, f"{name} {kind} kept %{joined}", kept, r[kind], True, where)

    inside = result["dante_inside"] = dante_inside(dl, CODE, "code")
    for kind, target, pairs in (("sentence", 9, 6170), ("comma", 20, 8442)):
        check(rows, f"dante {kind} pairs (inside verse lines, as stated)", pairs,
              inside[kind]["pairs"], 0, True, "",
              lines["dante"] + "; scripts/t109_112.py:96-97")
        check_kept(rows, f"dante {kind} kept % (inside verse lines, as stated)", target,
                   inside[kind], True, lines["dante"] + "; scripts/t109_112.py:96-97")
    result["dante_across_line_ends"] = dante_across(dl, CODE)

    for label, discard in (("logged", True), ("current", False)):
        v = result[f"voynich_{label}"] = voynich(dl, discard)
        for L, (kept, pairs) in VOYNICH.items():
            deciding = label == "logged"
            where = f"results/t106.md (Voynich {L}); findings.csv F108"
            check(rows, f"voynich {L} line pairs ({label} brace reader)", pairs, v[L]["pairs"], 0,
                  False, "", where)
            check_kept(rows, f"voynich {L} kept % ({label} brace reader)", kept, v[L], deciding,
                       where)

    resets = sum(result["code"][n]["sentence"]["kept"] <= 50 for n in TEXTS[:3])
    check(rows, "prose texts keeping <=50% across sentence marks", 2, resets, 0, True, "",
          "results/t109_112.md:24-31")

    unstated = []
    for key, value, code_text, other_text in VARIANTS:
        rule = dict(CODE, **{key: value})
        names = TEXTS if key in ("fold", "page") else (
            ("dante",) if key in ("first", "headings") else
            ("apicius",) if key in ("chrome", "cp1252") else
            ("herodotus", "dioscorides") if key in ("cap", "teidrop") else TEXTS[:3])
        effect = []
        for name in names:
            v = text_row(dl, name, rule, key)
            result["variants"][f"{key} {name}"] = v
            base = result["code"][name]
            effect.append(f"{name}: words {base['words']} to {v['words']}; sentence "
                          f"{base['sentence']['kept']:.0f} to {v['sentence']['kept']:.0f}%; comma "
                          f"{base['comma']['kept']:.0f} to {v['comma']['kept']:.0f}%")
        unstated.append([code_text, other_text, " / ".join(effect)])
        print("variant", key, file=sys.stderr, flush=True)
    unstated.append(["one no-mark sample (seed 1) and 5 shuffles (seeds 0 to 4)",
                     "200 samples and 20 shuffles", "see the seeded and recount columns of checks.csv"])
    unstated.append(["Voynich: all paragraph loci, line pairs across paragraphs within a page, "
                     "unreadable words skipped so their neighbors pair, benched gallows one glyph",
                     "first pass: same paragraph only, no pair touching an unreadable word",
                     "first pass to recount: line pairs A 1289 to 1443, B 1952 to 2385; kept A 0 to -7%, B 2 to 8%"])
    unstated.append(["Voynich: brace groups deleted (reader when T106 was logged)",
                     "braces removed, letters kept (committed reader)",
                     "; ".join(f"{L}: {result['voynich_logged'][L]['kept']:.1f} to "
                               f"{result['voynich_current'][L]['kept']:.1f}%" for L in "AB")])

    out.mkdir(parents=True, exist_ok=True)
    (out / "judged.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n",
                                     encoding="utf-8")
    for fname, header, body in (
            ("checks.csv", ["name", "T111", "recount", "tolerance", "pass", "deciding",
                            "seeded_replay", "where"], rows),
            ("unstated.csv", ["code_convention", "other_reading", "effect"], unstated)):
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(body)


if __name__ == "__main__":
    main()
