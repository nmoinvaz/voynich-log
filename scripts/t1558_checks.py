#!/usr/bin/env python3
"""Compare T596's numbers with the recount. Usage: t1558_checks.py COUNTS EFFECTS REPO OUTDIR"""
import csv
import json
import math
import sys
from pathlib import Path

TEXTS = {"unplanted": ("unplanted",), "2%": ("2%", "all"), "2% planted only": ("2%", "own"),
         "5%": ("5%", "all"), "5% planted only": ("5%", "own")}


# step, first pass from the plan, reviewed code, where
STEPS = {
    "skip_rosettes": ("every $L=B page, the Rosettes sheet included", "only pages named fNNr or fNNv, so fRos is skipped",
                      "scripts/t130_133.py:13,15"),
    "drop_nonletter_words": ("words with ? or @nnn; kept", "such words dropped and their neighbors paired",
                             "scripts/t130_133.py:20"),
    "tilde_joins": ("<~> ends a word", "<~> removed, joining the two words", "scripts/t130_133.py:19"),
    "plant_by_sample": ("join positions drawn with Random(5960).shuffle", "Random(5960).sample",
                        "scripts/t596_cut_coupling.py:58"),
    "shuffle_by_sample": ("null shuffles in place with shuffle", "a fresh sample per shuffle",
                          "scripts/t596_cut_coupling.py:22"),
    "joins_in_draw_order": ("joins listed in text order", "listed in draw order (moves only the exploratory excess)",
                            "scripts/t596_cut_coupling.py:71"),
    "join_glyph_lists": ("joined string cut into glyphs again", "the two glyph lists placed end to end",
                         "scripts/t596_cut_coupling.py:68"),
}


def unstated(effects, out):
    reviewed = effects["reviewed"]

    def show(x):
        return (f"n {x['n']}, positions {x['positions']}, D {x['D']:+.4f}, 5% n {x['n5']}, 5% D {x['D5']:+.4f}, "
                f"5% shift {x['shift5']:+.4f}")

    with open(out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "first_pass", "reviewed_code", "code", "reviewed_values", "with_first_pass_step"])
        for step, row in STEPS.items():
            w.writerow([step, *row, show(reviewed), show(effects[step])])


def tol(se, half=0.0):
    # both runs take one draw, so the two SEs are equal; the floor absorbs float rounding
    return 4 * math.sqrt(2) * se + half + 1e-12


def line_of(lines, path):
    at = 0
    for key in path:
        at = next(i for i in range(at, len(lines)) if f'"{key}":' in lines[i])
    return at + 1


