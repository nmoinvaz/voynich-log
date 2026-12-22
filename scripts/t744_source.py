"""Trace GC2a separators to the original single-byte v101 file."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

mutate = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t744_shared import check, load, offsets, reader, row, table

SHA = "f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e"


def records(data):
    for line in data.split(b"\r\n"):
        tag, sep, text = line.partition(b">")
        check(tag.startswith(b"<") and sep and text[-1:] in (b"-", b"="), "original format")
        sequence, marks = bytearray(), {}
        for byte in text[:-1]:
            if byte in b".,":
                marks[len(sequence)] = marks.get(len(sequence), "") + chr(byte)
            else:
                sequence.append(byte)
        yield tag[1:].decode("ascii"), bytes(sequence), marks


def matches(source, needle):
    check(len(needle), "empty query")
    for tag, seq, marks in source:
        i = seq.find(needle)
        while i >= 0:
            yield tag, i, {p-i: s for p, s in marks.items() if i < p < i+len(needle)}
            i = seq.find(needle, i+1)


def native(tokens):
    return bytes(int(u[1:-1]) if len(u) > 1 else ord(u) for token in tokens for u in token)


def fixture():
    source = list(records(b"<1r.5>x.ab,\xfd.a-\r\n<1r.8>aaa="))
    unit = native([("a", "b"), ("@253;",)])
    if mutate == ["--mutate=offset"]:
        unit = unit[1:]
    check(list(matches(source, unit)) == [("1r.5", 1, {2: ","})], "single-byte offset")
    check(len(list(matches(source, b"aa"))) == 2 and not list(matches(source, b"c")), "ambiguity")


def audit(repo, dl):
    data = (dl / "t744_gc/voyn_101.txt").read_bytes()
    check(sha256(data).hexdigest() == SHA, "original digest")
    source = list(records(data))
    lines, _ = load(repo, dl)
    mapping = reader.lines.gc.mapping.tables()["GC"]
    _, loci = reader.iv.read(dl / "ivtff/GC2a-n.txt")
    by_key = {(r["page"], r["num"]): r for r in loci if r["ltype"].startswith("P")}
    totals, details = Counter(), []
    for line in lines:
        loc = by_key[line.key]
        tokens = loc["toks"]
        eva = offsets.map_words([reader.iv.eva_word(t, mapping) for t in tokens])
        check(offsets.gaps(eva, loc["seps"]) == line.g, "adapter changes a gap")
        cuts = dict(zip(accumulate(map(len, eva)), accumulate(map(len, tokens)), strict=True))
        current = {cuts[p]: s for p, s in line.g.items()}
        both = {cuts[p] for p in line.common if line.z[p] == line.g[p] == ","}
        found = list(matches(source, native(tokens)))
        kind = ("Unmatched" if not found else "Unique" if len(found) == 1 else "Ambiguous")
        totals[kind, "lines"] += 1
        totals[kind, "both"] += len(both)
        totals[kind, "all"] += len(current)
        name = "%s.%s" % line.key
        if kind != "Unique":
            details.append((name, kind, len(both), ", ".join(t for t, i, m in found) or "—"))
            continue
        tag, _, marks = found[0]
        totals[kind, "confirmed"] += sum(marks.get(p) == "," for p in both)
        totals[kind, "agree"] += sum(marks.get(p) == s for p, s in current.items())
        totals[kind, "commas"] += sum(s == "," for s in current.values())
        totals[kind, "original"] += sum(marks.get(p) == s == "," for p, s in current.items())
        if marks != current:
            for p in sorted(marks.keys() | current.keys()):
                if marks.get(p) != current.get(p):
                    details.append((name, f"Offset {p}", int(p in both),
                                    f"{tag} {marks.get(p, 'absent')} → {current.get(p, 'absent')}"))
    kinds = ("Unique", "Ambiguous", "Unmatched")
    check(sum(totals[k, "both"] for k in kinds) == 261 and len(lines) == 227, "overlap inventory")
    print("# T744 · Native v101 audit")
    table("Source matches", "Match Lines Shared Confirmed GC-commas Confirmed-commas GC-gaps Same-gap")
    for k in kinds:
        row(k, totals[k, "lines"], totals[k, "both"], totals[k, "confirmed"] if k == "Unique" else "—",
            totals[k, "commas"] if k == "Unique" else "—", totals[k, "original"] if k == "Unique" else "—",
            totals[k, "all"], totals[k, "agree"] if k == "Unique" else "—")
    table("Exceptions", "GC2a Status Shared Original")
    for detail in details or [("None", "—", "—", "—")]:
        row(*detail)


if __name__ == "__main__":
    fixture()
    audit(Path(sys.argv[1]), Path(sys.argv[4]))
