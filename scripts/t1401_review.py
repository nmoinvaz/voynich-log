"""Recount under the reviewed code's conventions, flip each unstated step, write the checks.
Usage: t1401_review.py DL_DIR OUT_DIR"""
import csv
import html
import re
import sys
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from t1401_recount import bible, glyphs, share, words  # noqa: E402

PARA = r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)"
ANY = r"<(f\w+)\.\d+[^>]*>\s*(.*)"


def voynich(path, lang, paragraphs=True, braces=True, drawing_breaks=True,
            comma_breaks=True, rosettes=False):
    head = r"<(f\w+)>\s.*\$L=([AB])" if rosettes or not paragraphs else r"<(f\d+[rv]\d?)>\s.*\$L=([AB])"
    locus = ANY if not paragraphs else PARA.replace(r"(f\d+[rv]\d?)", r"(f\w+)") if rosettes else PARA
    langs, pages = {}, {}
    for line in open(path, encoding="utf-8"):
        h = re.match(head, line)
        if h:
            langs[h[1]] = h[2]
            continue
        m = re.match(locus, line)
        if not m or langs.get(m[1]) != lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2])
        t = t.replace("<->", "." if drawing_breaks else "")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if braces else "", t)
        t = t.replace(",", "." if comma_breaks else "")
        pages.setdefault(m[1], []).extend(w for w in t.split(".") if re.fullmatch(r"[a-z]+", w))
    return [w for p in pages.values() for w in p]


def greek(path, fold=True, notes=True, preface=False, short=False):
    raw = Path(path).read_text(encoding="utf-8")
    chapters = re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)
    out = []
    for ch in chapters[1 if preface else 2:]:
        if not notes:
            ch = re.sub(r"<note\b[^>]*?(?<!/)>.*?</note>", " ", ch, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]*>", " ", ch)).lower()
        if fold:
            t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
            found = re.findall(r"[α-ω]+", t)
        else:
            found = words(t)
        if short or len(found) > 5:
            out += found
    return out


def main(dl, out):
    zl = f"{dl}/ivtff/ZL3b-n.txt"
    dio = f"{dl}/dioscorides/dioscorides.xml"
    values, steps = {}, []

    def measure(step, variant, text, tokens, unit):
        n2, hit, _, _ = share(tokens, unit)
        steps.append([step, variant, text, n2, hit, f"{100 * hit / n2:.4f}"])
        return n2, f"{100 * hit / n2:.1f}"

    for lang in "AB":
        name = f"Voynich {lang}"
        values[name] = measure("reviewed", "-", name, voynich(zl, lang), glyphs)
        for step, variant, kw in (
                ("loci", "every locus, labels included", {"paragraphs": False}),
                ("brace letters", "deleted", {"braces": False}),
                ("drawing break <->", "joins the word", {"drawing_breaks": False}),
                ("comma", "joins the word", {"comma_breaks": False}),
                ("Rosettes page", "read", {"rosettes": True})):
            measure(step, variant, name, voynich(zl, lang, **kw), glyphs)
        measure("unit", "EVA characters", name, voynich(zl, lang), tuple)
    for name in ("Latin", "Italian"):
        values[name] = measure("reviewed", "-", name, bible(f"{dl}/bible/{name}.xml"), tuple)
    values["Greek"] = measure("reviewed", "-", "Greek", greek(dio), tuple)
    for step, variant, kw in (
            ("Greek accents", "kept", {"fold": False}),
            ("Greek footnotes", "removed", {"notes": False}),
            ("Greek preface", "read", {"preface": True}),
            ("Greek chapters of 5 words or fewer", "read", {"short": True})):
        measure(step, variant, "Greek", greek(dio, **kw), tuple)

    printed = {"Voynich A": (913, "99.9"), "Voynich B": (721, "99.7"), "Latin": (1049, "58.6"),
               "Italian": (822, "57.7"), "Greek": (1249, "62.2")}
    checks = []

    def check(name, target, got, tol, deciding, ok):
        checks.append([name, target, got, tol, "yes" if deciding else "no", ok])

    def verdict(ok):
        return "yes" if ok else "no"

    for text, (n, pct) in printed.items():
        check(f"{text} types with 2+ tokens", n, values[text][0], "exact", True,
              verdict(values[text][0] == n))
        check(f"{text} percent with a neighbor", pct, values[text][1], "last digit", True,
              verdict(values[text][1] == pct))
    for text, (_, pct) in printed.items():
        check(f"F181 {text} percent", pct, values[text][1], "last digit", False,
              verdict(values[text][1] == pct))
    langs = [float(values[x][1]) for x in ("Latin", "Italian", "Greek")]
    for lang in "AB":
        v = float(values[f"Voynich {lang}"][1])
        like = any(abs(v - g) <= 5 for g in (97.3, 99.2)) and all(v - x >= 10 for x in langs)
        check(f"call {lang}", "generator-like", "generator-like" if like else "not generator-like",
              "same call", True, verdict(like))
    check("F181 real languages", "about 60", " ".join(values[x][1] for x in ("Latin", "Italian", "Greek")),
          "none", False, "yes" if all(55 <= x <= 65 for x in langs) else "no")
    for text, n, pct in (("Timm", 962, "97.3"), ("Naibbe", 1173, "99.2")):
        check(f"{text} types with 2+ tokens", n, "", "as printed", False, "not checked")
        check(f"{text} percent with a neighbor", pct, "", "as printed", False, "not checked")

    for file, header, rows in (
            ("checks.csv", ["name", "T179", "recount", "tolerance", "deciding", "pass"], checks),
            ("steps.csv", ["step", "variant", "text", "types_2plus", "with_neighbor", "percent"], steps)):
        with open(f"{out}/{file}", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