def main():
    counts = json.loads(Path(sys.argv[1]).read_text())
    repo, out = Path(sys.argv[3]), Path(sys.argv[4])
    unstated(json.loads(Path(sys.argv[2]).read_text()), out)
    report = (repo / "results/t596/t596.json").read_text()
    target, jlines = json.loads(report), report.splitlines()
    md = (repo / "results/t596/t596.md").read_text().splitlines()
    findings = (repo / "findings.csv").read_text().splitlines()
    f669_at, f669 = next((i + 1, x) for i, x in enumerate(findings) if x.startswith("F669,"))
    base, doses, spread = counts["unplanted"], counts["doses"], counts["spread"]
    rows = []

    def add(name, source, then, now, limit, decides):
        if limit is None:
            diff, ok = "", then == now
        else:
            diff = abs(now - then)
            ok = diff <= limit
        rows.append({"name": name, "source": source, "t596": then, "recount": now,
                     "tolerance": "exact" if limit is None else f"{limit:.6g}",
                     "abs_diff": "" if diff == "" else f"{diff:.3g}",
                     "pass": "pass" if ok else "FAIL", "decides": "yes" if decides else "no"})

    def row_of(text):
        where = TEXTS[text]
        return base if where == ("unplanted",) else doses[where[0]][where[1]]

    def md_at(needle):
        return "results/t596/t596.md:%d" % next(i + 1 for i, x in enumerate(md) if x.startswith(needle))

    # the numbers F669 prints
    def printed(name, text, needle, now, se):
        assert text in f669, text
        then = float(text.replace(",", ""))
        half = 0.5 * 10 ** -len(text.partition(".")[2]) if "." in text else 0.5
        where = f"findings.csv:{f669_at}" + (f" {md_at(needle)}" if needle else "")
        add(name, where, then, round(now, 6), None if se is None else tol(se, half), True)

    def planted_se(dose, key, floor):
        return max(spread[dose][key], floor)

    five, two = doses["5%"], doses["2%"]
    add("unplanted split one-offs", f"findings.csv:{f669_at}", 1330, base["n"], None, True)
    printed("unplanted S", ".220", "| Unplanted", base["S"], base["SE_S"])
    printed("unplanted E", ".286", "| Unplanted", base["E"], base["SE_E"])
    printed("unplanted D", "-.066", "| Unplanted", base["D"], math.hypot(base["SE_S"], base["SE_E"]))
    printed("unplanted bootstrap SE", ".023", "| Unplanted", base["SE"], base["SE_SE"])
    printed("5% split one-offs", "1,737", "| 5% joined", five["all"]["n"], spread["5%"]["n"])
    printed("5% D", "-.027", "| 5% joined", five["all"]["D"],
            planted_se("5%", "D", math.hypot(five["all"]["SE_S"], five["all"]["SE_E"])))
    printed("5% bootstrap SE", ".022", "| 5% joined", five["all"]["SE"], five["all"]["SE_SE"])
    printed("2% planted-only D", "-.115", "| 2%, planted", two["own"]["D"],
            planted_se("2%", "own_D", math.hypot(two["own"]["SE_S"], two["own"]["SE_E"])))
    printed("5% planted-only D", "-.096", "| 5%, planted", five["own"]["D"],
            planted_se("5%", "own_D", math.hypot(five["own"]["SE_S"], five["own"]["SE_E"])))
    printed("2% shift / SE", "0.5", "| 2% | 250", two["shift_over_se"], spread["2%"]["shift_over_se"])
    printed("5% shift / SE", "1.7", "| 5% | 625", five["shift_over_se"], spread["5%"]["shift_over_se"])
    ex, ex_se = five["explore"], spread["5%"]["explore"]
    one, other = ex["joins that are one-offs"], ex["other joins"]
    printed("5% joins that are one-offs, excess", ".200", "| Joins that are", one["excess"],
            max(ex_se["joins that are one-offs"]["excess"], one["SE"]))
    printed("5% E (exploratory table)", ".287", "| All joins", five["all"]["E"],
            planted_se("5%", "all_E", five["all"]["SE_E"]))
    printed("5% other joins, count", "143", "| Other joins", other["n"], ex_se["other joins"]["n"])
    printed("5% other joins, excess", ".613", "| Other joins", other["excess"],
            max(ex_se["other joins"]["excess"], other["SE"]))
    add("gate at 5% (shift >= 2 SE)", md_at("| 5% | 625"), "fail", "pass" if counts["pass"] else "fail", None, True)
    add("verdict", md_at("Verdict:"), target["verdict"], "supported-gate" if counts["pass"] else "control-failed",
        None, True)

    # every other number in t596.json
    def js(path):
        value = target
        for key in path:
            value = value[key]
        return value, f"results/t596/t596.json:{line_of(jlines, path)}"

    def other_row(name, path, now, se):
        then, where = js(path)
        add(name, where, then, now, None if se is None else tol(se), False)

    for text in TEXTS:
        mine, p = row_of(text), ("controls", "texts", text)
        dose = text.split()[0]
        who = "own" if "only" in text else "all"
        planted = text != "unplanted"
        shuffle_d = math.hypot(mine["SE_S"], mine["SE_E"])
        other_row(f"{text}: n", p + ("n",), mine["n"],
                  spread[dose]["own_n" if who == "own" else "n"] if planted else None)
        share = mine["multi"]
        other_row(f"{text}: share with several cuts", p + ("multi",), share,
                  math.sqrt(share * (1 - share) / mine["n"]))
        other_row(f"{text}: across-space pairs", p + ("spaces",), base["spaces"] if not planted
                  else doses[dose]["spaces"], None)
        for key in ("S", "E"):
            other_row(f"{text}: {key}", p + (key,), mine[key],
                      max(spread[dose][f"{who}_{key}"], mine[f"SE_{key}"]) if planted else mine[f"SE_{key}"])
        other_row(f"{text}: D", p + ("D",), mine["D"],
                  max(spread[dose]["own_D" if who == "own" else "D"], shuffle_d) if planted else shuffle_d)
        other_row(f"{text}: bootstrap SE", p + ("SE",), mine["SE"], mine["SE_SE"])
        other_row(f"{text}: E at S's size", p + ("E_at_n",), mine["E_at_n"],
                  max(spread[dose][f"{who}_E"], mine["SE_E"]) if planted else mine["SE_E"])

    for dose, mine in doses.items():
        p = ("controls", "doses", dose)
        other_row(f"{dose}: joins", p + ("joins",), mine["joins"], None)
        other_row(f"{dose}: common neighbor positions", p + ("spots",), mine["spots"], None)
        other_row(f"{dose}: split one-offs from joins", p + ("own",), mine["own"]["n"], spread[dose]["own_n"])
        share = mine["cut_is_join"]
        other_row(f"{dose}: share cut at the join", p + ("cut_is_join",), share,
                  math.sqrt(share * (1 - share) / mine["own"]["n"]))
        other_row(f"{dose}: shift", p + ("shift",), mine["shift"], spread[dose]["shift"])
        other_row(f"{dose}: SE of the shift rule", p + ("se",), mine["se"],
                  max(base["SE_SE"], mine["all"]["SE_SE"]))
        for group, got in mine["explore"].items():
            p = ("exploratory", dose, group)
            se = spread[dose]["explore"][group]
            other_row(f"{dose} {group}: n", p + ("n",), got["n"], se["n"])
            other_row(f"{dose} {group}: excess", p + ("excess",), got["excess"], max(se["excess"], got["SE"]))
            other_row(f"{dose} {group}: E", p + ("E",), mine["all"]["E"],
                      max(spread[dose]["all_E"], mine["all"]["SE_E"]))

    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    deciding = [r for r in rows if r["decides"] == "yes"]
    exact = sum(r["abs_diff"] != "" and float(r["abs_diff"]) < 1e-12 for r in rows if r["decides"] == "no")
    print(f"rows {len(rows)}, deciding {len(deciding)}, failing {sum(r['pass'] == 'FAIL' for r in rows)}, "
          f"deciding failing {sum(r['pass'] == 'FAIL' for r in deciding)}, "
          f"other rows within 1e-12 {exact} of {len(rows) - len(deciding)}")
    for r in rows:
        if r["pass"] == "FAIL":
            print("FAIL", r["name"], r["source"], r["t596"], r["recount"])


if __name__ == "__main__":
    main()
