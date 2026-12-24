"""T1757: how each source marks paragraph blocks, and which of T1752's manuscripts qualify.

Method: results/t1757/plan.md. Reads layout only: no word's form is read.

Usage: t1757_blocks.py check
       t1757_blocks.py DL OUT
"""
import hashlib
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1752_pool  # noqa: E402

t = t1752_pool.t
load = t.t1731_load
ROOT = load.ROOT
MIN_QUALIFYING = 4
# T1752's script checks the hashes of everything it reuses in turn
PINS = {
    "scripts/t1752_pool.py": "95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c",
    "results/t1752/manuscripts.json": "a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3",
}


def box(coordinates):
    points = [tuple(map(float, p.split(","))) for p in coordinates.split()]
    xs, ys = [x for x, _ in points], [y for _, y in points]
    return min(xs), max(xs), min(ys), max(ys)


def share(a0, a1, b0, b1):
    """The overlap of two spans as a share of the shorter."""
    return (min(a1, b1) - max(a0, b0)) / max(1.0, min(a1 - a0, b1 - b0))


def columns(blocks):
    """Blocks (box, lines) grouped into columns: x-ranges overlapping by more than half."""
    out = []
    for block in sorted(blocks):
        x0, x1 = block[0][:2]
        for column in out:
            if any(share(x0, x1, *other[0][:2]) > 0.5 for other in column):
                column.append(block)
                break
        else:
            out.append([block])
    return out


def stacked(column, least):
    """Blocks of at least `least` lines, top down, leaving out any that lies over the one above."""
    out = []
    for block in sorted((b for b in column if b[1] >= least), key=lambda b: b[0][2]):
        if not out or share(*block[0][2:], *out[-1][0][2:]) <= 0.5:
            out.append(block)
    return out


def census(pages):
    """Counts over pages, each a list of (box, lines)."""
    n = Counter(columns=0, blocks=0, empty_blocks=0, lines=0, columns_with_2_blocks_of_any_kind=0,
                columns_with_2_stacked_text_blocks=0, columns_with_2_stacked_blocks_of_2_lines=0,
                lines_below_another_block=0, lines_2_or_more_below_column_top=0)
    for blocks in pages:
        for column in columns(blocks):
            text = stacked(column, 1)
            n["columns"] += 1
            n["blocks"] += len(column)
            n["empty_blocks"] += sum(lines == 0 for _, lines in column)
            n["lines"] += sum(lines for _, lines in column)
            n["columns_with_2_blocks_of_any_kind"] += len(column) > 1
            n["columns_with_2_stacked_text_blocks"] += len(text) > 1
            n["columns_with_2_stacked_blocks_of_2_lines"] += len(stacked(column, 2)) > 1
            above = 0
            for _, lines in text:
                if above:
                    n["lines_below_another_block"] += lines
                if above >= 2:
                    n["lines_2_or_more_below_column_top"] += lines
                above += lines
    return dict(n)


def qualifies(counts):
    """More than half of the columns hold two or more stacked blocks with text."""
    return 2 * counts["columns_with_2_stacked_text_blocks"] > counts["columns"] > 0


def herne(dl):
    """Manuscript -> (pages of tagged paragraph blocks, pages of untagged regions, pages read)."""
    out = {}
    for key, get in load.herne_regions(dl, load.PLAIN):
        entry = out.setdefault(key, ({}, {}, set()))
        page = get("image_filename"), get("folium")
        entry[2].add(page)
        tagged = get("region_type", "") == "paragraph"
        block = box(get("coordinates")), len(get("text").splitlines())
        entry[0 if tagged else 1].setdefault(page, []).append(block)
    return out


