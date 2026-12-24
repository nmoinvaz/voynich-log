"""Blind first pass of the T1608 recount, written from the reports only."""
import collections
import math
import pathlib
import re
import unicodedata

DL = pathlib.Path.home() / "Source/voynich-log/dl"


def fisher_greater(a, n1, c, n2):
    k, total = a + c, n1 + n2

    def logc(n, r):
        return math.lgamma(n + 1) - math.lgamma(r + 1) - math.lgamma(n - r + 1)

    base = logc(total, k)
    return math.fsum(math.exp(logc(n1, x) + logc(n2, k - x) - base)
                     for x in range(a, min(n1, k) + 1))


def scores(words):
    pairs, first = collections.Counter(), collections.Counter()
    alphabet = {g for w in words for g in w} | {"$"}
    for w in words:
        seq = ("^",) + tuple(w) + ("$",)
        for a, b in zip(seq, seq[1:]):
            pairs[a, b] += 1
            first[a] += 1
    size = len(alphabet)
    cache = {}
    for w in set(words):
        seq = ("^",) + tuple(w) + ("$",)
        bits = -sum(math.log2((pairs[a, b] + 1) / (first[a] + size)) for a, b in zip(seq, seq[1:]))
        cache[w] = bits / (len(w) + 1)
    return [cache[w] for w in words]


def threshold(values):
    return sorted(values)[int(0.95 * len(values))]


def row(name, title, other, odd, words, counts):
    a = sum(odd[i] for i in title)
    c = sum(odd[i] for i in other)
    h1 = sum(counts[words[i]] == 1 for i in title)
    h2 = sum(counts[words[i]] == 1 for i in other)
    n1, n2 = len(title), len(other)
    print(f"{name}: title n {n1} odd {a} {100*a/n1:.3f}% else n {n2} odd {c} {100*c/n2:.3f}% "
          f"p {fisher_greater(a, n1, c, n2):.4g} hapax {100*h1/n1:.3f}% / {100*h2/n2:.3f}%")


def greek_words(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.findall(r"(?:(?![\W\d_])[\u0370-\u03ff\u1f00-\u1fff])+", text)


def strip_notes(xml):
    out, depth, pos = [], 0, 0
    for m in re.finditer(r"<note\b[^>]*?(/?)>|</note>", xml):
        if m.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                pos = m.end()
        elif not m.group(1):
            if depth == 0:
                out.append(xml[pos:m.start()] + " ")
            depth += 1
    out.append(xml[pos:])
    return "".join(out)


def dioscorides(keep_notes):
    xml = (DL / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    xml = xml[xml.index("<body>"):xml.index("</body>")]
    if not keep_notes:
        xml = strip_notes(xml)
    words, starts, chapters, pending = [], [], 0, 0
    for tok in re.split(r"(<[^>]*>)", xml):
        if tok.startswith("<div") and 'subtype="chapter"' in tok:
            chapters += 1
            pending += 'n="preface"' not in tok
        elif not tok.startswith("<"):
            new = greek_words(tok)
            if new and pending:
                starts += [len(words)] * pending
                pending = 0
            words += new
    return words, starts, chapters


def run_dioscorides():
    for keep in (True, False):
        words, starts, chapters = dioscorides(keep)
        values = scores(words)
        cut = threshold(values)
        odd = [v >= cut for v in values]
        counts = collections.Counter(words)
        chosen = set(starts)
        print(f"notes {'kept' if keep else 'removed'}: words {len(words)} chapter divs {chapters} "
              f"chapter firsts {len(starts)} threshold {cut:.4f}")
        row("  dioscorides", starts, [i for i in range(len(words)) if i not in chosen], odd, words,
            counts)


def ivtff(path, keep_braces):
    pages, lines = {}, {}
    for line in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[^.,>]+)>\s*<!(.*)>", line)
        if head:
            pages[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            continue
        locus = re.match(r"<(f[^.>]+)\.(\w+),[^>]*>\s*(.*)", line)
        if not locus:
            continue
        text = locus[3].replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        lines[locus[1], locus[2]] = tokens(text, keep_braces)
    return pages, lines


def tokens(text, keep_braces):
    flags_alt = "\x01"
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1] + flags_alt, text)
    text = re.sub(r"\{([^}]*)\}", lambda m: (m[1] if keep_braces else "") + "\x02", text)
    text = re.sub(r"@\d+;", "\x03", text)
    parts = re.split(r"([.,])", text.strip())
    out = []
    for i in range(0, len(parts), 2):
        raw = parts[i].strip()
        flags = set()
        if "\x01" in raw:
            flags.add("alt")
        if "\x02" in raw:
            flags.add("lig")
        if "\x03" in raw:
            flags.add("rare")
        if (i and parts[i - 1] == ",") or (i + 1 < len(parts) and parts[i + 1] == ","):
            flags.add("space")
        word = re.sub(r"[\x01\x02]", "", raw).lower()
        word = re.sub(r"[^a-z?\x03]", "", word)
        if word:
            out.append((word, flags))
    return out


def glyphs(word):
    return re.findall(r"cth|ckh|cph|cfh|ch|sh|.", word)


def run_voynich(keep_braces):
    pages, zl = ivtff(DL / "ivtff/ZL3b-n.txt", keep_braces)
    _, it = ivtff(DL / "ivtff/IT2a-n.txt", keep_braces)
    words, info = [], []
    skipped = 0
    for key, line in zl.items():
        other = it.get(key)
        if other is None:
            skipped += 1
            continue
        for j, (word, flags) in enumerate(line):
            if len(other) != len(line):
                flags = flags | {"split"}
            elif other[j][0] != word:
                flags = flags | {"differs"}
            words.append(word)
            info.append((key[0], flags))
    values = scores([tuple(glyphs(w)) for w in words])
    cut = threshold(values)
    odd = [v >= cut for v in values]
    counts = collections.Counter(words)
    first = {}
    for i, (page, _) in enumerate(info):
        first.setdefault(page, i)
    print(f"voynich braces {'kept' if keep_braces else 'deleted'}: words {len(words)} skipped {skipped} "
          f"threshold {cut:.4f} clean {sum(not f for _, f in info)}")
    for label, langs in (("A", {"A"}), ("B", {"B"}), ("herbal", {"A", "B"})):
        chosen = {p for p, v in pages.items() if v.get("I") == "H" and v.get("L") in langs}
        title = [i for p, i in first.items() if p in chosen and not info[i][1]]
        rest = [i for i, (p, f) in enumerate(info) if p in chosen and not f and i != first[p]]
        row("  " + label, title, rest, odd, words, counts)


run_dioscorides()
for keep_braces in (True, False):
    run_voynich(keep_braces)
