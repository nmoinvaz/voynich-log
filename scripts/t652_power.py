"""Freeze power results from line multisets before restoring the observed order."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t652_sources as src
from t652_sources import old, ROOT


def blind(groups, mutation):
    rows = old.subset(groups, False)
    return rows if mutation == "order" else [sorted(row) for row in rows]


def admit(n, false, hits, mutation):
    return n >= (999 if mutation == "limit" else 1000) and false <= 1 and hits >= 18


def validate(repo, dl, mutation):
    fixture = [[(True, ["q"]), (False, ["a", "y"]), (False, ["z", "a"])]]
    if blind(fixture, mutation) != [["a", "y"], ["a", "z"]]:
        raise ValueError("observed order retained")
    if [admit(n, f, h, mutation) for n, f, h in
            [(999, 1, 18), (1000, 1, 18), (1000, 2, 18), (1000, 1, 17)]] != [False, True, False, False]:
        raise ValueError("admission boundaries failed")
    prev = "" if mutation == "split" else 'prev="#one"'
    xml = f'<line><w {prev}>ab</w><w><choice><abbr>cat</abbr><expan>dog</expan></choice></w></line>'
    block = [src.german(ET.fromstring(xml)), ("x¬", ["x"], False, True),
             ("go home", ["go", "home"], False, False)]
    if list(src.marked(block, Counter())) != [(True, ["c"]), (False, ["x"]), (False, ["h"])]:
        raise ValueError("marked split fixture failed")
    sums = src.manifest(dl)
    if mutation == "hash":
        sums = sums[1:]
    if sums != (ROOT / "SHA256SUMS").read_text():
        raise ValueError("input hashes differ")
    with redirect_stdout(StringIO()) as log:
        old.checks(repo, dl, mutation)
        original = old.parse(dl, mutation)
        try:
            old.gate(original)
        except SystemExit as e:
            if str(e) != "control gate failed":
                raise
    if log.getvalue() != (ROOT.parent / "t641/t641.md").read_text():
        raise ValueError("T641 control reproduction failed")
    return original


def screen(repo, dl, mutation):
    old_panel = validate(repo, dl, mutation)
    new, counts, excluded = src.panel(dl)
    print("# T652 · Blind screening\n")
    print("T632 tables and the complete T641 control report reproduced. Synthetic and split checks passed.\n")
    print("## Physical lines\n")
    print("Removed is the fraction of all alphabetic physical lines losing their initial token.")
    print("Marked includes explicit links and split marks. Guessed counts vocabulary exclusions.\n")
    print("| ID | Physical | First | Later | Marked | Guessed | Removed | Empty |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    prior = (ROOT.parent / "t641/t641.md").read_text().split("## Within-line")[0]
    for row in prior.splitlines():
        if row.startswith("| ") and row.split("|")[1].strip() in old_panel:
            key, n, first, marked, joined, rare, _, empty, later = [x.strip() for x in row.split("|")[1:-1]]
            counts[key] = Counter(lines=int(n), first=int(first), later=int(later), marked=int(marked),
                                  joined=int(joined), rare=int(rare), empty=int(empty))
    candidates = old_panel | new
    for key, groups in candidates.items():
        c = counts[key]
        if c["first"] + c["later"] + c["empty"] != c["lines"] or c["later"] != len(blind(groups, mutation)):
            raise ValueError(f"line inventory inconsistent for {key}")
        guess = c["joined"] + c["rare"]
        lost = (c["marked"] + guess)/c["lines"]
        print(f"| {key} | {c['lines']} | {c['first']} | {c['later']} | {c['marked']} | "
              f"{guess} | {lost:.2%} | {c['empty']} |")
    print("\n## Power and admission\n")
    print("The z columns use the first integer crossing for each planted letter. Dashes mean no feasible pair.")
    print("Each control column counts hits in twenty runs. Admission requires power and length.\n")
    print("| ID | Later | Eligible | Low | z | High | z | False | Found | Power | Admit |")
    print("|---|---:|---:|---|---:|---|---:|---:|---:|---|---|")
    accepted = {}
    for key, groups in candidates.items():
        lines = blind(groups, mutation)
        cells, pair, false, hits = old.controls(lines)
        values = []
        for high, g in enumerate(pair or [None, None]):
            z = f"{cells[g].z(cells[g].target(high)):+.3f}" if g else "—"
            values += [g or "—", z]
        passed = admit(len(lines), false, hits, mutation)
        if passed:
            accepted[key] = groups
        print(f"| {key} | {len(lines)} | {len(cells)} | " + " | ".join(values) +
              f" | {false} | {hits} | {'yes' if false <= 1 and hits >= 18 else 'no'} | {'yes' if passed else 'no'} |")
    lat = len(src.LATIN.intersection(accepted))
    print(f"\nAdmitted {len(accepted)} of {len(candidates)} manuscripts, including {lat} Latin.\n")
    print("## Inventory only\n")
    print("Raw rows are TEI lines for short Berlin samples, all region lines for excluded Herne works,")
    print("and alphabetic lines for Paris pages without register IDs. None entered the power test.\n")
    print("| Source | Raw rows | Power |\n|---|---:|---|")
    for name, n in sorted(excluded.items()):
        print(f"| {name} | {n} | not tested |")
    if len(accepted) < 12 or lat < 4:
        raise SystemExit("insufficient witnesses")
    return accepted


if __name__ == "__main__":
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    mutation = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--mutate=")), None)
    if "--observe" in sys.argv:
        with redirect_stdout(StringIO()) as out:
            selected = screen(repo, dl, mutation)
        if out.getvalue() != (ROOT / "candidates.md").read_text():
            raise ValueError("selection differs from the frozen record")
        print("# T652 · Opening counts in the frozen sample")
        old.measure(selected)
    else:
        screen(repo, dl, mutation)
