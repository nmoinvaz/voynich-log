"""Compare doubtful spaces against dated editions at exact native EVA offsets."""
import argparse
import csv
import gzip
import hashlib
import re
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
from pathlib import Path

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t744_shared import load, offsets, reader, check, table, row

OUT = reader.ROOT / "t748"
iv = reader.iv


def manifest(dl):
    files = {}
    for line in (OUT / "sources.md").read_text().splitlines():
        if not line.startswith("| ") or "](" not in line:
            continue
        code, date, link, sha = map(str.strip, line.strip("|").split("|"))
        path = dl / "t748_zl" / link.split("]")[0][1:]
        check(hashlib.sha256(path.read_bytes()).hexdigest() == sha.strip(chr(96)), path.name)
        files[code] = path
    check(len(files) == 9, "edition inventory")
    return files


def native(units):
    return "".join(chr(0xe000+int(u[1:-1])) if len(u) > 1 else u for u in units)


def record(tokens, seps):
    words = [native(token) for token in tokens]
    seq, breaks = "", {}
    for w, s in zip(words, seps, strict=True):
        if s == "-":
            seq += "#"
        elif s in (".", ","):
            breaks[len(seq)] = s
        seq += w
    return seq, breaks


def interlinear(line):
    tag, _, body = line.partition(">")
    m = re.fullmatch(r"<(f[^;>]+)[;.]([A-Z])", tag)
    if not m:
        check("." not in tag, "unknown interlinear tag "+tag)
        return None
    body = re.sub(r"\{[^}]*\}", "", body).replace("!", "")
    body = "".join(body.split()).rstrip("-=").replace("-", "#").replace("=", "#")
    seq, breaks = "", {}
    for unit in iv.UNIT.findall(body):
        if unit in (",", "."):
            breaks[len(seq)] = unit
        else:
            seq += native([unit])
    return m[2], (m[1], seq, breaks)


def occurrences(source, needle):
    check(needle, "empty sequence")
    for tag, seq, marks in source:
        p = seq.find(needle)
        while p >= 0:
            yield tag, p, marks
            p = seq.find(needle, p+1)


def identify(source, needle, sites):
    matches = list(occurrences(source, needle))
    labels = " ".join(f"{tag}@{p}" for tag, p, _ in matches)
    if len(matches) != 1:
        return labels, ("A" if matches else "M") * len(sites)
    _, start, marks = matches[0]
    return labels, "".join({",": "C", ".": "P", None: "J"}[marks.get(start+s)] for s in sites)


def call(early, absent, total):
    check(0 <= early and 0 <= absent and early + absent <= total and total > 0, "coverage")
    if 2*early >= total:
        return "separate"
    if 10*absent >= 9*total:
        return "compatible with copying"
    return "undetermined"


def fixture(fault):
    tag, original = interlinear("<f1r.P.2;H> !!xxch!,{note.}a.bcy-")
    sites = [2, 3, 4]
    if fault == "offset":
        sites[0] -= 1
    check(tag == "H" and identify([original], "chabc", sites) == ("f1r.P.2@2", "CPJ"), "native offset")
    _, moved = interlinear("<f2v.P.3;Z> ch.a,bc=")
    check(identify([moved], "chabc", sites)[1] == "PCJ", "moved mark")
    duplicate = [original, moved] if fault != "duplicate" else [original]
    check(identify(duplicate, "chabc", sites)[1] == "AAA", "multiple matches")
    check(identify([], "chabc", sites)[1] == "MMM", "missing record")
    check(identify([("a", "aaa", {})], "aa", [1])[1] == "A", "overlapping matches")
    for sep in ("-", "%"):
        _, barrier = interlinear("<f3v.9;V> ch"+sep+"abc-")
        check(identify([barrier], "chabc", sites)[1] == "MMM", "missing text")
    seq, marks = record(*iv.tokens("<%>{ch}[a:o]@170;,d<!,.><$>")[:2])
    check(len(seq) == 5 and marks == {4: ","} and seq[:3] == "cha", "high code or markup")
    check(call(5, 0, 10) == "separate" and call(4, 0, 10) == "undetermined"
          and call(0, 9, 10) == "compatible with copying"
          and call(0, 9 if fault == "threshold" else 8, 10) == "undetermined", "cutoffs")


def anchor(repo, dl, fault):
    lines, _ = load(repo, dl)
    _, records = iv.read(repo / "voynich_20261028/data/ZL3b-n.txt")
    current = {(r["page"], r["num"]): r for r in records if r["ltype"].startswith("P")}
    sample = {}
    for line in lines:
        r = current[line.key]
        seq, marks = record(r["toks"], r["seps"])
        atomic = offsets.map_words(["".join(t) for t in r["toks"]])
        check(offsets.gaps(atomic, r["seps"]) == line.z, "ZL cuts")
        lookup = dict(zip(accumulate(map(len, atomic)), accumulate(map(len, r["toks"])), strict=True))
        check({lookup[k]: v for k, v in line.z.items()} == marks, "native cut positions")
        sites = {lookup[k]: line.g.get(k) == "," for k in line.z if line.z[k] == ","}
        check(sites and identify([("self", seq, marks)], seq, sites)[1] == "C"*len(sites), "self-match")
        sample["%s.%s" % line.key] = seq, sites
    totals = (len(sample), sum(len(l.common) for l in lines), sum(l.margins()[2] for l in lines),
              sum(sum(v.values()) for s, v in sample.values()))
    check(totals == (227, 1902, 278, 260 if fault == "inventory" else 261), "frozen inventory")
    print("# T748 · Control before historical comparison\n")
    print("All synthetic alignment and cutoff checks passed. All nine digests matched.")
    table("T744 inventory", "Loci Common-gaps GC-marked Both ZL-all")
    row(*totals, sum(len(v) for s, v in sample.values()))
    return sample


