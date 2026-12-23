"""T1319: independent recount of T089 from ZL3b."""
import argparse
import csv
import json
import os
import re
import sys
from fractions import Fraction

ENDINGS = ["dy", "in", "y", "m", "lr", "other"]
GROUPS = ["short", "long"]
POSITIONS = ["final", "mid"]

BLIND = {
    "loci": "P",        # P | all
    "comma": "split",   # split | join
    "gap": "split",     # split | join
    "bad": "keep",      # keep | drop
    "mid": "inner",     # inner | notlast | notfirst | all
    "short_min": "3",
    "short_max": "6",
    "long_min": "10",
    "pages": "all",     # all | rv (drop page names without r or v, such as fRos)
    "tilde": "split",   # split | join
    "braces": "keep",   # keep | drop the letters inside {...}
    "alt": "first",     # first | last branch of [a:b]
    "length": "kept",   # kept | all: whether dropped words still count toward line length
}

# T089's own choices where the report and task row are silent, read after the blind counts.
JUDGED = dict(BLIND, pages="rv", tilde="join", bad="drop", braces="drop")


def below_normal():
    if os.name == "nt":
        import ctypes
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise OSError("cannot lower priority")


def loci(path):
    """Yield (file line, page, language, locus type, text)."""
    page = lang = None
    with open(path, encoding="utf-8") as f:
        for number, raw in enumerate(f, 1):
            head = re.match(r"<(f[^.>,]+)>\s*(<!.*)?$", raw.rstrip())
            if head:
                page = head.group(1)
                found = re.search(r"\$L=(\w)", head.group(2) or "")
                lang = found.group(1) if found else None
                continue
            row = re.match(r"<(f[^.>]+)\.[^,>]+,.([A-Za-z])[^>]*>\s*(.*)$", raw.rstrip())
            if row:
                if row.group(1) != page:
                    raise ValueError(f"line {number}: locus outside its page")
                yield number, page, lang, row.group(2), row.group(3)


def words(text, conv):
    text = re.sub(r"<![^>]*>", "", text)
    branch = 0 if conv["alt"] == "first" else -1
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[branch], text)
    text = text.replace("<->", "." if conv["gap"] == "split" else "")
    text = text.replace("<~>", "." if conv["tilde"] == "split" else "")
    text = re.sub(r"<[^>]*>", "", text)
    if conv["braces"] == "drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "." if conv["comma"] == "split" else "")
    found = [w for w in (p.strip() for p in text.split(".")) if w]
    kept = found
    if conv["bad"] == "drop":
        kept = [w for w in found if re.fullmatch(r"[a-z]+", w)]
    return kept, len(found if conv["length"] == "all" else kept)


def ending(word):
    if word.endswith("dy"):
        return "dy"
    if word.endswith("in"):
        return "in"
    if word[-1] in "ym":
        return word[-1]
    if word[-1] in "lr":
        return "lr"
    return "other"


def read_lines(dl, conv):
    path = os.path.join(dl, "ZL3b-n.txt")
    for number, page, lang, kind, text in loci(path):
        if conv["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        if lang == "B" and (conv["loci"] == "all" or kind == "P"):
            kept, size = words(text, conv)
            if kept:
                yield number, page, kept, size


def count(lines, conv):
    low, high = int(conv["short_min"]), int(conv["short_max"])
    long_min = int(conv["long_min"])
    mid = {"inner": slice(1, -1), "notlast": slice(0, -1),
           "notfirst": slice(1, None), "all": slice(None)}[conv["mid"]]
    n_lines = dict.fromkeys(GROUPS, 0)
    cells = {(g, p, e): 0 for g in GROUPS for p in POSITIONS for e in ENDINGS}
    members = []
    for number, page, ws, size in lines:
        if low <= size <= high:
            group = "short"
        elif size >= long_min:
            group = "long"
        else:
            continue
        n_lines[group] += 1
        members.append((number, page, group, size, ws[-1], ending(ws[-1])))
        cells[group, "final", ending(ws[-1])] += 1
        for w in ws[mid]:
            cells[group, "mid", ending(w)] += 1
    return n_lines, cells, members


def values(n_lines, cells):
    """Exact values keyed like the deciding rows; shares and changes are in points."""
    share = {}
    for g in GROUPS:
        for p in POSITIONS:
            total = sum(cells[g, p, e] for e in ENDINGS)
            for e in ENDINGS:
                share[g, p, e] = Fraction(100 * cells[g, p, e], total)
    out = {f"lines.{g}": Fraction(n_lines[g]) for g in GROUPS}
    for e in ENDINGS:
        for p in POSITIONS:
            for g in GROUPS:
                out[f"{e}.{p}.{g}"] = share[g, p, e]
        out[f"{e}.change"] = share["long", "final", e] - share["short", "final", e]
    out["one_glyph_gain"] = sum(out[f"{e}.change"] for e in ["y", "m", "lr"])
    return out


def write(out_dir, conv, n_lines, cells, members):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "counts.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "position", "ending", "count", "total"])
        for g in GROUPS:
            for p in POSITIONS:
                total = sum(cells[g, p, e] for e in ENDINGS)
                for e in ENDINGS:
                    w.writerow([g, p, e, cells[g, p, e], total])
    with open(os.path.join(out_dir, "lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_line", "page", "group", "words", "last_word", "ending"])
        w.writerows(members)
    exact = values(n_lines, cells)
    with open(os.path.join(out_dir, "values.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"conventions": conv,
                   "values": {k: {"exact": str(v), "shown": f"{float(v):.4f}"}
                              for k, v in exact.items()}},
                  f, indent=1)
        f.write("\n")


def main():
    below_normal()
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--judged", action="store_true")
    args = ap.parse_args()
    conv = dict(JUDGED if args.judged else BLIND)
    for item in args.set:
        key, value = item.split("=", 1)
        if key not in conv:
            sys.exit(f"unknown convention {key}")
        conv[key] = value
    n_lines, cells, members = count(read_lines(args.dl, conv), conv)
    write(args.out, conv, n_lines, cells, members)
    for key, v in values(n_lines, cells).items():
        print(f"{key}\t{float(v):.4f}")


if __name__ == "__main__":
    main()
