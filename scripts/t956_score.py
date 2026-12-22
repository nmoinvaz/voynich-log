"""Census of f115r hand assignments under IVTFF section 6.8."""
import argparse
from itertools import groupby
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t956_gate import KNOWN, V, assign, gate, paragraphs, require, save, verdict

PAGE = "f115r"


def page_records(path):
    lines = path.read_text().splitlines()
    selected = []
    active = False
    for raw in lines:
        if re.match(r"^<f[^.,>]+>", raw):
            active = raw.startswith("<" + PAGE + ">")
        if active:
            selected.append(raw)
    headers = [line for line in selected if V.HEAD.match(line)]
    require(len(headers) <= 1, "repeated page header")
    for line in selected:
        if line.startswith("<" + PAGE + "."):
            require(V.LOCUS.match(line) and not line.rstrip().endswith("/"), "unparsed locus or wrap")
    rows = assign(selected)
    reference = [r for r in V.read(path)[1] if r["page"] == PAGE]
    require([(r.locator.split(",")[0], r.tokens) for r in rows] ==
            [(PAGE + "." + str(r["num"]), len(r["toks"])) for r in reference], "T442 page inventory")
    return rows


def verify_markers(path, rows):
    # Recount the frozen page from raw marker positions without the state machine.
    raw = [line for line in path.read_text().splitlines() if line.startswith("<f115r.")]
    starts = [i for i, line in enumerate(raw, 1) if "<%>" in line]
    ends = [i for i, line in enumerate(raw, 1) if "<$>" in line]
    tags = [(i, h) for i, line in enumerate(raw, 1) for h in re.findall(r"<@H=(.)>", line)]
    require(len(raw) == len(rows) and bool(raw), "raw locus count")
    require(starts == [1] + [i + 1 for i in ends[:-1]] and ends[-1:] == [len(raw)], "raw breaks")
    for i, row in enumerate(rows, 1):
        require(row.para == sum(j <= i for j in starts), "raw starts")
        require(row.hand == next((h for j, h in reversed(tags) if j <= i), "@"), "raw tags")


def span(rows):
    return rows[0].locator, rows[-1].locator, len(rows), sum(r.tokens for r in rows)


def totals(rows):
    return len(rows), sum(r.tokens for r in rows)


def score(dl, verify):
    paths = gate(dl)
    samples, loci, blocks, runs, byhand, summary, events = [], [], [], [], [], [], []
    for name, path in paths.items():
        rows = page_records(path)
        if verify:
            verify_markers(path, rows)
        samples.append(rows)
        p_lines = [r for r in rows if r.para]
        previous = "@"
        for r in rows:
            loci.append((name, r.locator, r.para or "", int(r.start), int(r.end), r.tokens,
                         r.tag, r.hand, r.flag))
            if r.tag or r.flag:
                events.append((name, r.locator, previous, r.tag, r.hand, r.para or "", r.flag))
            previous = r.hand
        for hand, group in groupby(p_lines, key=lambda r: r.hand):
            runs.append((name, hand, *span(list(group))))
        paras = list(paragraphs(rows))
        for hand, group in paras:
            blocks.append((name, group[0].para, hand, *span(group),
                           sum(r.hand not in KNOWN for r in group)))
        known = [r for r in p_lines if r.hand in KNOWN]
        recovered = [r for hand, group in paras if hand in KNOWN for r in group]
        require([r for _, group in paras for r in group] == p_lines, "paragraph inventory")
        require(set(recovered) <= set(known), "paragraph coverage")
        for hand in sorted({r.hand for r in known}):
            individual = [r for r in known if r.hand == hand]
            whole = [r for r in recovered if r.hand == hand]
            byhand.append((name, hand, *totals(individual), sum(h == hand for h, _ in paras),
                           *totals(whole)))
        summary.append((name, len(rows), *totals(p_lines), len({r.hand for r in known}),
                        len(p_lines) - len(known), sum(bool(r.flag) for r in rows),
                        len(paras), sum(h == "mixed" for h, _ in paras),
                        sum(h in KNOWN for h, _ in paras), *totals(known), *totals(recovered)))
    call = verdict(samples)
    save("loci", "file locator paragraph start end tokens tag hand flag", loci, verify)
    save("events", "file locator prior tag hand paragraph flag", events, verify)
    save("runs", "file hand first last lines tokens", runs, verify)
    save("paragraphs", "file paragraph hand first last lines tokens unresolved", blocks, verify)
    save("hands", "file hand lines tokens whole_paragraphs whole_lines whole_tokens", byhand, verify)
    save("summary", "file loci P_lines P_tokens hands unresolved flags paragraphs mixed whole_paragraphs "
         "known_lines known_tokens whole_lines whole_tokens", summary, verify)
    save("call", "verdict", [(call,)], verify)
    print(call)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    score(args.dl, args.verify)
