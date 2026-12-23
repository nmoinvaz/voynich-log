"""Reconstruct the exact label population and audit count-band pooling."""
from collections import Counter
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1404_blind import GROUPS, cli, labels, measure, record, require, write

LOCUS = re.compile(r"<(f[0-9]+[rv][0-9]?)\.([0-9]+),[@+*=~&]?L\w?>\s*(.*)")


def parse(text, keep):
    header = {}
    lines = text.splitlines()
    for line in lines:
        h = re.match(r"<(f[0-9]+[rv][0-9]?)>\s*<!(.*?)>", line)
        if h:
            header[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("I", "")
    for source, line in enumerate(lines, 1):
        m = LOCUS.match(line)
        if not m:
            continue
        page, locus, body = m.groups()
        body = re.sub(r"\[([^]:]*)(?::[^]]*)?\]", r"\1", body)
        body = re.sub(r"<[^>]*>", "", body.replace("<->", "."))
        body = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", body)
        tokens = [w for w in re.split(r"[.,]", body) if w.isascii() and w.isalpha() and w.islower()]
        yield source, page, locus, header.get(page, ""), tokens


def audit(records, results):
    # Count the same coverage from a set of unique page and spelling combinations.
    audit_rows, frequencies = [], []
    for group in GROUPS:
        chosen = [(pg, words) for _, pg, _, kind, words in records if (kind == "Z") == (group == "Zodiac")]
        items = [(w, pg) for pg, words in chosen for w in words]
        freq = Counter(w for w, pg in items)
        spread = Counter(w for w, pg in sorted(set(items)))
        pages = {pg for w, pg in items}
        counts = Counter(freq.values())
        hits = Counter(n for w, n in freq.items() if spread[w] >= 3)
        for n in sorted(counts):
            frequencies.append((group, n, counts[n], hits[n]))
        for name, page_n, band, total, covered, share in results["summary"][1]:
            if name != group:
                continue
            lo = 6 if band == "6+" else 3
            sizes = [n for n in counts if n >= lo and (band != "3-5" or n <= 5)]
            require((page_n, total, covered) ==
                    (len(pages), sum(counts[n] for n in sizes), sum(hits[n] for n in sizes)),
                    "independent frequency and coverage audit")
        audit_rows.append((group, len(chosen), sum(not words for _, words in chosen),
                           sum(len(words) > 1 for _, words in chosen), len(items), len(freq),
                           len(pages), len({re.sub(r"\d+$", "", p) for p in pages})))
    return audit_rows, frequencies


def run(data, out):
    text = (data/"ZL3b-n.txt").read_text(encoding="utf-8")
    blind = list(labels(text))
    variants = {mode: list(parse(text, mode == "keep")) for mode in ("keep", "discard")}
    require(blind == variants["keep"], "first and reviewed token lists differ")
    changes = []
    for mode, records in variants.items():
        results = measure(records)
        populations, frequencies = audit(records, results)
        record(out/mode, results)
        write(out/mode, "population", "group loci empty multiword tokens types pages unsuffixed_sides", populations)
        write(out/mode, "frequencies", "group tokens_per_type types hits", frequencies)
    before, after = variants.values()
    require(len(before) == len(after), "locus count")
    for a, b in zip(before, after):
        require(a[:4] == b[:4], "locus selection")
        if a[4] != b[4]:
            changes.append((*a[:4], len(a[4]), len(b[4])))
    write(out, "brace_changes", "source page locus I kept_tokens deleted_tokens", changes)
    print("changed loci", len(changes))


def verify(mutate):
    sample = ("<f1r1> <! $I=Z>\n<f1r1.1,@L0> [a:b].{ch}y,ok<->x<~>y.?\n"
              "<f2v.1,=L> å.a!.a.a\n<fRos.2,+L> a.b\n<f1r1.3,!L> p")
    keep = list(parse(sample, True))
    require(len(keep) == 2 and keep[0][3:] == ("Z", ["a","chy","ok","xy"]), "label population")
    require(keep[1][3:] == ("", ["a","a"]), "missing header and nonletters")
    require(next(parse(sample, False))[4][1] == ("chy" if mutate else "y"), "ligature reading")
    audit(keep, measure(keep))


if __name__ == "__main__":
    cli(run, verify)