def german(dl):
    """Manuscript -> counts of its TEI surfaces and of the zones that hold lines."""
    out = {}
    with ZipFile(dl / load.L.BERLIN) as archive:
        for name in sorted(archive.namelist()):
            shelf = Path(name).stem
            if not name.endswith(".zip") or shelf not in load.L.GERMAN:
                continue
            with ZipFile(BytesIO(archive.read(name))) as inner:
                doc = ET.fromstring(inner.read(shelf + "_all_transcriptions.xml"))
            surfaces = doc.findall(".//{*}surface")
            zones = [[z for z in s.iter() if z.tag.endswith("}zone") or z.tag == "zone"]
                     for s in surfaces]
            holding = [[z for z in zs if any(c.tag.split("}")[-1] == "line" for c in z)] for zs in zones]
            out[load.L.GERMAN[shelf]] = {
                "surfaces": len(surfaces),
                "zones_holding_lines": dict(sorted(Counter(z.get("type") for h in holding for z in h).items())),
                "most_line_zones_on_a_surface": max(map(len, holding)),
                "lines_in_those_zones": sum(c.tag.split("}")[-1] == "line" for h in holding for z in h for c in z)}
    return out


def run(dl, out):
    t1752_pool.check_pins()
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")
    load.check_pins(dl)
    keys = t.load_json(ROOT / "results" / "t1752", "manuscripts.json")["order"]
    dutch, deutsch = herne(dl), german(dl)
    manuscripts = {}
    for key in keys:
        if key in deutsch:
            entry = deutsch[key]
            paragraph = sum(v for kind, v in entry["zones_holding_lines"].items() if kind == "paragraph")
            manuscripts[key] = {"language": "German", **entry, "paragraph_blocks": paragraph, "qualifies": False}
            continue
        tagged, untagged, pages = dutch[key]
        counts = census(tagged.values())
        manuscripts[key] = {"language": "Middle Dutch", "pages": len(pages),
                            "pages_with_a_paragraph_block": len(tagged), "tagged": counts,
                            "untagged_regions_as_blocks": census(untagged.values()),
                            "qualifies": qualifies(counts)}
    dutch_keys = [k for k in keys if k in dutch]
    qualifying = [k for k in keys if manuscripts[k]["qualifies"]]
    readings = {
        "plan_more_than_half_of_columns": qualifying,
        "any_one_column_with_stacked_text_blocks":
            [k for k in dutch_keys if manuscripts[k]["tagged"]["columns_with_2_stacked_text_blocks"]],
        "any_one_column_with_two_blocks_of_any_kind":
            [k for k in dutch_keys if manuscripts[k]["tagged"]["columns_with_2_blocks_of_any_kind"]],
        "any_one_column_with_stacked_blocks_of_2_lines":
            [k for k in dutch_keys if manuscripts[k]["tagged"]["columns_with_2_stacked_blocks_of_2_lines"]]}
    t.dump(out, "blocks.json", {"admitted_by_T1752": keys, "manuscripts": manuscripts,
                                "qualifying": qualifying, "left_out": len(keys) - len(qualifying),
                                "need": MIN_QUALIFYING, "decidable": len(qualifying) >= MIN_QUALIFYING,
                                "readings": readings})


def check():
    assert box("1,2 5,2 5,9 1,9") == (1, 5, 2, 9)
    left, under, right = ((0, 10, 0, 10), 8), ((1, 9, 12, 20), 3), ((20, 30, 0, 20), 9)
    assert columns([right, under, left]) == [[left, under], [right]]
    over = ((0, 10, 1, 9), 4)
    assert stacked([under, left, over], 1) == [left, under] and stacked([under, left], 4) == [left]
    got = census([[left, under, right], [((0, 10, 0, 1), 0), ((0, 10, 2, 9), 5)]])
    assert got["columns"] == 3 and got["columns_with_2_blocks_of_any_kind"] == 2
    assert got["columns_with_2_stacked_text_blocks"] == 1 and got["empty_blocks"] == 1
    assert got["lines"] == 25 and got["lines_below_another_block"] == 3
    assert got["lines_2_or_more_below_column_top"] == 3
    assert not qualifies(got) and qualifies({"columns": 3, "columns_with_2_stacked_text_blocks": 2})
    assert not qualifies({"columns": 2, "columns_with_2_stacked_text_blocks": 1})
    assert not qualifies({"columns": 0, "columns_with_2_stacked_text_blocks": 0})
    print("check passed")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        run(Path(sys.argv[1]), sys.argv[2])
