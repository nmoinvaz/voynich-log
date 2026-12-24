"""T1608 recount under the reviewed code's conventions. Own implementation; imports only the
blind pass for its note stripping and Fisher test. Usage: t1608_recount.py OUTDIR"""
import collections
import csv
import importlib.util
import math
import pathlib
import re
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
DL = pathlib.Path.home() / "Source/voynich-log/dl"


def blind_module():
    spec = importlib.util.spec_from_file_location("blind", HERE / "t1608_blind.py")
    source = (HERE / "t1608_blind.py").read_text().split("\nrun_dioscorides()\n")[0]
    module = importlib.util.module_from_spec(spec)
    exec(compile(source, "t1608_blind.py", "exec"), module.__dict__)
    return module


B = blind_module()


def bigram(words, alpha):
    pair, left = collections.Counter(), collections.Counter()
    for w in words:
        seq = ("^",) + tuple(w) + ("$",)
        pair.update(zip(seq, seq[1:]))
        left.update(seq[:-1])
    size = len({g for w in words for g in w}) + 2
    cache = {}

    def score(w):
        key = tuple(w)
        if key not in cache:
            seq = ("^",) + key + ("$",)
            cache[key] = sum(-math.log2((pair[a, b] + alpha) / (left[a] + alpha * size))
                             for a, b in zip(seq, seq[1:])) / (len(seq) - 1)
        return cache[key]
    return score


def cut_of(values):
    return sorted(values)[int(0.95 * len(values))]


def measure(toks, cut=None):
    """toks: (word, is_title, score). Odd = score at or above the top 5% of these tokens."""
    if cut is None:
        cut = cut_of([t[2] for t in toks])
    toks = [(w, title, value >= cut) for w, title, value in toks]
    counts = collections.Counter(t[0] for t in toks)
    title = [t for t in toks if t[1]]
    other = [t for t in toks if not t[1]]
    a, c = sum(t[2] for t in title), sum(t[2] for t in other)
    return {"n": len(title), "m": len(other), "odd": 100 * a / len(title), "else": 100 * c / len(other),
            "p": B.fisher_greater(a, len(title), c, len(other)),
            "hapax": 100 * sum(counts[t[0]] == 1 for t in title) / len(title),
            "hapax_else": 100 * sum(counts[t[0]] == 1 for t in other) / len(other)}


def show(name, r):
    print(f"{name}: title {r['n']} odd {r['odd']:.3f}% else {r['else']:.3f}% (n {r['m']}) p {r['p']:.4g} "
          f"hapax {r['hapax']:.3f}% / {r['hapax_else']:.3f}%")


