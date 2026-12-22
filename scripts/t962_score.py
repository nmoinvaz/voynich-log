"""Audit every printed address using the frozen IVTFF Annex."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t962_gate import EXPECTED, arguments, audit, gate, read, require, save


def independent(lines, records):
    # Count printed long IDs without filtering on the locator, type or page name.
    found = []
    for i, raw in enumerate(lines, 1):
        if raw.startswith(("#", "/")) or not raw.strip():
            continue
        text = raw.lstrip()
        if text.startswith("<") and "." in text.split(">", 1)[0]:
            address = text[1:].split(">", 1)[0]
            left, _, rest = address.partition(",")
            page, number = left.rsplit(".", 1)
            found.append((i, page, int(number), rest.partition(";")[2]))
    require(found == [(r.line, *r.address) for r in records], "independent printed inventory")
    numeric = [r for r in records if re.fullmatch(r"f\d+[rv]\d?", r.page)]
    require(len(numeric) == EXPECTED[records[0].file][1], "T442 numeric reconciliation")


def score(repo, dl, verify):
    files, index = gate(repo, dl)
    records = []
    for name, path in files.items():
        lines = path.read_text().splitlines()
        rows = list(read(name, lines))
        independent(lines, rows)
        records.extend(rows)
    call = audit(records, index)
    zl = {r.address for r in records if r.file == "ZL3b"}
    extra = []
    for r in records:
        if r.address not in zl:
            raw = files[r.file].read_text().splitlines()[r.line - 1]
            extra.append((r.file, r.line, raw.partition(">")[0][1:], r.short, r.suffix))
    folds = {re.match(r"f\d+", page)[0] for page, _, use in index
             if page != "fRos" and (use == "NO" or page[-1].isdigit())}

    def kind(page):
        if page == "fRos":
            return "fRos"
        folio = re.match(r"f\d+", page)
        return "foldout" if folio and folio[0] in folds else "ordinary"

    groups, pages = defaultdict(list), defaultdict(list)
    issues, exceptions = Counter(), []
    for r in records:
        for name in (r.file, "pooled"):
            for scope in ("all", kind(r.page)):
                groups[name, scope].append(r)
                for issue in r.issues:
                    issues[name, scope, issue] += 1
        pages[r.file, r.page].append(r)
        if r.issues:
            exceptions.append((r.file, r.line, r.page, r.number, r.suffix, r.active, r.short,
                               r.destination, " ".join(sorted(r.issues))))
    summary = []
    reasons = ("missing_header", "wrong_header", "missing_code", "number_range", "placeholder",
               "wrong_destination", "repeated_address", "within_file", "across_files",
               "ambiguous_annex", "absent_annex")
    require(all(x[-1] in reasons for x in issues), "unreported issue")
    for name in (*files, "pooled"):
        for scope in ("all", "ordinary", "foldout", "fRos"):
            rows = groups[name, scope]
            summary.append((name, scope, len({r.page for r in rows}), len(rows),
                            len({r.key for r in rows if r.short}), sum(bool(r.suffix) for r in rows),
                            sum(not r.issues for r in rows), sum(bool(r.issues) for r in rows),
                            *(issues[name, scope, reason] for reason in reasons)))
    totals = []
    for (name, page), rows in pages.items():
        totals.append((name, page, kind(page), len(rows), " ".join(sorted({r.code for r in rows})),
                       " ".join(sorted({r.destination for r in rows})), sum(bool(r.issues) for r in rows)))
    save("outside_zl", "file source_line long_id short suffix", extra, verify)
    save("summary", "file scope pages printed unique_keys suffixes passed affected " + " ".join(reasons),
         summary, verify)
    save("pages", "file page scope printed codes destinations affected", totals, verify)
    save("exceptions", "file source_line page number suffix header short destinations reasons",
         exceptions, verify)
    save("call", "printed affected verdict", [(len(records), len(exceptions), call)], verify)
    print(call)


if __name__ == "__main__":
    args = arguments()
    score(args.repo, args.dl, args.verify)
