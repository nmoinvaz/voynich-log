"""T968: rebuild T956's f115r census from the transcriptions alone.

usage: python3 -I -B t968_recount.py DATA_DIR OUT_DIR
"""
import csv
import ctypes
import hashlib
import os
import re
import sys

FILES = ("ZL3b-n", "IT2a-n", "GC2a-n")
PAGE = "f115r"
HEADER = re.compile(r"^<(f\d+[rv]\d*)>\s*(.*)$")
LOCUS = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),([@+*=~&/!])([A-Za-z]\w?)>(.*)$")
KNOWN = "12345"


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def uncomment(text):
    return re.sub(r"<!.*?>", "", text)


def native_tokens(text):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", uncomment(text))
    text = text.replace("{", "").replace("}", "")
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\s", "", text)
    return [t for t in re.split(r"[.,]", text) if t]


def census(path):
    loci, events, flags = [], [], []
    page, hand = None, ""
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            if line.startswith("#"):
                continue
            head = HEADER.match(line)
            if head:
                page = head[1]
                value = re.search(r"\$H=([^\s>]+)", head[2])
                value = value[1] if value else ""
                hand = value if value and value in KNOWN else ""
                if page == PAGE:
                    events.append((line_no, "header", "", value))
                continue
            locus = LOCUS.match(line)
            if not locus:
                if page == PAGE and line.strip():
                    flags.append((line_no, "unparsed line"))
                continue
            if locus[1] != PAGE:
                continue
            if page != PAGE:
                flags.append((line_no, "locus outside its page"))
            number, locator, ltype, body = locus[2], locus[3], locus[4], locus[5].strip()
            visible = uncomment(body)
            values = re.findall(r"<@H=([^>]*)>", visible)
            for value in values:
                events.append((line_no, "tag", number, value))
            bad = len(re.findall(r"<@H", visible)) != len(values) or any(
                v not in tuple(KNOWN) + ("@",) for v in values)
            if bad or len(set(values)) > 1:
                flags.append((line_no, "malformed tag" if bad else "conflicting tags"))
                hand = ""
            elif values:
                hand = "" if values[0] == "@" else values[0]
            if not number.isdigit():
                flags.append((line_no, "non-numeric locus"))
            loci.append({
                "line": line_no, "number": number, "locator": locator, "type": ltype,
                "hand": hand, "start": "<%>" in visible, "end": "<$>" in visible,
                "tokens": len(native_tokens(body)), "paragraph": 0,
            })
    return loci, events, flags


def paragraphs(loci):
    groups, previous_end = [], True
    for locus in loci:
        if not locus["type"].startswith("P"):
            continue
        if previous_end or locus["start"]:
            groups.append([])
        groups[-1].append(locus)
        locus["paragraph"] = len(groups)
        previous_end = locus["end"]
    return groups


def paragraph_hand(group):
    hands = {l["hand"] for l in group}
    known = sorted(hands - {""})
    if len(known) > 1:
        return "mixed"
    if "" in hands:
        return "unresolved"
    return known[0]


def runs(loci):
    out = []
    for locus in (l for l in loci if l["type"].startswith("P")):
        if not out or out[-1][-1]["hand"] != locus["hand"]:
            out.append([])
        out[-1].append(locus)
    return out


def switches(loci):
    out, last = [], None
    for locus in (l for l in loci if l["type"].startswith("P") and l["hand"]):
        if last and locus["hand"] != last["hand"]:
            out.append((last, locus))
        last = locus
    return out


def write(out_dir, name, header, rows):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(data_dir, out_dir):
    below_normal()
    os.makedirs(out_dir, exist_ok=True)
    tables = {name: [] for name in ("inputs", "loci", "events", "flags", "paragraphs", "runs",
                                    "switches", "hands", "summary")}
    shown = True
    for name in FILES:
        path = os.path.join(data_dir, name + ".txt")
        with open(path, "rb") as handle:
            tables["inputs"].append((name, hashlib.sha256(handle.read()).hexdigest()))
        loci, events, flags = census(path)
        groups = paragraphs(loci)
        hands = [paragraph_hand(g) for g in groups]
        for l in loci:
            tables["loci"].append((name, l["line"], l["number"], l["locator"], l["type"],
                                   l["hand"], l["paragraph"] or "", int(l["start"]),
                                   int(l["end"]), l["tokens"]))
        tables["events"] += [(name,) + e for e in events]
        tables["flags"] += [(name,) + f for f in flags]
        for index, (group, hand) in enumerate(zip(groups, hands), 1):
            tables["paragraphs"].append((name, index, group[0]["number"], group[-1]["number"],
                                         len(group), hand, sum(l["tokens"] for l in group)))
        for index, run in enumerate(runs(loci), 1):
            tables["runs"].append((name, index, run[0]["hand"], run[0]["number"],
                                   run[-1]["number"], len(run), sum(l["tokens"] for l in run)))
        for before, after in switches(loci):
            tables["switches"].append((name, after["number"], after["line"], before["hand"],
                                       after["hand"], after["paragraph"], before["number"]))
        for hand in KNOWN:
            lines = [l for l in loci if l["type"].startswith("P") and l["hand"] == hand]
            whole = [(i, g) for i, (g, h) in enumerate(zip(groups, hands), 1) if h == hand]
            if lines or whole:
                tables["hands"].append((
                    name, hand, len(lines), sum(l["tokens"] for l in lines), len(whole),
                    " ".join(str(i) for i, _ in whole), sum(len(g) for _, g in whole),
                    sum(l["tokens"] for _, g in whole for l in g)))
        p_loci = [l for l in loci if l["type"].startswith("P")]
        mixed, unresolved = hands.count("mixed"), hands.count("unresolved")
        shown = shown and len({h for h in hands if h in tuple(KNOWN)}) >= 2 \
            and not mixed and not unresolved
        tables["summary"].append((
            name, len(loci), len(p_loci), len(groups), mixed, unresolved,
            sum(not l["hand"] for l in p_loci), len(flags), sum(l["tokens"] for l in p_loci)))

    call = "refuted" if any(r[4] for r in tables["summary"]) else \
        "supported" if shown else "undecided"
    write(out_dir, "inputs.csv", ("file", "sha256"), tables["inputs"])
    write(out_dir, "loci.csv", ("file", "file_line", "locus", "locator", "type", "hand",
                                "paragraph", "start_mark", "end_mark", "tokens"), tables["loci"])
    write(out_dir, "events.csv", ("file", "file_line", "kind", "locus", "value"), tables["events"])
    write(out_dir, "flags.csv", ("file", "file_line", "flag"), tables["flags"])
    write(out_dir, "paragraphs.csv", ("file", "paragraph", "first", "last", "lines", "hand",
                                      "tokens"), tables["paragraphs"])
    write(out_dir, "runs.csv", ("file", "run", "hand", "first", "last", "lines", "tokens"),
          tables["runs"])
    write(out_dir, "switches.csv", ("file", "locus", "file_line", "from_hand", "to_hand",
                                    "paragraph", "previous_locus"), tables["switches"])
    write(out_dir, "hands.csv", ("file", "hand", "line_lines", "line_tokens", "paragraphs",
                                 "paragraph_ids", "paragraph_lines", "paragraph_tokens"),
          tables["hands"])
    write(out_dir, "summary.csv", ("file", "loci", "p_loci", "paragraphs", "mixed",
                                   "unresolved_paragraphs", "unresolved_p_loci", "flags",
                                   "p_tokens"), tables["summary"])
    print("census call:", call)


if __name__ == "__main__":
    main(*sys.argv[1:])
