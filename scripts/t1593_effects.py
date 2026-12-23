"""Swap one unstated step at a time back to the blind reading and recount the misses.

usage: t1593_effects.py OUTDIR (needs OUTDIR/recount.json and drift_seeds.tsv; run from the root)
"""
import collections
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1593_harness as H  # noqa: E402
import t1593_lull as L  # noqa: E402
from t1593_recount import VARIANTS, shared_streams  # noqa: E402

out = sys.argv[1].rstrip("/")
BASE = json.load(open(out + "/recount.json"))["layout"]


def joined_loader(language):
    """The reviewed loader, but <-> joins words and any word without ? is kept."""
    current, pages, last = {}, [], None
    for raw in open(H.ZL, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            current[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus or current.get(locus[1]) != language:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[3])
        opens = "<%>" in text or locus[2] == "@"
        text = re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "").strip()
        words = [H.signs(w) for w in re.split(r"[.,]", text) if w and "?" not in w]
        words = [w for w in words if w]
        if not words:
            continue
        if locus[1] != last:
            pages.append([])
            last = locus[1]
        if opens or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(words)
    return pages


def same_counts(stream, template):
    """Each line takes as many words as the Voynich line has."""
    pages, at = [], 0
    for page in template:
        if at + sum(len(line) for para in page for line in para) > len(stream):
            break
        built = []
        for para in page:
            lines = []
            for line in para:
                lines.append(stream[at:at + len(line)])
                at += len(line)
            built.append(lines)
        pages.append(built)
    return pages


def competitors():
    return {"Bible plain": H.bible(), "Pliny plain": H.pliny(), "Timm": H.timm()}


def all_values(loader, pourer, streams):
    result = {}
    for x in "AB":
        template = loader(x)
        rows = {"Voynich": H.measures(template)}
        for name, stream in streams.items():
            rows[name] = H.measures(pourer(stream, x, template))
        result[x] = rows
        print(x, "done", file=sys.stderr, flush=True)
    return result


def texts():
    streams = {**competitors(), **shared_streams()}
    for x in "AB":
        template = H.voynich(x)
        yield x, "Voynich", template
        for name, stream in streams.items():
            yield x, name, H.layout(stream, x, template)


def patched(change):
    result = {x: {n: dict(v) for n, v in BASE[x]["values"].items()} for x in "AB"}
    for x, name, text in texts():
        result[x][name].update(change(text))
    return result


def blind_lock(text):
    words = H.flat_words(text)
    final = collections.Counter(w[-1] for w in words)
    every = collections.Counter(s for w in words for s in w)
    return {"MF": sum(c * c / every[s] for s, c in sorted(final.items())) / len(words)}


def blind_edge(text):
    lines = [line for page in H.page_lines(text) for line in page]
    pairs = [(a[-1], b[0]) for line in lines for a, b in zip(line, line[1:])]
    first, second = [a for a, _ in pairs], [b for _, b in pairs]
    rng, total = random.Random(450), 0.0
    for _ in range(200):
        rng.shuffle(second)
        total += H.mi(list(zip(first, second)))
    edge = H.mi(pairs) - total / 200
    words = H.flat_words(text)
    return {"edge": edge, "R": edge / H.mi([(a, b) for w in words for a, b in zip(w, w[1:])])}


def averaged_drift():
    result = {x: {n: dict(v) for n, v in BASE[x]["values"].items()} for x in "AB"}
    for line in open(out + "/drift_seeds.tsv"):
        mode, x, name, rho, p = line.rstrip("\n").split("\t")
        if mode == "average":
            result[x][name]["drift"] = [float(rho), float(p)]
    return result


def per_variant_streams():
    result = {x: dict(BASE[x]["values"]) for x in "AB"}
    streams = L.streams()
    for x in "AB":
        template = H.voynich(x)
        for name in VARIANTS:
            result[x][name] = H.measures(H.layout(streams[name], x, template))
    return result


def misses(values):
    return {x: {n: [k for k in H.KEYS if not H.matches(k, v[k], values[x]["Voynich"][k])]
                for n, v in values[x].items() if n != "Voynich"} for x in "AB"}


def call(m):
    if all(len(m[x]["TableSeq"]) <= len(m[x]["Timm"]) for x in "AB"):
        return "favored"
    ref = all(len(m[x][v]) >= len(m[x]["Bible plain"]) for x in "AB" for v in VARIANTS)
    return "refuted" if ref else "undecided"


ALTERNATIVES = [
    ("loader", lambda: all_values(
        joined_loader, H.layout, {**competitors(), **shared_streams()})),
    ("pouring", lambda: all_values(
        H.voynich, lambda s, x, t: same_counts(
            s[30000 if x == "B" and len(s) > 200000 else 0:], t),
        {**competitors(), **shared_streams()})),
    ("streams", per_variant_streams),
    ("oneedit", lambda: patched(lambda t: {"oneedit": H.one_edit(t, False)})),
    ("lock", lambda: patched(blind_lock)),
    ("edge", lambda: patched(blind_edge)),
    ("ties", averaged_drift),
]

reviewed = {x: BASE[x]["missed"] for x in "AB"}
print("alternative\tlayout\ttext\tmissed\treviewed\tnow_missed\tnow_matched")
for label, build in ALTERNATIVES:
    m = misses(build())
    changed = 0
    for x in "AB":
        for name in m[x]:
            new, old = set(m[x][name]), set(reviewed[x][name])
            changed += len(new) != len(old)
            print(label, x, name, len(new), len(old), " ".join(sorted(new - old)),
                  " ".join(sorted(old - new)), sep="\t")
    print(label, "summary", f"{changed} of 16 miss counts change", call(m), sep="\t")
