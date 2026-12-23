import os, re, sys

SRC = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")


def load(delete_braces):
    lang, lines = None, []
    for raw in open(SRC, encoding="utf-8"):
        head = re.match(r"<(f\w+)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", raw)
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\d+,.(\w)\w>\s+(.*)", raw.rstrip("\n"))
        if not locus or locus.group(1) != "P" or lang not in ("A", "B"):
            continue
        text = locus.group(2)
        first = "<%>" in text
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else text.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,]", text.strip()) if re.fullmatch("[a-z]+", w)]
        lines.append((lang, first, words))
    return lines


def rows(lines):
    out = []
    for lang in "AB":
        known = {w for g, first, ws in lines if g == lang and not first for w in ws}
        firsts = [w for g, first, ws in lines if g == lang and first for w in ws]
        pf = [w for w in firsts if set(w[1:]) & set("pf")]
        tk = [w for w in firsts if set(w[1:]) & set("tk")]
        for name, words, table in (
            ("pf_to_tk", pf, str.maketrans("pf", "tk")),
            ("pf_to_kt", pf, str.maketrans("pf", "kt")),
            ("tk_swap", tk, str.maketrans("tk", "kt")),
            ("tk_unchanged", tk, {}),
        ):
            hits = sum(w.translate(table) in known for w in words)
            out.append((lang, name, len(words), hits, 100 * hits / len(words)))
    return out


if __name__ == "__main__":
    print("loader,language,case,words,known,share_pct")
    for loader, delete in (("braces_kept", False), ("braces_deleted", True)):
        for lang, name, n, hits, share in rows(load(delete)):
            print(f"{loader},{lang},{name},{n},{hits},{share:.3f}")
