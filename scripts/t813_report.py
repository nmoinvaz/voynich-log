"""Describe the archived calls and the separate B-only stability rule."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results/t813"
NAMES = ["V0","V1","V2","V3","V4"]
LABELS = ["Original", "Second branches", "Question barriers", "All omission barriers", "Second then question"]


def read(path):
    return json.loads(path.read_text())


def required(test, message):
    if not test:
        raise ValueError(message)


def make():
    rows, summary, controls = [], [], []
    for variant, label in zip(NAMES,LABELS):
        directory = ROOT / variant
        score = read(directory/"score.json")
        cells = score["cells"]
        valid = all(cells[rd]["pooled"]["gate"] and cells[rd]["B"]["gate"]
                    and all(score["controls"][rd].values()) for rd in cells)
        present = []
        for rd, group in cells.items():
            n = read(directory/f"counts_{rd}.json")
            for c, values in group.items():
                x, bar = values["X"], values["bar"]
                required(values["present"] == (x>bar), "strict bar")
                required(values["gate"] == (values["detected"]>=16), "gate")
                rows.append([variant,rd,c,n[c]["pages"],n[c]["words"],n[c]["slots"],x,
                             values["null_mean"],round(bar,8),round(x-bar,8),values["detected"],
                             "pass" if values["gate"] else "fail","above" if x>bar else "at or below"])
                for text in ("bible","pliny"):
                    ctrl = read(directory/f"control_{rd}_{text}_{c}.json")
                    controls.append([variant,rd,c,text,ctrl["X"],round(ctrl["bar"],8),ctrl["present"]])
                    if c == "pooled":
                        required(ctrl["present"] == score["controls"][rd][text], "pooled control")
            present.append(group["B"]["present"])
        summary.append([variant,label,score["call"],"untestable" if not valid else
                        "both above" if all(present) else "miss"])
    for name, columns, records in [
        ("cells","variant reading cell pages words slots X null_mean bar margin detected gate comparison",rows),
        ("controls","variant reading cell text X bar above",controls),
        ("calls","variant setting T790_call B_check",summary)]:
        with (ROOT/(name+".csv")).open("w",newline="") as handle:
            writer = csv.writer(handle,lineterminator="\n")
            writer.writerow(columns.split())
            writer.writerows(records)
    lines = ["# T813 · Observed windows and controls", "",
             "Each gate needs at least 16 detections in 20 planted trials. Margin is X minus the bar.",
             "The comparison uses the unrounded bar. The controls table lists both Latin texts.",
             "Only the pooled controls decide validity.", ""]
    for header, data in [
        ("Variant | Reading choice | T790 call | B check",summary),
        ("Variant | Reading | Cell | Pages | Words | Slots | X | Null mean | Bar | Margin | Detected | Gate | X vs bar",rows),
        ("Variant | Reading | Cell | Text | X | Bar | Above",controls)]:
        lines += ["| "+header+" |","|"+"---|"*(1+header.count("|"))]
        lines.extend("| "+" | ".join(map(str,row))+" |" for row in data)
        lines.append("")
    (ROOT/"tables.md").write_text("\n".join(lines))
    print(*summary,sep="\n")


if __name__=="__main__":
    make()