def dioscorides(keep, alpha=0.5, letters="[α-ως]+", prefaces="first", minimum=6):
    raw = (DL / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    if not keep:
        raw = B.strip_notes(raw)
    parts = re.split(r'(<div type="textpart" subtype="chapter" n="[^"]*">)', raw)
    chapters = list(zip(parts[1::2], parts[2::2]))
    chapters = chapters[1:] if prefaces == "first" else [c for c in chapters if 'n="preface"' not in c[0]]
    out = []
    for _, body in chapters:
        text = unicodedata.normalize("NFD", re.sub(r"<[^>]*>", " ", body).lower())
        words = re.findall(letters, "".join(c for c in text if not unicodedata.combining(c)))
        if len(words) >= minimum:
            out.append(words)
    everything = [w for c in out for w in c]
    score = bigram(everything, alpha)
    cut = cut_of([score(w) for w in everything])
    toks = [(w, i == 0, score(w)) for c in out for i, w in enumerate(c)]
    result = measure(toks)
    result.update(words=len(everything), chapters=len(out), cut=cut,
                  recurs=100 * sum(c[0] in c[1:] for c in out) / len(out))
    return result


def read_zl(path, keep_braces):
    """locus -> (words with flags), paragraph loci only; page headers."""
    head, loci = {}, {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            head[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        text = re.sub(r"<[^>]*>", lambda x: "." if x[0] == "<->" else "", m[3])
        parts = re.split(r"([.,])", text)
        words = []
        for i in range(0, len(parts), 2):
            piece = parts[i]
            word = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", piece)
            word = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", word).strip()
            if not re.fullmatch(r"[a-z]+", word):
                continue
            flags = {name for name, hit in (("alt", "[" in piece), ("lig", "{" in piece),
                                            ("rare", "@" in piece or "?" in piece),
                                            ("space", "," in (parts[i - 1] if i else "",
                                                              parts[i + 1] if i + 1 < len(parts) else "")))
                     if hit}
            words.append((word, flags))
        loci[m[1], int(m[2])] = words
    return head, loci


def voynich(keep_braces, alpha=0.5, model="B", rounded=True, strict_title=True, shared=False):
    head, zl = read_zl(DL / "ivtff/ZL3b-n.txt", keep_braces)
    _, it = read_zl(DL / "ivtff/IT2a-n.txt", keep_braces)
    lang = {p: h["L"] for p, h in head.items() if h.get("L") in ("A", "B")}
    keys = [k for k in zl if k[0] in lang and zl[k]]

    def glyphs(w):
        return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w))

    models, means = {}, {}
    for name in ("A", "B"):
        train = {"B": "B", "own": name, "both": "AB"}[model]  # the reviewed code scores A with B's model
        words = [glyphs(w) for k in keys if lang[k[0]] in train for w, _ in zl[k]]
        models[name] = bigram(words, alpha)
        own = [models[name](glyphs(w)) for k in keys if lang[k[0]] == name for w, _ in zl[k]]
        means[name] = sum(own) / len(own)
    toks = []
    line_no = collections.Counter()
    for k in sorted(keys, key=lambda k: (k[0], k[1])):
        page, name = k[0], lang[k[0]]
        li = line_no[page]
        line_no[page] += 1
        other = it.get(k)
        for wi, (word, flags) in enumerate(zl[k]):
            flags = set(flags)
            if other is None or len(other) != len(zl[k]):
                flags.add("split")
            elif other[wi][0] != word:
                flags.add("differs")
            value = models[name](glyphs(word))
            if rounded:
                value = round(value - means[name], 2)
            toks.append((word, page, li, wi, value, flags, head[page].get("I"), name))
    cut = cut_of([t[4] for t in toks])
    clean = [t for t in toks if not t[5]]
    out = {"words": len(toks), "cut": cut, "clean": len(clean)}
    for label, langs in (("A", "A"), ("B", "B"), ("herbal", "AB")):
        chosen = [t for t in clean if t[6] == "H" and t[7] in langs]
        first = {}
        for t in chosen:
            first.setdefault(t[1], (t[2], t[3]))
        out[label] = measure([(t[0], (t[2], t[3]) == first[t[1]] and (not strict_title or (t[2], t[3]) == (0, 0)),
                               t[4]) for t in chosen], cut if shared else None)
    return out


def places(value, spec):
    return format(value, spec)


def main(out):
    d = {keep: dioscorides(keep) for keep in (True, False)}
    v = {keep: voynich(keep) for keep in (True, False)}
    for keep, r in d.items():
        print(f"dioscorides notes {'kept' if keep else 'removed'}: words {r['words']} chapters {r['chapters']} "
              f"cut {r['cut']:.4f} title word recurs {r['recurs']:.3f}%")
        show("  chapter first", r)
    for keep, r in v.items():
        print(f"voynich braces {'kept' if keep else 'deleted'}: words {r['words']} clean {r['clean']} cut {r['cut']:+.2f}")
        for label in ("A", "B", "herbal"):
            show("  " + label, r[label])
    raw = (DL / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    spans = [m for m in re.finditer(r"<(/?)note\b[^>]*>", raw)]
    depth = nested = 0
    for m in spans:
        if m[1]:
            depth -= 1
        else:
            nested += depth > 0
            depth += 1
    footnte = raw.count('type="footnte"')
    print(f"notes nested {nested}, typed footnte {footnte}")

    w, x, h, old = d[False], d[True], v[True]["herbal"], v[False]["herbal"]
    passes = w["odd"] > w["else"] and w["p"] < 0.01
    call = "control-failed" if not passes else "supported" if h["p"] < 0.01 else "refuted"
    old_call = "control-failed" if not passes else "supported" if old["p"] < 0.01 else "refuted"
    print(f"F149 call without footnotes: {call}; with braces deleted: {old_call}")

    rows = []

    def row(name, logged, mine, tolerance, deciding, ok=None):
        ok = logged == mine if ok is None else ok
        rows.append([name, logged, mine, tolerance, "yes" if deciding else "no", "pass" if ok else "FAIL"])

    def pct(name, logged, value, deciding=False, digits=1):
        row(name, f"{logged}%", f"{value:.{digits}f}%", f"{0.5 * 10 ** -digits:g}", deciding)

    row("words with footnotes", "169,889", f"{x['words']:,}", "exact", True)
    row("words without footnotes", "93,677", f"{w['words']:,}", "exact", True)
    row("chapters with footnotes", "834", str(x["chapters"]), "exact", True)
    row("chapters without footnotes", "834", str(w["chapters"]), "exact", True)
    pct("footnote share of words", "45", 100 * (x["words"] - w["words"]) / x["words"], digits=0)
    row("nested notes", "3", str(nested), "exact", False)
    row("notes typed footnte", "1", str(footnte), "exact", False)
    pct("chapter-first odd, without", "12.0", w["odd"], True)
    pct("odd elsewhere, without", "4.9", w["else"], True)
    row("p, without", "1.1e-15", f"{w['p']:.2g}", "5e-17", True)
    pct("chapter-first odd, with", "6.0", x["odd"])
    pct("odd elsewhere, with", "5.0", x["else"])
    row("p, with", ".11", f"{x['p']:.2f}".lstrip("0"), "0.005", False)
    pct("chapter-first hapax, with (8%)", "8", x["hapax"], digits=0)
    pct("chapter-first hapax, without", "40.4", w["hapax"])
    pct("Voynich herbal odd at title", "12.1", h["odd"], True)
    pct("Voynich herbal odd elsewhere", "5.0", h["else"], True)
    row("Voynich herbal p", ".025", f"{h['p']:.3f}".lstrip("0"), "0.0005", True)
    row("Voynich A p (misses p < .01)", "p >= .01", f"{v[True]['A']['p']:.3f}".lstrip("0"), "gate", False,
        v[True]["A"]["p"] >= 0.01)
    row("Voynich B p (misses p < .01)", "p >= .01", f"{v[True]['B']['p']:.3f}".lstrip("0"), "gate", False,
        v[True]["B"]["p"] >= 0.01)
    pct("Voynich herbal title hapax (78%)", "78", h["hapax"], digits=0)
    row("control passes without footnotes", "yes", "yes" if passes else "no", "gate", True)
    row("F149 call without footnotes", "refuted", call, "exact", True)
    pct("T154 title word recurs, with", "60.2", x["recurs"])
    pct("T154 title word recurs, without", "18.2", w["recurs"])
    row("T228 C stretch at word 100,000 is empty", "text ends at 93,677", f"text ends at {w['words']:,}", "exact", False)
    row("T215 words left after word 60,000", "33,677", f"{w['words'] - 60000:,}", "exact", False)
    for name, logged in (
            ("calls changed of 9", "1"), ("T094 control bands passing", "2 to 0 of 4"),
            ("T177 median", ".89 to .95"), ("T177 A, B, Timm", ".90, .87, .78"), ("T179 with a neighbor", "62.2% to 59.2%"),
            ("T200 second and other one-off", "5.8/10.5% to 8.3/9.7%"), ("T215 columns matching all 7", "none either way"),
            ("T215 drift in B at k = 1", "+.09 (p .025)"), ("T215 untuned misses B, A", "5 to 2, 2 to 4"),
            ("T215 values not reproduced", "27 of 78"), ("T215 k = 3 types per 10k", "4,700 to 5,100 against 3,707, 2,884"),
            ("T215 second run", "33 rows differ, 45 of 78 against 51"), ("T226 gain on coded Pliny", "+.085 to +.086"),
            ("T228 normalizer", "+.151 to +.319"), ("T154 Voynich recurrence", "14.7%, 1.1%")):
        rows.append([name, logged, "", "", "no", "not recounted"])
    for name, logged, mine in (
            ("F149 title words (braces deleted)", "59", str(old["n"])),
            ("F149 odd at title (braces deleted)", "11.9%", f"{old['odd']:.1f}%"),
            ("F149 odd elsewhere (braces deleted)", "5.0%", f"{old['else']:.1f}%"),
            ("F149 p (braces deleted)", "0.028", f"{old['p']:.3f}"),
            ("F149 title hapax (braces deleted)", "78.0%", f"{old['hapax']:.1f}%"),
            ("F149 hapax elsewhere (braces deleted)", "21.7%", f"{old['hapax_else']:.1f}%")):
        row(name, logged, mine, "last digit", False)
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T1402", "recount", "tolerance", "deciding", "pass"])
        writer.writerows(rows)
    for r in rows:
        if r[5] != "not recounted":
            print(" | ".join(r))

    print("\nsensitivity, Dioscorides without footnotes, one step changed")
    for name, kw in (("add-one smoothing", {"alpha": 1}), ("all Greek letters", {"letters": "(?:(?![\\W\\d_])[Ͱ-Ͽἀ-῿])+"}),
                     ("every preface left out", {"prefaces": "all"}), ("short chapters kept", {"minimum": 1})):
        r = dioscorides(False, **kw)
        print(f"{name}: words {r['words']} chapters {r['chapters']}")
        show("  ", r)
    print("\nsensitivity, Voynich herbal (braces kept), one step changed")
    for name, kw in (("one threshold over all words", {"shared": True}),
                     ("one threshold over all words, braces deleted", {"shared": True, "keep_braces": False}),
                     ("add-one smoothing", {"alpha": 1}), ("one model for A and B", {"model": "both"}),
                     ("each language's own model", {"model": "own"}),
                     ("each language's own model, braces deleted", {"model": "own", "keep_braces": False}),
                     ("scores not centered or rounded", {"rounded": False}), ("first clean word as title", {"strict_title": False})):
        r = voynich(**{"keep_braces": True, **kw})
        for label in ("A", "B", "herbal"):
            show(f"{name}, {label}", r[label])


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
