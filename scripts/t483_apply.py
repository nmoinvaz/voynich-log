"""T483: apply corrections.csv to tasks.csv and findings.csv, or change nothing.

Usage: t483_apply.py CORRECTIONS.csv LEDGER_DIR [--write]
Without --write it only checks and prints what it would change.

It stops, with both files untouched, if any old value differs from the ledger, an id or column is unknown, a cell is listed
twice, or a ledger file would not come back byte for byte when read and written the way log.py does it."""
import csv, io, os, sys
from pathlib import Path

NAMES = ("tasks.csv", "findings.csv")


def parse(raw):
    rd = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")); return list(rd), rd.fieldnames


def dump(rows, cols):
    out = io.StringIO(newline=""); w = csv.DictWriter(out, cols); w.writeheader(); w.writerows(rows); return out.getvalue().encode("utf-8")


def plan(fixes, raw):
    """New bytes per file, and every reason not to write them."""
    bad, new, seen = [], {}, set()
    for f in fixes:
        if f["file"] not in NAMES: bad.append(f"{f['file']}: not a ledger file")
    for name in NAMES:
        rows, cols = parse(raw[name])
        if dump(rows, cols) != raw[name]: bad.append(f"{name}: not in log.py's format, so writing it would change other cells"); continue
        ids = [r["id"] for r in rows]; byid = dict(zip(ids, rows))
        if len(byid) != len(ids): bad.append(f"{name}: repeated id"); continue
        for f in (f for f in fixes if f["file"] == name):
            key = (name, f["id"], f["column"]); where = f"{name} {f['id']} {f['column']}"
            if key in seen: bad.append(f"{where}: listed twice"); continue
            seen.add(key)
            if f["id"] not in byid: bad.append(f"{where}: no such id")
            elif f["column"] not in cols or f["column"] == "id": bad.append(f"{where}: no such column")
            elif byid[f["id"]][f["column"]] != f["old"]:
                done = " (already corrected)" if byid[f["id"]][f["column"]] == f["new"] else ""
                bad.append(f"{where}: ledger has {byid[f['id']][f['column']][:80]!r}, expected {f['old'][:80]!r}{done}")
            elif f["old"] == f["new"]: bad.append(f"{where}: no change")
            else: byid[f["id"]][f["column"]] = f["new"]
        new[name] = dump(rows, cols)
    return new, bad


def main(argv):
    write = "--write" in argv; args = [a for a in argv if a != "--write"]
    if len(args) != 2 or any(a.startswith("-") for a in args): sys.exit(__doc__)
    folder = Path(args[1]); fixes = list(csv.DictReader(open(args[0], newline="", encoding="utf-8")))
    if not fixes: sys.exit("no corrections in the file")
    raw = {n: (folder / n).read_bytes() for n in NAMES}; new, bad = plan(fixes, raw)
    if bad: sys.exit("\n".join(bad) + f"\n{len(bad)} problems; nothing written")
    for f in fixes: print(f"{f['file']} {f['id']} {f['column']}: {f['old'][-40:]!r} -> {f['new'][-70:]!r}")
    print(f"{len(fixes)} cells check out" + ("" if write else "; dry run, nothing written (add --write)"))
    if not write: return
    tmp = {n: folder / f"{n}.t483.tmp" for n in NAMES}
    for n in NAMES: tmp[n].write_bytes(new[n])
    if any((folder / n).read_bytes() != raw[n] for n in NAMES): sys.exit("the ledger changed while this ran; nothing written, temporary files left")
    for n in NAMES: os.replace(tmp[n], folder / n)
    print("written")


if __name__ == "__main__":
    main(sys.argv[1:])
