"""Effect of each parse step that differs from the first pass, applied alone and all together.

usage: python3.14 -I -B t1272_steps.py SCRIPT_DIR IVTFF_DIR TABLES_JSON OUT_CSV
"""
import importlib.util
import json
import math
import sys


def load(script_dir):
    spec = importlib.util.spec_from_file_location("recount", f"{script_dir}/t1272_recount.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measure(r, data_dir, tables, conv):
    out = {}
    parsed = {name: r.parse(f"{data_dir}/{name}-n.txt", conv)
              for name in ("ZL3b", "IT2a", "GC2a", "FG2a", "CD2a")}
    zl_pages, zl_lines = parsed["ZL3b"]
    rows = {name: r.margin_rows(pages, lines, name, tables)[0]
            for name, (pages, lines) in parsed.items()}
    rows["post"] = r.post_rows(zl_pages, zl_lines, tables, conv)
    for name, value in rows.items():
        observed, expected = r.page_counts(r.by_page(value))
        out[f"{name} rows"] = len(value)
        out[f"{name} total"] = sum(observed)
        out[f"{name} expected"] = round(math.fsum(expected), 2)
    for name in ("FG2a", "CD2a"):
        check = r.map_check(name, parsed[name][1], zl_lines, tables)
        out[f"{name} map"] = f"{check['agree8']}/{check['aligned']}"
    gaps = r.gap_check(parsed["CD2a"][1], zl_lines, conv)
    out["CD2a gaps"] = f"{gaps['on_zl_gap_line']}/{gaps['gaps']}"
    return out


def main():
    script_dir, data_dir, table_path, out_path = sys.argv[1:5]
    r = load(script_dir)
    with open(table_path, encoding="utf-8") as handle:
        tables = json.load(handle)
    base = measure(r, data_dir, tables, r.PLAN)
    runs = {name: measure(r, data_dir, tables, dict(r.PLAN, **{name: True})) for name in r.PLAN}
    runs["all"] = measure(r, data_dir, tables, r.REVIEWED)
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("step,quantity,first_pass,with_step\n")
        for step, values in runs.items():
            for key, value in values.items():
                if value != base[key]:
                    handle.write(f"{step},{key},{base[key]},{value}\n")


if __name__ == "__main__":
    main()
