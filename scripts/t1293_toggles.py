#!/usr/bin/env python3
"""Count the units whose n or E change when one reviewed convention is switched off (T1293)."""
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "scripts/t1293_recount.py").read_text()

VARIANTS = {
    "unreadable words kept (T732 left out)": [
        ("            elif readable(token):\n                gaps",
         "            elif GLYPH.findall(token):\n                gaps"),
        ("    yield from t732_units()\n", "")],
    "no Currier-language filter": [
        ('seq = [line for line in lines(reading) if line["language"]]', "seq = lines(reading)"),
        ('for language in "AB":\n        current', 'for language in ("A", "B", None):\n        current')],
    "all page names": [('PAGE = r"f\\d+[rv]\\d?"', 'PAGE = r"f\\w+"')],
    "end mark closes a paragraph": [
        ('            current["lines"].append(line)\n',
         '            current["lines"].append(line)\n            if line["end"]:\n                current = None\n')],
    "label under line skips unreadable lines": [
        ('        if kind[0] == "P":\n            line = got',
         '        if kind[0] == "P" and got is not None:\n            line = got')],
    "no space in the alignment": [("x += len(glyphs(w)) + 1", "x += len(glyphs(w))"),
                                  ("return out, x - 1", "return out, x")],
}


def build(changes):
    source = SOURCE
    for old, new in changes:
        assert old in source, old
        source = source.replace(old, new)
    module = types.ModuleType("variant")
    module.__file__ = str(ROOT / "scripts/t1293_recount.py")
    exec(compile(source, "variant", "exec"), module.__dict__)
    return module, {key: (unit.n, round(unit.E, 2)) for key, unit, _ in module.units()}


def main():
    module, base = build([])
    sides = module.logged_sides()
    for name, changes in VARIANTS.items():
        _, got = build(changes)
        compared = [k for k in sides if k in got or "T732" not in name or k[0] != "F822"]
        changed = [k for k in compared if got.get(k) != base[k]]
        null = sorted(k for k in changed if sides[k] == "null")
        print(f"{name}: {len(changed)} of {len(compared)} units change n or E, {len(null)} null")
        for key in null:
            print("   ", *key, "reviewed", base[key], "variant", got.get(key))


if __name__ == "__main__":
    main()