def witnesses(path):
    if path.suffix != ".gz":
        # Include named folios such as fRos in the uniqueness search.
        stream = []
        for raw in path.read_text(encoding="utf-8").splitlines():
            tag, _, body = raw.partition(">")
            if tag.startswith("<f") and "." in tag:
                stream.append((tag[1:].split(",")[0], *record(*iv.tokens(body)[:2])))
        check(len(stream) == 5389, "IVTFF inventory "+path.name)
        yield "", stream
        return
    streams = defaultdict(list)
    with gzip.open(path, "rt", encoding="latin1") as fh:
        for raw in fh:
            if raw.startswith("<f"):
                item = interlinear(raw)
                if item:
                    streams[item[0]].append(item[1])
    yield from sorted(streams.items())


def union(states):
    return next(code for code in "CPJAM" if code in states)


def summarize(name, vals, shared):
    joint = Counter(v for v, s in zip(vals, shared, strict=True) if s)
    all_sites = Counter(vals)
    known = sum(all_sites[k] for k in "CPJ")
    check(len(vals) == 379 and sum(joint.values()) == 261, "denominators")
    row(name, joint["C"], sum(joint[k] for k in "CPJ"), f'{joint["C"]/261:.4f}',
        all_sites["C"], known, f'{all_sites["C"]/379:.4f}', *(all_sites[k] for k in "PJAM"))


def save(name, cols, records):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(records)


def score(files, sample):
    sites = [(name, p, int(value)) for name, (_, marks) in sample.items() for p, value in marks.items()]
    shared = [b for _, _, b in sites]
    results, editions, trace = {}, {}, []
    for code, path in files.items():
        states = []
        for suffix, stream in witnesses(path):
            label = code+"-"+suffix if suffix else code
            vals = []
            for name, (seq, marks) in sample.items():
                refs, flags = identify(stream, seq, marks)
                status = {"A": "ambiguous", "M": "missing"}.get(flags[0], "unique")
                trace.append((name, label, status, refs))
                vals.extend(flags)
            results[label] = vals
            states.append(vals)
        editions[code] = [union(group) for group in zip(*states, strict=True)]
    save("loci.csv", ("ZL3b", "witness", "status", "source_at_start"), trace)
    columns = {k: v for k, v in editions.items() if k.startswith("E")} | results
    save("marks.csv", ("ZL3b", "native_offset", "shared", *columns),
         [(*site, *(values[i] for values in columns.values())) for i, site in enumerate(sites)])
    early = [union(g) for g in zip(*(v for k, v in editions.items() if k.startswith("E")), strict=True)]
    count = sum(s and state == "C" for s, state in zip(shared, early, strict=True))
    # The original LZ lines are unpublished. No early ZL absences can be certified.
    print("# T748 · Exact native matches\n")
    print(f"Decision — {call(count, 0, len([s for s in shared if s]))}.")
    headers = "Witness Shared-C Shared-known Shared-share All-C All-known All-share Period Joined Ambiguous Missing"
    table("Editions", headers)
    summarize("Pre-GC", early, shared)
    for k, vals in editions.items():
        summarize(k, vals, shared)
    table("Interlinear contributors", headers)
    for k, vals in results.items():
        if "-" in k:
            summarize(k, vals, shared)
    table("ZL revisions on comparable sites", "From To Jointly-known Added-comma Removed-comma Retained-comma")
    history = [(k, v) for k, v in editions.items() if not k.startswith("E")] + [("3b", ["C"]*len(sites))]
    for (prev, a), (curr, b) in zip(history, history[1:]):
        known = [(u, v) for u, v in zip(a, b, strict=True) if u in "CPJ" and v in "CPJ"]
        row(prev, curr, len(known), sum(u != "C" and v == "C" for u, v in known),
            sum(u == "C" and v != "C" for u, v in known), known.count(("C", "C")))


def run():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("gate", "score"))
    p.add_argument("--mutate", choices=("offset", "duplicate", "threshold", "inventory", "gate"))
    args = p.parse_args(ARGS)
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    fixture(args.mutate)
    files = manifest(dl)
    with redirect_stdout(StringIO()) as buf:
        sample = anchor(repo, dl, args.mutate)
    if args.mode == "gate":
        print(buf.getvalue(), end="")
    else:
        check((OUT / "gate.md").read_text() == buf.getvalue()+("!" if args.mutate == "gate" else ""),
              "frozen gate")
        score(files, sample)


if __name__ == "__main__":
    run()
