"""T1595: how each producer script is named, and whether it changed after its finding was logged.

Usage: t1595_history.py OUT.csv
"""
import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "44fd9dc0"
SCRIPTS = {
    "T328": "t328_gap_junction", "T339": "t338_339", "T343": "t343_stem_columns", "T348": "t348_vertical_avoid",
    "T357": "t357_null_audit", "T374": "t374_end_knows", "T375": "t375_final_forms",
    "T380": "t380_reset_without_forms", "T389": "t389_panel", "T410": "t410_gap_split",
    "T414": "t414_boot t414_load t414_bh t414_p12 t414_p1b t383_context", "T422": "t422b_stem_squeeze",
    "T434": "t434_load t434c_restart_after_stem t434e_stem_asymmetry t434o_q_after_stem",
    "T439": "t439c_stem_neighbors t439d_fit_before_stem t439c3_curve_ban t439c2_pre_stem_checks",
    "T646": "t646_run t646_score", "T691": "t691_hands", "T729": "t729_marks", "T730": "t730_nosplit",
    "T732": "t732_transfer", "T734": "t734_rows t734_panel t734_joined", "T736": "t736_groups t721_post",
    "T738": "t738_gaps t738_after", "T739": "t739_gate", "T757": "t757_rows", "T763": "t763_units t763_report",
    "T779": "t779_lead",
}


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def rows(path):
    with open(ROOT / path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main(out):
    flagged = sorted({(r["finding"], r["task"]) for r in rows("results/t793/flagged.csv")},
                     key=lambda p: int(p[0][1:]))
    findings = {r["id"]: r for r in rows("findings.csv")}
    tasks = {r["id"]: r for r in rows("tasks.csv")}
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["finding", "task", "script", "named_in", "logged_commit", "later_commits"])
        for finding, task in flagged:
            if finding in ("F811", "F814", "F864", "F870"):
                continue
            if findings[finding]["task_id"] != task:
                raise ValueError(f"{finding}: task differs")
            logged = git("log", BASE, "--reverse", "--format=%h", f"-S\n{finding},{task},", "--", "findings.csv").split()[0]
            report = findings[finding]["result_file"]
            text = (ROOT / report).read_text(encoding="utf-8") if (ROOT / report).is_file() else ""
            for stem in SCRIPTS[task].split():
                script = next((f"scripts/{stem}{e}" for e in (".py",) if (ROOT / f"scripts/{stem}{e}").is_file()))
                named = [n for n, t in (("tasks.csv", tasks[task]["script"]), ("result_file", text)) if stem in t]
                later = git("log", "--format=%h", f"{logged}..{BASE}", "--", script).split()
                writer.writerow([finding, task, script, " ".join(named), logged, " ".join(later)])


if __name__ == "__main__":
    main(*sys.argv[1:])
