"""Count Herbal A page headers and document the limits of two other counts."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ZL = "voynich_20261028/data/ZL3b-n.txt"
SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
SPLIT = "research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json"
YALE = "research/2026-12-14-manuscrits-apparentes/catalogues/yale.csv"
CAT = "research/2026-11-18-renvois-entre-plantes/catalogue/RAPPORT.md"
COLL = "research/2026-12-15-reclames/collation.csv"
# First and last missing folio, quire, ZL notice, collation line.
LOSSES = [(12, 12, "B", 523, 3), (59, 64, "H", 2646, 9),
          (74, 74, "L", 3973, 13), (91, 92, "P", 6012, 17),
          (97, 98, "R", 6229, 19), (109, 110, "T", 7624, 21)]


def check(ok, why):
    if not ok:
        raise ValueError(why)


def headers(lines):
    pages = {}
    for n, line in enumerate(lines, 1):
        m = re.match(r"^<((f\d+)[rv]\d*|fRos)>\s+<!", line)
        if not m:
            continue
        page, leaf = m.groups()
        check(page not in pages, "duplicate header")
        tags = dict(re.findall(r"\$(\w)=([^\s>]+)", line))
        sheet = tags["Q"] + tags["B"]
        herbal = tags.get("I") == "H"
        check(leaf or not herbal, "unexpected herbal panel")
        pages[page] = (n, leaf, sheet, herbal, tags.get("L", ""))
    return pages


def select(pages):
    return {p: data for p, data in pages.items() if data[3] and data[4] == "A"}


def lost_leaves(records, selected):
    quires = {s[0] for _, _, s, _, _ in selected.values()}
    losses = {}
    for first, last, q, zl, col in records:
        for i in range(first, last + 1):
            leaf = f"f{i}"
            check(leaf not in losses, "duplicate loss")
            losses[leaf] = (q, zl, col, q in quires)
    return losses


def totals(selected, evidence, losses):
    r1 = len(selected)
    check(evidence.keys() <= selected.keys(), "drawing outside sample")
    confirmed = sum(n for n, _ in evidence.values())
    unknown = r1 - len(evidence)
    r2 = None if unknown else confirmed
    r3 = r1 + 2 * sum(included for _, _, _, included in losses.values())
    return r1, r2, r3, confirmed, unknown


def decision(r1, r2, r3, confirmed):
    if r2 is None:
        span = max(r1, r3, confirmed) - min(r1, r3)
    else:
        span = max(r1, r2, r3) - min(r1, r2, r3)
    if abs(r1 - 97) > 2 or span > 6:
        return "refuted"
    if r1 == 97 and r2 is not None and span <= 3:
        return "supported"
    return "undecided"


def fixtures():
    sample = [f"<f1{p}> <! $Q=A $B=1 $I={i} {lang}>" for p, i, lang in
              [("r1", "H", "$L=A"), ("r2", "H", "$L=A"), ("v1", "H", "$L=B"),
               ("v2", "H", ""), ("v3", "P", "$L=A")]]
    selected = select(headers(sample))
    check(list(selected) == ["f1r1", "f1r2"], "mixed tags or split panel")
    records = [(2, 2, "A", 1, 1), (3, 3, "B", 2, 2)]
    losses = lost_leaves(records, selected)
    evidence = {"f1r1": (2, "fixture")}
    check(totals(selected, evidence, losses) == (2, None, 4, 2, 1), "partial coverage")
    evidence["f1r2"] = (1, "fixture")
    check(totals(selected, evidence, losses) == (2, 3, 4, 3, 0), "complete coverage")
    for error, fn in [("duplicate header", lambda: headers(sample * 2)),
                      ("duplicate loss", lambda: lost_leaves(records * 2, selected))]:
        try:
            fn()
        except ValueError as exc:
            check(str(exc) == error, error)
        else:
            raise ValueError("missed " + error)
    for a, b, c, verdict in [(97, 100, 99, "supported"), (97, 101, 99, "undecided"),
                             (97, 103, 99, "undecided"), (97, 104, 99, "refuted"),
                             (97, None, 99, "undecided"), (97, None, 105, "refuted"),
                             (99, 99, 99, "undecided"), (94, 95, 96, "refuted")]:
        check(decision(a, b, c, b or 0) == verdict, "decision boundary")


def write(out, name, fields, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def census(repo, dl, out):
    raw = (repo / ZL).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == SHA and
          raw == (dl / "ivtff/ZL3b-n.txt").read_bytes(), "ZL editions")
    lines = raw.decode("utf-8").splitlines()
    pages = headers(lines)
    selected = select(pages)
    split = (repo / SPLIT).read_text(encoding="utf-8")
    sheets = json.loads(split)["folio_to_sheet"]
    refs = {m[1]: n for n, line in enumerate(split.splitlines(), 1)
            if (m := re.match(r'\s*"(f\d+)":\s*"[A-T]\d"', line))}
    with (repo / YALE).open(encoding="utf-8") as f:
        yale = {"f" + row["label"]: (n, row["match"]) for n, row in
                enumerate(csv.DictReader(f), 2) if row["status"] in ("search", "held", "partial")}
    early = {p: s for p, (_, leaf, s, herbal, _) in pages.items()
             if herbal and int(leaf[1:]) <= 56}
    check(early == {p: s for p, (_, s) in yale.items()}, "S90 coverage or sheet")
    for p, (_, leaf, s, _, _) in selected.items():
        check(sheets[leaf] == s and leaf in refs, p + " sheet")

    # Only explicit counts in the surviving inventories settle a page.
    check(lines[1771].strip() == "# Has two plants." and
          max((v[0], p) for p, v in pages.items() if v[0] < 1772)[1] == "f42r", "f42r")
    note = (repo / CAT).read_text(encoding="utf-8").splitlines()[38]
    check("f43v et f87v montrent chacune deux plantes" in note, "f87v")
    check(not (repo / "voynich_phase26/data/atlas_regions.json").exists(), "review restored atlas")
    check("atlas_regions.json" in (repo / "sources/missing.csv").read_text().splitlines()[150],
          "atlas ledger")
    evidence = {"f42r": (2, "ZL:1772"), "f87v": (2, "catalogue:39")}
    losses = lost_leaves(LOSSES, selected)
    present = {leaf for _, leaf, _, _, _ in pages.values() if leaf}
    check(set(losses) == {f"f{i}" for i in range(1, 117)} - present, "loss coverage")
    collation = (repo / COLL).read_text(encoding="utf-8").splitlines()
    for first, last, q, zl, col in LOSSES:
        label = str(first) if first == last else f"{first}-{last}"
        check(label in lines[zl-1] and "missing" in lines[zl-1], "loss notice")
        check(int(collation[col-1].split(",")[0]) == ord(q) - 64, "quire")
        if q not in ("P", "R"):
            neighbors = {f"f{first-1}", f"f{last+1}"}
            check(any(leaf in neighbors and sheet[0] == q for _, leaf, sheet, _, _ in
                      pages.values()), "quire neighbor")

    a, b, c, subtotal, pending = totals(selected, evidence, losses)
    out.mkdir(parents=True, exist_ok=False)
    write(out, "pages.csv", "page leaf sheet zl_line split_line s90_line r1 r2 r2_source r3",
          ((p, leaf, s, n, refs[leaf], yale[p][0] if p in yale else "", 1,
            *evidence.get(p, ("unsettled", "")), 1)
           for p, (n, leaf, s, _, _) in selected.items()))
    write(out, "losses.csv", "leaf quire zl_line collation_line imputed_pages added",
          ((leaf, q, zl, col, f"{leaf}r {leaf}v" if include else "", 2 if include else 0)
           for leaf, (q, zl, col, include) in losses.items()))
    write(out, "totals.csv", "r1 r2 r3 settled_pages settled_drawings unsettled_pages verdict",
          [(a, "unknown" if b is None else b, c, len(evidence), subtotal, pending,
            decision(a, b, c, subtotal))])


if __name__ == "__main__":
    fixtures()
    census(*(Path(arg) for arg in sys.argv[1:]))
