"""T1602 header and word-count survey: no feature is computed here."""
import collections
import hashlib
import re
from pathlib import Path

IVTFF = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
HEADER = re.compile(r"^<(f[^.>]+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"^<(f[^.>]+)\.[^,>]+,(.)([A-Za-z])[^>]*>\s*(.*)$")


def main():
    data = IVTFF.read_bytes()
    print("sha256", hashlib.sha256(data).hexdigest())
    meta, order, kinds, odd = {}, [], collections.Counter(), collections.Counter()
    words_p, words_all = collections.Counter(), collections.Counter()
    for line in data.decode("latin-1").splitlines():
        if line.startswith("#"):
            continue
        m = HEADER.match(line)
        if m:
            meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\S+)", m.group(2) or ""))
            order.append(m.group(1))
            continue
        m = LOCUS.match(line)
        if not m:
            continue
        page, _, kind, text = m.groups()
        kinds[kind] += 1
        for tag in re.findall(r"<[^>]*>", text):
            odd[re.sub(r"<!.*>", "<!..>", tag)] += 1
        clean = re.sub(r"<->|<~>", ".", text)
        clean = re.sub(r"<[^>]*>", "", clean)
        clean = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", clean)
        for ch in clean:
            if not ("a" <= ch <= "z"):
                odd[repr(ch)] += 1
        n = len([w for w in re.split(r"[.,\s]+", clean) if w])
        words_all[page] += n
        if kind == "P":
            words_p[page] += n
    print("pages", len(order), "locus kinds", dict(kinds))
    print("odd", sorted(odd.items()))
    for key in "IHLQ":
        print(key, "missing on", [p for p in order if key not in meta[p]])
    for label, counts in (("all loci", words_all), ("P loci", words_p)):
        table = collections.defaultdict(list)
        for p in order:
            if counts[p] >= 100:
                d = meta[p]
                table[(d.get("I"), d.get("H"), d.get("L", "-"))].append((p, d.get("Q")))
        print("==", label, "pages with 100+ words:", sum(map(len, table.values())))
        for key in sorted(table, key=str):
            pages = table[key]
            quires = collections.Counter(q for _, q in pages)
            print("I=%s H=%s L=%s" % key, "n", len(pages), "quires", dict(quires))
            print("   ", " ".join(p for p, _ in pages))


main()
