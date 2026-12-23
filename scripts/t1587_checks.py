"""Compare T631's numbers with the recount under plan.md. Arguments: judged counts, blind counts,
output csv."""
import csv
import json
import math
import sys
from pathlib import Path

ZL, IT = "braced-kept/ZL3b-n", "braced-kept/IT2a-n"
README, F707 = "results/t631/README.md", "findings.csv:708"


def main():
    judged = json.loads(Path(sys.argv[1]).read_text())
    blind = json.loads(Path(sys.argv[2]).read_text())
    rows, failed = [], []

    def add(name, source, target, mine, tolerance, ok, was, deciding=True):
        rows.append({"name": name, "source": source, "T631": target, "recount": mine,
                     "tolerance": tolerance, "blind": was, "deciding": "yes" if deciding else "no",
                     "pass": "pass" if ok else "fail"})

    def exact(name, source, target, mine, was):
        add(name, source, target, mine, 0, mine == target, was)

    def near(name, source, target, mine, se_t, se_o, half, was):
        tolerance = 4 * math.hypot(se_t, se_o) + half
        add(name, source, target, f"{mine:.6g}", f"{tolerance:.6g}",
            abs(target - mine) <= tolerance + 1e-12, f"{was:.6g}")

    for key, tag, ends, m_excess, m_z in ((ZL, "ZL", 2581, .142, 36.2), (IT, "IT", 2588, .152, 33.9)):
        end, was = judged[key]["end"], blind[key]["end"]
        exact(f"{tag} matched ends", "results/t631/end.md", ends, end["matched"], was["matched"])
        se = end["sd_x"] / math.sqrt(500) / end["matched"]
        near(f"{tag} m excess", "results/t631/end.md", m_excess, end["excess"], se, se, .0005,
             was["excess"])
        z_se = [math.sqrt(1 / 500 + z * z / 1000) for z in (m_z, end["z"])]
        near(f"{tag} m z", f"results/t631/end.md; {F707}", m_z, end["z"], *z_se, .05, was["z"])

    def plant_row(key, tag, arm, field, source, target, half, scale=1.0, label=None):
        entry = judged[key]
        sd = entry[arm + "_spread"][field]["sd"]
        near(f"{tag} {arm} {label or field}", source, target, entry[arm][field] * scale,
             sd * scale, sd * scale, half, blind[key][arm][field] * scale)

    for key, tag, t in (
            (ZL, "ZL", dict(eligible=299, changed=103, in_matched=858, in_unmatched=0,
                            line_matched=418, line_unmatched=3, share=.3565, reference=.5405,
                            pct=(35.65, 54.05), none=(16.83, 50.38), f707=(.357, .541),
                            split=(315, 105, 53, 103, 3, 96))),
            (IT, "IT", dict(eligible=324, changed=111, in_matched=916, in_unmatched=0,
                            line_matched=437, line_unmatched=3, share=.3638, reference=.4909,
                            pct=(36.38, 49.09), none=(18.71, 44.18), f707=(.364, .491),
                            split=(326, 108, 61, 111, 2, 98)))):
        for field in ("eligible", "changed"):
            plant_row(key, tag, "plant", field, f"results/t631/t631.md; {README}; {F707}",
                      t[field], .5)
        for field in ("in_matched", "in_unmatched", "line_matched", "line_unmatched"):
            plant_row(key, tag, "plant", field, "results/t631/t631.md", t[field], .5)
        for field, f707 in zip(("share", "reference"), t["f707"]):
            plant_row(key, tag, "plant", field, "results/t631/t631.md", t[field], .00005)
            plant_row(key, tag, "plant", field, F707, f707, .0005, label=field + " (F707)")
        for field, pct, none in zip(("share", "reference"), t["pct"], t["none"]):
            plant_row(key, tag, "plant", field, README, pct, .005, 100, field + " %")
            plant_row(key, tag, "noplant", field, README, none, .005, 100, field + " %")
        plant_row(key, tag, "noplant", "changed", README, 0, 0)
        plant_row(key, tag, "noplant", "eligible", README, t["eligible"], .5)
        for arm, source in (("plant", f"{README}; {F707}; results/t631/t631.md"),
                            ("noplant", README)):
            plant_row(key, tag, arm, "p_adj", source, 1, .5)
        names = ("shuffled_tokens", "shuffled_none", "shuffled_ch", "changed_tokens",
                 "changed_none", "changed_ch")
        for field, value in zip(names, t["split"]):
            plant_row(key, tag, "plant", field, "results/t631/diagnosis.md", value, .5)

        entry, was = judged[key], blind[key]

        def statement(name, source, test):
            add(f"{tag} {name}", source, "holds", "holds" if test(entry) else "fails", "-",
                test(entry), "holds" if test(was) else "fails")

        statement("gap negative with plant", README, lambda e: e["plant"]["gap"] < 0)
        statement("gap negative with no plant", f"{README}; {F707}",
                  lambda e: e["noplant"]["gap"] < 0)
        statement("all changed as hits below reference", README,
                  lambda e: e["plant"]["all_hits_share"] < e["plant"]["reference"])
        statement("most changed words match ch", README,
                  lambda e: e["plant"]["changed_ch_share"] > .5)
        statement("about a third of already-y openings match nothing", f"{README}; {F707}",
                  lambda e: .28 <= e["plant"]["none_share"] <= .39)
        statement("plant raises the opening share", README,
                  lambda e: e["plant"]["share"] > e["noplant"]["share"])
        statement("gate: ch fails the pairing", f"{README}; {F707}",
                  lambda e: not (e["plant"]["gap"] > 0 and e["plant"]["p_adj"] < .01))

    def call(counts):
        z_ok = all(round(counts[k]["end"]["z"], 1) == z for k, z in ((ZL, 36.2), (IT, 33.9)))
        failed_plant = any(not (counts[k]["plant"]["gap"] > 0 and counts[k]["plant"]["p_adj"] < .01)
                           for k in (ZL, IT))
        return "control-failed" if failed_plant else "scored" if z_ok else "end control failed"

    exact("call", f"{README}; {F707}", "control-failed", call(judged), call(blind))
    with open(sys.argv[3], "w", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    failed = [r for r in rows if r["pass"] == "fail"]
    print(f"{len(rows)} rows, {len(failed)} failed")
    for row in failed:
        print("  ", row["name"], row["T631"], row["recount"], row["tolerance"])


if __name__ == "__main__":
    main()
