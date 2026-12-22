"""Compare printed and numbered predecessors, keeping both failure types."""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t965_gate import RELATIVE, arguments, gate, index, links, require, save, verdict

FIELDS = ("units matches wrong no_link failures failure_pct missing elsewhere found_other "
          "printed_bang target_bang")


def summarize(group):
    n = len(group)
    matches = sum(s == "match" for _, _, _, s, _ in group)
    wrong = sum(s == "wrong" for _, _, _, s, _ in group)
    no_link = sum(s == "no_link" for _, _, _, s, _ in group)
    missing = sum(t is None for _, _, t, _, _ in group)
    elsewhere = sum(t is not None and t != b for _, b, t, _, _ in group)
    found = sum(bool(others) for *_, others in group)
    require(wrong + no_link == missing + elsewhere == n - matches, "failure partition")
    return (n, matches, wrong, no_link, n - matches,
            f"{100 * (n - matches) / n:.6f}" if n else "", missing, elsewhere, found,
            sum(b is not None and b.mark == "!" for _, b, *_ in group),
            sum(t is not None and t.mark == "!" for _, _, t, *_ in group))


def detail(r):
    return (r.line, r.n, r.mark, r.kind) if r else ("", "", "", "")


def check(rows, results):
    # Reconstruct both positions from each page's sequence of printed numbers.
    pages = defaultdict(list)
    for row in rows:
        pages[row.page].append(row)
    expected = {}
    for seq in pages.values():
        nums = [r.n for r in seq]
        for i, row in enumerate(seq):
            if row.mark not in set(RELATIVE):
                continue
            prev = seq[i - 1] if i else None
            goal = seq[nums.index(row.n - 1)] if row.n - 1 in nums else None
            status = "no_link" if not i else "match" if row.n - nums[i - 1] == 1 else "wrong"
            expected[row] = (prev, goal, status)
    require(len(expected) == len(results) and all(expected[r] == (b, t, s)
            for r, b, t, s, _ in results), "page sequence recount")


def score(dl, verify):
    data = gate(dl)
    lookup = {name: index(rows) for name, rows in data.items()}
    totals, pages, marks, exceptions, flagged = [], [], [], [], []
    counts = {}
    for name, rows in data.items():
        group, by_page, by_mark = [], defaultdict(list), defaultdict(list)
        for row, prev, target, status in links(rows):
            others = []
            if target is None:
                for file, other in lookup.items():
                    peer = other.get((row.page, row.n - 1))
                    if peer:
                        others.append(file + ("!" if peer.mark == "!" else ""))
            item = (row, prev, target, status, others)
            group.append(item)
            by_page[row.page].append(item)
            by_mark[row.mark].append(item)
            if status != "match" or any(r and r.mark == "!" for r in (prev, target)):
                record = (name, row.page, *detail(row), status, *detail(prev), row.n - 1,
                          *detail(target), " ".join(others))
                if status != "match":
                    exceptions.append(record)
                if any(r and r.mark == "!" for r in (prev, target)):
                    flagged.append(record)
        check(rows, group)
        result = summarize(group)
        counts[name] = result[4], result[0]
        totals.append((name, *result))
        for page in dict.fromkeys(r.page for r in rows):
            pages.append((name, page, *summarize(by_page[page])))
        for mark in RELATIVE:
            marks.append((name, mark, *summarize(by_mark[mark])))
    require(sum(x[0] for x in counts.values()) == len(exceptions), "exception count")
    call = verdict(counts["FG2a"], counts["CD2a"])
    # Descriptive lookup of missing targets in the edition with full page coverage.
    peers = []
    for record in exceptions:
        name, page, _, n = record[:4]
        if (page, n - 1) not in lookup[name]:
            zl = lookup["ZL3b"].get((page, n - 1))
            peers.append((name, page, n, *detail(zl)))
    save("zl_targets", "file page number ZL_line ZL_number ZL_mark ZL_kind", peers, verify)
    save("summary", "file " + FIELDS, totals, verify)
    save("pages", "file page " + FIELDS, pages, verify)
    save("locators", "file locator " + FIELDS, marks, verify)
    header = ("file page source_line number mark kind status prev_line prev_number prev_mark prev_kind "
              "wanted target_line target_number target_mark target_kind found_in")
    save("exceptions", header, exceptions, verify)
    save("bang", header, flagged, verify)
    save("call", "FG_failures FG_units CD_failures CD_units verdict",
         [(*counts["FG2a"], *counts["CD2a"], call)], verify)
    print(call)


if __name__ == "__main__":
    args = arguments()
    score(args.dl, args.verify)
