"""Generate and audit local ZL variants, preserving all non-target markup."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import re

import t442_ivtff as iv
import t734_rows as runner

ROOT = Path(__file__).resolve().parents[1] / "results/t757"
LOCUS = re.compile(r"^<([^>]+)\.(\d+),([^>]+)>")
METHODS = ("full", "shared")


def verify(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def selection():
    with (ROOT.parent / "t748/marks.csv").open() as handle:
        selected = defaultdict(set)
        for r in csv.DictReader(handle):
            if r["shared"] == "1":
                selected[r["ZL3b"]].add(int(r["native_offset"]))
    verify(sum(map(len, selected.values())) == 261, "shared inventory")
    return selected


def cut_indices(tokens, seps, offsets):
    mask = {j for j, pos in enumerate(accumulate(map(len, tokens)), 1)
            if pos in offsets and j < len(tokens) and seps[j] == ","}
    verify(len(mask) == len(offsets), "shared mask")
    return mask


def edit(raw, variant, offsets):
    m = LOCUS.match(raw)
    words, seps = iv.tokens(raw[m.end():])[:2]
    if variant == "full":
        mask = {i for i, s in enumerate(seps) if s == ","}
        text = runner.join_line(raw)
    elif offsets:
        mask = cut_indices(words, seps, offsets)
        # Hide all other commas from the original comma-removal routine.
        sentinel = "\ue001"
        verify(sentinel not in raw, "placeholder collision")
        commas = iter(i for i, v in enumerate(seps) if v == ",")
        body = re.sub(r"<[^>]*>|,", lambda s: s[0] if s[0] != "," or next(commas) in mask else sentinel,
                      raw[m.end():])
        verify(next(commas, None) is None, "raw shared separators")
        text = runner.join_line(raw[:m.end()]+body).replace(sentinel, ",")
    else:
        return raw, set(), words, seps
    expected, marks = [], []
    for i, word in enumerate(words):
        if i in mask:
            expected[-1] += word
        else:
            expected.append(word)
            marks.append(seps[i])
    new = iv.tokens(text[m.end():])
    verify(new[0] == expected and new[1] == marks and len(raw)-len(text) == len(mask),
           f"token edit at {m[1]}.{m[2]}")
    return text, mask, words, seps


def generate(path, target, variant):
    totals = defaultdict(Counter)
    chosen, masks = selection(), {}
    lines = []
    for raw in path.read_text().splitlines(keepends=True):
        match = LOCUS.match(raw)
        if not match:
            lines.append(raw)
            continue
        tag = f"{match[1]}.{match[2]}"
        text, mask, words, seps = edit(raw, variant, chosen.get(tag))
        if mask:
            masks[(match[1], int(match[2]))] = mask
        kind = "Paragraph" if match[3].lstrip("@+*=~&/!").startswith("P") else "Other"
        for group in (kind, "All"):
            c = totals[group]
            c["loci"] += 1
            c["commas"] += seps.count(",")
            c["lines"] += int(bool(mask))
            c["cuts"] += len(mask)
            c["groups"] += sum(i-1 not in mask for i in mask)
            c["before"] += len(words)
            c["after"] += len(words)-len(mask)
        lines.append(text)
    target.write_text("".join(lines))
    verify(totals["All"]["cuts"] == (261 if variant == "shared" else totals["All"]["commas"]),
           "file inventory")
    return totals, masks


def fixture(fault):
    src = "<f1r.3,@P0>ch,a,dy.od<->q<!x,y>,r<$>"
    verify(edit(src, "full", None)[0] == "<f1r.3,@P0>chady.od<->q<!x,y>r<$>", "full chain")
    expected = "<f1r.3,@P0>ch,ady.od<->q<!x,y>,r<$>"
    verify(edit(src, "shared", {2 if fault == "cut" else 3})[0] == expected, "targeted chain")
